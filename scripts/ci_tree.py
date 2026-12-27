"""Check GitHub's actual merge checkout and the review manifest on stack PRs."""
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess
import sys


def require(ok, reason):
    if not ok:
        sys.exit(reason)


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def app_version(commit):
    info = plistlib.loads(subprocess.check_output(["git", "show", f"{commit}:Info.plist"]))
    return info["CFBundleShortVersionString"], info["CFBundleVersion"]


def stack(base, head, body):
    layers = []
    integrations = []
    for line in body.splitlines():
        if line.startswith("Layer:"):
            match = re.fullmatch(r"Layer: #([1-9][0-9]*) ([a-f0-9]{40})", line)
            require(match, "Invalid layer pin")
            layers.append(match.groups())
        elif line.startswith("Integration:"):
            match = re.fullmatch(r"Integration: ([a-f0-9]{40})", line)
            require(match, "Invalid integration pin")
            integrations.append(match[1])

    tips = [sha for _, sha in layers]
    require(len(tips) >= 2 and len(set(tips)) == len(tips) == len(set(n for n, _ in layers)),
            "Expected at least two distinct layer PRs and heads")
    # Every layer has its own --no-ff merge on the first-parent path. Review
    # everything else as integration work, including fixes and main refreshes.
    chain = git("rev-list", "--first-parent", "--reverse", f"{base}..{head}").splitlines()
    merges = []
    for sha in chain:
        parents = git("show", "-s", "--format=%P", sha).split()
        if len(parents) == 2 and parents[1] in tips:
            merges.append(parents[1])
    require(merges == tips, "Layer heads must be separate merges in the listed order")
    for earlier, later in zip(tips, tips[1:]):
        git("merge-base", "--is-ancestor", earlier, later)
    extra = git("rev-list", head, "--not", base, *tips).splitlines()
    require(sorted(extra) == sorted(integrations) and head in integrations,
            "List every integration commit, including the final head")
    for n, sha in layers:
        ref = f"refs/pull/{n}/head"
        require(git("ls-remote", "origin", ref) == f"{sha}\t{ref}",
                f"Layer #{n} changed or is missing")
    print("Verified layer heads:", *tips)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "stack":
        head = git("rev-parse", "HEAD")
        base = git("rev-parse", "origin/main")
        git("merge-base", "--is-ancestor", base, head)
        stack(base, head, Path(sys.argv[2]).read_text())
        print("Local stack", head, "tree", git("rev-parse", "HEAD^{tree}"))
        return

    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    sha = git("rev-parse", "HEAD")
    require(sha == os.environ["GITHUB_SHA"], "Checkout SHA mismatch")
    if os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch":
        require(os.environ["GITHUB_REF"] == "refs/heads/main" and event["inputs"]["expected_sha"] == sha,
                "Dispatch must target main at the requested release SHA")
    else:
        require(os.environ["GITHUB_EVENT_NAME"] == "pull_request", "Unexpected event")
        pr = event["pull_request"]
        repo = event["repository"]["id"]
        require(pr["head"]["repo"]["id"] == repo, "Forks cannot use local verification")
        require(pr["base"]["ref"] == "main" and not pr["draft"], "Expected a ready PR into main")
        base, head = pr["base"]["sha"], pr["head"]["sha"]
        require(git("show", "-s", "--format=%P", sha).split() == [base, head], "Unexpected merge parents")
        git("merge-base", "--is-ancestor", base, head)
        require(git("rev-parse", "HEAD^{tree}") == git("rev-parse", head + "^{tree}"),
                "Test merge differs from proposed head")
        if git("diff", "--name-only", base, head, "--", "Info.plist") and app_version(base) != app_version(head):
            require(pr["head"]["ref"].startswith("release/v"),
                    "Version and build number changes require a release/v* branch and hosted size check")
        body = pr["body"] or ""
        if pr["head"]["ref"].startswith("stack/") or any(line.startswith("Layer:") for line in body.splitlines()):
            stack(base, head, body)
        tree = git("rev-parse", "HEAD^{tree}")
        expected = f"v1:pass:{repo}:{event['number']}:{base}:{head}:{tree}"
        require(os.environ.get("VEIN_MAC_RESULT") == expected,
                f"Missing or stale local result. Run make verify-pr PR={event['number']} on the reviewed Mac checkout.")
        print("Verified local Mac result for PR", event["number"], "head", head, "base", base)
    print("Checkout", sha, "tree", git("rev-parse", "HEAD^{tree}"))


if __name__ == "__main__":
    main()
