"""Check the latest manual CI run and latest attempt for one release commit."""
import json
import re
import subprocess
import sys


def api(path):
    return json.loads(subprocess.check_output(
        ["gh", "api", "--hostname", "github.com", f"repos/goamaan/Vein/{path}"]))


def verify(sha, fetch=api):
    if not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("invalid release SHA")
    path = f"actions/workflows/ci.yml/runs?branch=main&event=workflow_dispatch&head_sha={sha}&per_page=100"
    runs = fetch(path)["workflow_runs"]
    if not runs:
        raise ValueError("missing release CI run")
    run = max(runs, key=lambda item: item["run_number"])
    if not (run["event"] == "workflow_dispatch" and run["head_branch"] == "main" and
            run["head_sha"] == sha and run["status"] == "completed" and run["conclusion"] == "success"):
        raise ValueError("release CI did not pass for the exact commit")
    jobs = fetch(f"actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs")["jobs"]
    matches = [job for job in jobs if job["name"] == "release-check"]
    if len(matches) != 1 or matches[0]["head_sha"] != sha or matches[0]["conclusion"] != "success":
        raise ValueError("release-check must succeed on the pinned SHA")
    print("Verified release-check", run["id"], "attempt", run["run_attempt"], "on", sha)


if __name__ == "__main__":
    try:
        verify(sys.argv[1])
    except ValueError as error:
        sys.exit(f"Refused: {error}")
