"""Local release orchestration. See RELEASING.md for the agent handoffs."""
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess
import sys
import tempfile

REPO = "goamaan/Vein"
REMOTE = f"https://github.com/{REPO}.git"
ZIP = "Vein-macOS.zip"
FILES = (ZIP, ZIP + ".sha256")


class Refusal(Exception):
    pass


def require(ok, reason):
    if not ok:
        raise Refusal(reason)


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def git(*args):
    return run("git", *args)


def version(text):
    require(re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", text), "expected VERSION=X.Y.Z")
    return tuple(map(int, text.split(".")))


def manifest(commit):
    info = plistlib.loads(git("show", f"{commit}:Info.plist").encode())
    v = info["CFBundleShortVersionString"]
    version(v)
    pkg = git("show", f"{commit}:package.blood")
    require(re.findall(r'^    version: "([^"]+)"$', pkg, re.M) == [v], "package and app versions differ")
    return v, int(info["CFBundleVersion"])


def digest(directory):
    value = hashlib.sha256((directory / ZIP).read_bytes()).hexdigest()
    require((directory / FILES[1]).read_bytes() == f"{value}  {ZIP}\n".encode(), "checksum file mismatch")
    return value


class GitHub:
    def api(self, path, method="GET", data=None):
        args = ["gh", "api", "--hostname", "github.com", "--method", method, f"repos/{REPO}/{path}"]
        if data is not None:
            args.extend(["--input", "-"])
        return json.loads(subprocess.check_output(args, input=json.dumps(data).encode() if data else None))

    def main(self):
        git("fetch", "--quiet", "--no-tags", REMOTE, "refs/heads/main")
        return git("rev-parse", "FETCH_HEAD")

    def tag(self, tag):
        ref = f"refs/tags/{tag}"
        lines = git("ls-remote", REMOTE, ref, ref + "^{}").splitlines()
        refs = {name: sha for sha, name in (line.split() for line in lines)}
        return refs.get(ref + "^{}", refs.get(ref))

    def releases(self):
        pages = json.loads(run("gh", "api", "--hostname", "github.com", "--paginate", "--slurp",
                               f"repos/{REPO}/releases?per_page=100"))
        return [release for page in pages for release in page]

    def upload(self, release, path):
        current = self.api(f"releases/{release['id']}")
        require(current["draft"] and current["tag_name"] == release["tag_name"], "draft changed during upload")
        run("gh", "release", "upload", release["tag_name"], str(path), "--repo", f"github.com/{REPO}")

    def download(self, asset, path):
        with path.open("wb") as out:
            subprocess.run(["gh", "api", "--hostname", "github.com", "-H", "Accept: application/octet-stream",
                            f"repos/{REPO}/releases/assets/{asset['id']}"], stdout=out, check=True)

    def build(self, commit, checkout):
        if not checkout.exists():
            git("clone", "--quiet", "--local", "--no-checkout", ".", str(checkout))
            run("git", "checkout", "--quiet", "--detach", commit, cwd=checkout)
        require(run("git", "rev-parse", "HEAD", cwd=checkout) == commit and
                not run("git", "status", "--porcelain", cwd=checkout), "release checkout changed")
        subprocess.run(["make", "release"], cwd=checkout, check=True)

    def verify(self, commit, path, sha):
        # Use the verifier and Info.plist from the exact reviewed tree.
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "archive", "-o", f"{tmp}/source.tar", commit,
                            "Info.plist", "scripts"], check=True)
            run("tar", "-xf", "source.tar", cwd=tmp)
            subprocess.run(["bash", "scripts/verify-download.sh", str(path), sha], cwd=tmp, check=True)


def green(host, sha):
    path = f"actions/workflows/ci.yml/runs?branch=main&event=push&head_sha={sha}&per_page=100"
    runs = host.api(path)["workflow_runs"]
    require(runs, "missing main CI run")
    latest = max(runs, key=lambda r: r["run_number"])
    require(latest["event"] == "push" and latest["head_branch"] == "main" and
            latest["head_sha"] == sha and latest["conclusion"] == "success", "main CI did not pass")
    jobs = host.api(f"actions/runs/{latest['id']}/attempts/{latest['run_attempt']}/jobs")["jobs"]
    require([j["conclusion"] for j in jobs if j["name"] == "check"] == ["success"],
            "required check must succeed, not skip")


def clean_main(host):
    require(not git("status", "--porcelain", "--untracked-files=all"), "dirty working tree")
    sha = host.main()
    branch = host.api("branches/main")
    require(branch["protected"] is True and branch["commit"]["sha"] == sha, "main is unprotected or changed")
    green(host, sha)
    return sha


def proposal(host, main):
    current, _ = manifest(main)
    tags = [r["tag_name"] for r in host.releases() if not r["draft"] and not r["prerelease"]
            and re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", r["tag_name"])]
    previous = max(tags, key=lambda t: version(t[1:])) if tags else None
    start = None
    if previous:
        start = host.tag(previous)
        require(start and start in git("rev-list", "--first-parent", main).splitlines(),
                "previous release is not on main")
        a, b, patch = version(previous[1:])
        if version(current) <= (a, b, patch):
            current = f"{a}.{b}.{patch + 1}"
    return current, start


def notes(main, start):
    changes = []
    span = f"{start}..{main}" if start else main
    for row in git("log", "--first-parent", "--format=%s%x00%b%x1e", span).split("\x1e"):
        if not row.strip():
            continue
        title, body = row.lstrip().split("\0", 1)
        match = re.match(r"Merge pull request #(\d+)", title)
        if match and body.strip():
            title = body.strip().splitlines()[0] + f" (#{match[1]})"
        elif not re.search(r"\(#\d+\)$", title):
            continue
        # Titles are untrusted. Draft plain text, never execute shell or render markup.
        title = re.sub(r"[^\w .,()#’'–—-]", " ", title)
        changes.append("- " + " ".join(title.split())[:180])
    intro = ("Vein for Apple Silicon Macs running macOS 15 or later. "
             "Open Vein-macOS.zip and drag Vein to Applications.")
    return intro + "\n\n" + "\n".join(changes) + "\n"


def prepare(host, v, plan=False):
    sha = clean_main(host)
    proposed, start = proposal(host, sha)
    print("Proposed version", proposed, "from main", sha)
    if plan:
        return
    require(version(v) >= version(proposed), "version is older than proposed")
    tag = "v" + v
    require(not host.tag(tag) and not any(r["tag_name"] == tag for r in host.releases()), "version already exists")
    branch = f"release/{tag}"
    path = Path(f"releases/{tag}.md")
    if git("branch", "--list", branch):
        require(git("branch", "--show-current") == branch and manifest("HEAD")[0] == v and path.is_file(),
                "release branch exists; resume in its checkout")
        print("Resume", branch, "at", git("rev-parse", "HEAD"))
        return
    require(git("rev-parse", "HEAD") == sha, "start from the current main commit")
    current, build = manifest(sha)
    require(not path.exists(), "release notes already exist")
    text = notes(sha, start)
    git("switch", "-c", branch)
    path.parent.mkdir(exist_ok=True)
    path.write_text(text)
    for field, old, new in [("CFBundleShortVersionString", current, v), ("CFBundleVersion", str(build), str(build + 1))]:
        plist = Path("Info.plist")
        before = f"<key>{field}</key><string>{old}</string>"
        require(plist.read_text().count(before) == 1, "unexpected plist format")
        plist.write_text(plist.read_text().replace(before, f"<key>{field}</key><string>{new}</string>"))
    pkg = Path("package.blood")
    pkg.write_text(pkg.read_text().replace(f'    version: "{current}"', f'    version: "{v}"', 1))
    git("add", "Info.plist", "package.blood", str(path))
    git("commit", "-m", f"Prepare Vein {tag}")
    require(manifest("HEAD") == (v, build + 1), "version update failed")
    print("Review", path, "and open the version PR from", branch, "into main.")


def pinned(host, main, pr, v):
    version(v)
    require(re.fullmatch("[1-9][0-9]*", pr), "expected PR number")
    item = host.api(f"pulls/{pr}")
    require(item["merged"] and item["base"]["ref"] == "main" and
            item["base"]["repo"]["full_name"].lower() == REPO.lower() and
            item["head"]["ref"] == f"release/v{v}", "expected merged version PR into main")
    sha = item["merge_commit_sha"]
    require(sha and re.fullmatch("[0-9a-f]{40}", sha), "invalid merge commit")
    require(sha in git("rev-list", "--first-parent", main).splitlines(), "release commit is not on main")
    require(manifest(sha) == (v, manifest(sha + "^1")[1] + 1), "unexpected version or build number")
    if sha != main:
        green(host, sha)
    body = git("show", f"{sha}:releases/v{v}.md")
    require(body, "missing release notes")
    return sha, body


def get_release(host, tag):
    matches = [r for r in host.releases() if r["tag_name"] == tag]
    require(len(matches) <= 1, "ambiguous release")
    return matches[0] if matches else None


def validate(host, release, spec, draft=True):
    require(release and release["draft"] == draft and not release["prerelease"] and
            all(release[k] == value for k, value in spec.items()), "release metadata differs")
    target = host.tag(spec["tag_name"])
    require(target == (None if draft else spec["target_commitish"]), "remote tag differs or already exists")
    assets = release["assets"]
    require(len(assets) == len({a["name"] for a in assets}) and
            all(a["name"] in FILES and a["state"] == "uploaded" for a in assets), "unexpected assets")
    return {a["name"]: a for a in assets}


def verify_remote(host, release, spec, folder, sha, draft=True):
    assets = validate(host, release, spec, draft)
    require(set(assets) == set(FILES), "missing asset")
    folder.mkdir(exist_ok=True)
    for name in FILES:
        host.download(assets[name], folder / name)
    require(digest(folder) == sha, "draft bytes differ from local build")
    host.verify(spec["target_commitish"], folder / ZIP, sha)
    return {"id": release["id"], "assets": {n: a["id"] for n, a in assets.items()},
            "sha256": sha, **spec}


def save_record(path, data):
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(data, indent=2))
    pending.replace(path)


def ship(host, pr, v, action="stage"):
    main = clean_main(host)
    require(git("rev-parse", "HEAD") == main, "run staging and publishing from updated main")
    commit, body = pinned(host, main, pr, v)
    tag = "v" + v
    spec = dict(tag_name=tag, target_commitish=commit, name=f"Vein {v}", body=body)
    location = Path("dist/releases").resolve() / f"{tag}-{commit}"
    location.mkdir(parents=True, exist_ok=True)
    checkout = location / "checkout"
    built = checkout / "dist" / f"{tag}-{commit}"
    receipt = location / "verified.json"
    provenance = location / "build.json"
    draft = location / "draft.json"
    release = get_release(host, tag)
    if release or draft.exists():
        require(release and draft.is_file() and json.loads(draft.read_text()) == {
            "id": release["id"], "commit": commit, "tag": tag
        }, "release identity changed")
    if not built.exists() and not (provenance.exists() or receipt.exists() or release):
        require(action == "stage", "stage and verify this draft first")
        require(not host.tag(tag), "remote tag already exists")
        host.build(commit, checkout)
        save_record(provenance, {"commit": commit, "tag": tag, "sha256": digest(built)})
    require(provenance.is_file() and built.is_dir(), "missing local build provenance or artifacts")
    sha = digest(built)
    require(json.loads(provenance.read_text()) == {
        "commit": commit, "tag": tag, "sha256": sha
    }, "local build provenance differs")
    if action in ("publish", "confirm"):
        require(receipt.is_file(), "stage and verify this draft first")
        saved = json.loads(receipt.read_text())
        require(saved["sha256"] == sha, "local build changed")
        require(os.environ.get("LEAD_GO") == f"{tag}@{sha}", "lead approval does not match version and checksum")
        manual = os.getenv("MANUAL")
        require(os.environ.get("COUNCIL") == "clear" and manual in ("fresh-account", "owner"),
                "complete the council and manual checks")
        require(release and release["id"] == saved["id"], "release identity changed")
        if release["draft"]:
            checked = verify_remote(host, release, spec, location / "downloaded", sha)
            require(checked == saved, "verified release changed")
            fresh = host.api(f"releases/{release['id']}")
            assets = validate(host, fresh, spec)
            require(fresh["id"] == saved["id"] and
                    {k: a["id"] for k, a in assets.items()} == saved["assets"],
                    "release changed during verification")
            if action == "confirm":
                print("Verified prepublication checks. No publication requested.")
                return
            approval = dict(pr=pr, approved_by="lead", manual=manual, council="clear", **checked)
            save_record(location / "approval.json", approval)
            host.api(f"releases/{release['id']}", "PATCH", {**spec, "draft": False})
        public = host.api(f"releases/{release['id']}")
        require(verify_remote(host, public, spec, location / "public", sha, False) == saved,
                "public release differs")
        print("Verified public release", public["html_url"])
        return
    if release:
        validate(host, release, spec)
    require(not host.tag(tag), "remote tag already exists")
    host.verify(commit, built / ZIP, sha)
    if receipt.exists():
        saved = json.loads(receipt.read_text())
        require(release and release["id"] == saved["id"] and saved["sha256"] == sha,
                "verified draft or local artifact changed")
        require({k: a["id"] for k, a in validate(host, release, spec).items()} == saved["assets"],
                "verified draft assets changed")
    if not release:
        require(not host.tag(tag), "remote tag already exists")
        release = host.api("releases", "POST", {**spec, "draft": True})
        # Journal the response before the next remote lookup can fail.
        require(release["draft"] and all(release[k] == value for k, value in spec.items()),
                "unexpected draft response")
        save_record(draft, {"id": release["id"], "commit": commit, "tag": tag})
    assets = validate(host, release, spec)
    for name in FILES:
        if name not in assets:
            host.upload(release, built / name)
    release = host.api(f"releases/{release['id']}")
    checked = verify_remote(host, release, spec, location / "downloaded", sha)
    if receipt.exists():
        require(saved == checked, "verified draft assets changed")
    save_record(receipt, checked)
    print("Verified draft", release["html_url"], commit, tag, sha, location / "downloaded" / ZIP)


def main():
    action = sys.argv[1]
    if action == "dry-run":
        from rehearse import rehearse
        rehearse(sys.modules[__name__], sys.argv[2:] or ["normal"])
        return
    require(len(sys.argv) == 2 and action in ("plan", "prepare", "stage", "publish"), "unknown action")
    require(not os.getenv("CI") and not os.getenv("GITHUB_ACTIONS"), "live releases are local only")
    require(Path(git("rev-parse", "--show-toplevel")).resolve() == Path.cwd(), "run at the checkout root")
    host = GitHub()
    v = os.getenv("VERSION", "")
    if action in ("plan", "prepare"):
        prepare(host, v, plan=action == "plan")
    else:
        ship(host, os.getenv("PR", ""), v, action)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    try:
        main()
    except Refusal as error:
        sys.exit(f"Refused: {error}")
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Release stopped: {type(error).__name__}. Check Git, gh and the last command.")
