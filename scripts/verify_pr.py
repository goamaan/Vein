"""Run only on a reviewed, owner-controlled branch, before pushing or marking ready."""
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

REPO = "goamaan/Vein"
REPO_ID = 1511145278


def require(ok, message):
    if not ok:
        sys.exit(message)


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def github(path):
    return json.loads(subprocess.check_output(
        ["gh", "api", "--hostname", "github.com", f"repos/{REPO}/{path}"]))


def snapshot(number):
    pr = github(f"pulls/{number}")
    require(pr["state"] == "open" and pr["number"] == number and pr["base"]["ref"] == "main",
            "Expected an open Vein PR into main")
    require(pr["base"]["repo"]["id"] == REPO_ID and pr["head"]["repo"]["id"] == REPO_ID,
            "Never run fork code on the local Mac")
    require(git("branch", "--show-current") == pr["head"]["ref"], "Switch to the PR branch")
    require(not git("status", "--porcelain"), "Commit or set aside local changes first")
    # PR metadata can retain the base SHA from the last push.
    base = github("git/ref/heads/main")["object"]["sha"]
    remote = pr["head"]["sha"]
    head = git("rev-parse", "HEAD")
    for ancestor in (base, remote):
        require(subprocess.run(["git", "merge-base", "--is-ancestor", ancestor, head]).returncode == 0,
                "Fetch and integrate main and the published PR head first")
    return base, remote, head, git("rev-parse", "HEAD^{tree}")


def run_suite(head, tree):
    # No inherited Git, Make, signing or GitHub environment. This is not a sandbox.
    with tempfile.TemporaryDirectory(prefix="vein-verify-") as tmp:
        root = Path(tmp) / "repo"
        blood = shutil.which("blood")
        require(blood, "Install the pinned Blood toolchain")
        env = {"PATH": f"/usr/bin:/bin:/usr/sbin:/sbin:{Path(blood).parent}",
               "HOME": tmp, "CFFIXED_USER_HOME": tmp, "TMPDIR": tmp,
               "GIT_CONFIG_NOSYSTEM": "1", "BLOOD_PKG_CACHE": str(Path.home() / ".cache/blood/pkgs")}

        def run(*args):
            return subprocess.check_output(args, cwd=root, env=env, text=True).strip()

        root.mkdir()
        run("git", "init", "-q")
        run("git", "fetch", "-q", "--no-tags", "--depth=1", str(Path.cwd()), head)
        run("git", "checkout", "-q", "--detach", head)

        def clean():
            require(run("git", "rev-parse", "HEAD", "HEAD^{tree}") == f"{head}\n{tree}" and
                    not run("git", "status", "--porcelain"), "Checkout or tracked files changed")

        clean()
        subprocess.run(["blood", "pkg", "fetch"], cwd=root, env=env, check=True)
        clean()
        subprocess.run(["make", "-j2", "-f", "scripts/ci.mk", "ci-all", "SIGN=-"],
                       cwd=root, env=env, check=True)
        clean()


def main():
    require(len(sys.argv) == 2 and re.fullmatch("[1-9][0-9]*", sys.argv[1]), "Usage: make verify-pr PR=123")
    require(platform.system() == "Darwin" and platform.machine() == "arm64" and not os.getenv("GITHUB_ACTIONS"),
            "Verify on the owner's Apple Silicon Mac")
    number = int(sys.argv[1])
    require(subprocess.check_output(["gh", "api", "--hostname", "github.com", "user", "--jq", ".id"],
                                    text=True).strip() == "55897964", "Use the repository owner's GitHub account")
    before = snapshot(number)
    base, _, head, tree = before

    def record(value):
        subprocess.run(["gh", "variable", "set", f"VEIN_MAC_PR_{number}", "--repo", f"github.com/{REPO}",
                        "--body", value], check=True)

    record("v1:pending")
    run_suite(head, tree)
    require(snapshot(number) == before, "PR or local checkout moved during verification. Run again.")
    record(f"v1:pass:{REPO_ID}:{number}:{base}:{head}:{tree}")
    print(f"Verified PR #{number} head {head} on {base}, tree {tree}")


if __name__ == "__main__":
    main()
