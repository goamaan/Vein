"""Offline transport for the release dry run. No live GitHub or signing fallback."""
import copy
import hashlib
import json
import re
import os
from pathlib import Path
import shutil
import tempfile
import zipfile


class Local:
    def __init__(self, flow):
        self.flow = flow
        self.remote = None
        self.release_sha = None
        self.assets = {}
        self.fault = ""

    def main(self):
        return self.flow.git("rev-parse", "main")

    def tag(self, tag):
        if self.remote and self.fault == "after-create":
            raise ConnectionError("simulated lookup interruption")
        if self.remote and not self.remote["draft"]:
            return self.release_sha
        return self.main() if self.fault == "tag" else None

    def releases(self):
        if not self.remote:
            return []
        return [self.remote] * (2 if self.fault == "duplicate" else 1)

    def api(self, path, method="GET", data=None):
        if method == "POST" and path == "releases" and data["draft"] and not self.remote:
            self.remote = dict(data, id=7, prerelease=False, assets=[], html_url="offline")
            return self.remote
        if method == "PATCH" and self.fault == "lost" and self.remote["draft"]:
            self.remote.update(data)
            raise ConnectionError("simulated lost response")
        if method != "GET":
            raise RuntimeError("Dry run cannot publish")
        if path == "branches/main":
            return dict(protected=self.fault != "unprotected", commit=dict(sha=self.main()))
        if path == "releases/7":
            return self.remote
        if path == "pulls/1":
            return dict(merged=self.fault != "open", base=dict(ref="main", repo=dict(full_name=self.flow.REPO)),
                        head=dict(ref="release/v0.1.0"), merge_commit_sha=self.release_sha)
        if path.startswith("actions/workflows/ci.yml/runs?"):
            sha = path.split("head_sha=")[1].split("&")[0]
            if sha != self.release_sha or "event=workflow_dispatch" not in path:
                raise RuntimeError("Wrong release commit or event requested")
            run = dict(head_sha=sha, event="workflow_dispatch", head_branch="main", status="completed", id=1, run_number=1,
                       run_attempt=2, conclusion="success")
            runs = [run]
            if self.fault == "cancelled":
                runs.append(dict(run, run_number=2, conclusion="cancelled"))
            if self.fault == "missing":
                runs = []
            return dict(workflow_runs=runs)
        if path == "actions/runs/1/attempts/2/jobs":
            return dict(jobs=[dict(name="release-check", head_sha=self.release_sha, conclusion="skipped" if self.fault == "skipped" else "success")])
        raise RuntimeError("Unexpected offline API call")

    def upload(self, release, path):
        if self.fault == "interrupt" and self.assets:
            raise InterruptedError("simulated upload interruption")
        if path.name in self.assets:
            raise RuntimeError("Unexpected replacement")
        self.assets[path.name] = path.read_bytes()
        release["assets"].append(dict(id=len(self.assets), name=path.name, state="uploaded"))

    def download(self, asset, path):
        path.write_bytes(self.assets[asset["name"]])

    def build(self, commit, checkout):
        where = checkout / "dist" / f"v0.1.0-{commit}"
        where.mkdir(parents=True)
        archive = where / self.flow.ZIP
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr(zipfile.ZipInfo("Vein.app/Contents/Info.plist"),
                       self.flow.git("show", f"{commit}:Info.plist"))
        sha = hashlib.sha256(archive.read_bytes()).hexdigest()
        (where / self.flow.FILES[1]).write_text(f"{sha}  {archive.name}\n")

    def verify(self, commit, path, sha):
        with zipfile.ZipFile(path) as z:
            self.flow.require(z.read("Vein.app/Contents/Info.plist").decode() ==
                              self.flow.git("show", f"{commit}:Info.plist"), "archive version mismatch")


def rehearse(flow, scenarios):
    source = Path.cwd()
    print("Offline rehearsal using a disposable Git repository and simulated CI, signing and draft storage.")
    for key in list(os.environ):
        if key.startswith("GIT_") or key == "WAIVED_BY":
            del os.environ[key]
    os.environ.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_DATE="2001-01-01T00:00:00Z",
                      GIT_COMMITTER_DATE="2001-01-01T00:00:00Z")
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        git = flow.git
        git("init", "-q", "-b", "main")
        git("config", "user.email", "test@example.invalid")
        git("config", "user.name", "Fixture")
        for name in ("package.blood", "Info.plist"):
            shutil.copyfile(source / name, name)
        (Path(".gitignore")).write_text("/dist/\n")
        # Exercise an initial release even when the checkout is several releases ahead.
        for name in ("package.blood", "Info.plist"):
            p = Path(name)
            p.write_text(re.sub(r'(?<=version: ")\d+\.\d+\.\d+|(?<=CFBundleShortVersionString</key><string>)\d+\.\d+\.\d+',
                                "0.1.0", p.read_text()))
        git("add", ".")
        git("commit", "-qm", "A synthetic change (#1)")
        host = Local(flow)
        flow.prepare(host, "", plan=True)
        flow.prepare(host, "0.1.0")
        flow.prepare(host, "0.1.0")
        git("switch", "-q", "main")
        git("merge", "--no-ff", "-qm", "Merge version PR", "release/v0.1.0")
        host.release_sha = host.main()
        git("commit", "-q", "--allow-empty", "-m", "A later merge")
        host.fault = "after-create"
        try:
            flow.ship(host, "1", "0.1.0")
        except ConnectionError:
            print("Resuming after draft creation")
        host.fault = "interrupt"
        try:
            flow.ship(host, "1", "0.1.0")
        except InterruptedError:
            print("Resuming interrupted upload")
        host.fault = ""
        flow.ship(host, "1", "0.1.0")
        flow.ship(host, "1", "0.1.0")
        sha = hashlib.sha256(host.assets[flow.ZIP]).hexdigest()
        os.environ.update(LEAD_GO=f"v0.1.0@{sha}", COUNCIL="clear", MANUAL="fresh-account")
        for case in scenarios:
            exercise(flow, host, case)


def exercise(flow, host, case):
    server = copy.copy(host)
    server.remote = copy.deepcopy(host.remote)
    server.assets = dict(host.assets)
    approval = os.environ.copy()
    scenario = case
    if case.startswith("waived-"):
        case = case.removeprefix("waived-")
        os.environ.update(MANUAL="waived", WAIVED_BY="owner")
    server.fault = case
    if case == "missing-owner":
        os.environ.pop("WAIVED_BY")
    if case == "empty-owner":
        os.environ["WAIVED_BY"] = ""
    if case == "wrong-owner":
        os.environ["WAIVED_BY"] = "lead"
    if case == "mixed":
        os.environ["WAIVED_BY"] = "owner"
    if case == "owner":
        os.environ["MANUAL"] = "owner"
    if case == "approval":
        os.environ["LEAD_GO"] = "v0.1.0@wrong"
    if case == "no-lead":
        os.environ["OWNER_GO"] = os.environ.pop("LEAD_GO")
    if case == "manual":
        os.environ["MANUAL"] = "pending"
    if case == "council":
        os.environ["COUNCIL"] = "pending"
    if case == "notes":
        server.remote["body"] = "changed"
    if case == "draft":
        server.remote["id"] = 8
    if case == "commit":
        server.remote["target_commitish"] = host.main()
    if case == "version":
        server.remote["tag_name"] = "v0.2.0"
    if case == "off-main":
        server.release_sha = "0" * 40
    if case == "asset":
        server.assets[flow.ZIP] += b"changed"
        new = hashlib.sha256(server.assets[flow.ZIP]).hexdigest()
        server.assets[flow.FILES[1]] = f"{new}  {flow.ZIP}\n".encode()
    if case == "checksum":
        server.assets[flow.FILES[1]] = b"bad"
    if case == "extra":
        server.remote["assets"].append(dict(id=3, name="extra", state="uploaded"))
    if case == "replace":
        server.remote["assets"][0]["id"] += 4
    if case == "dirty":
        Path("untracked").touch()
    where = Path("dist/releases") / ("v0.1.0-" + host.release_sha)
    provenance = where / "build.json"
    record = provenance.read_bytes()
    if case == "provenance":
        provenance.write_text("{}")
    if case == "untracked-build":
        provenance.unlink()
    try:
        if case == "lost":
            try:
                flow.ship(server, "1", "0.1.0", "publish")
            except ConnectionError:
                print("Resuming after lost response")
            flow.ship(server, "1", "0.1.0", "publish")
            saved = json.loads((where / "approval.json").read_text())
            flow.require(saved["manual"] == os.environ["MANUAL"] and
                         saved.get("waived_by") == os.getenv("WAIVED_BY") and
                         saved["tag_name"] == "v0.1.0" and saved["target_commitish"] == host.release_sha and
                         saved["sha256"] == hashlib.sha256(host.assets[flow.ZIP]).hexdigest(),
                         "approval record differs")
        else:
            flow.ship(server, "1", "0.1.0", "confirm")
        print("confirmed", scenario)
    except flow.Refusal as error:
        if case == "normal":
            raise
        print("refused", scenario, str(error))
    finally:
        provenance.write_bytes(record)
        os.environ.pop("OWNER_GO", None)
        os.environ.pop("WAIVED_BY", None)
        os.environ.update(approval)
        Path("untracked").unlink(missing_ok=True)
