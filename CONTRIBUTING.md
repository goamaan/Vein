# Contributing

Vein isn't taking pull requests. You're welcome to read the code, fork it and build your own version under the [MIT license](LICENSE).

Found a bug? [Open an issue](https://github.com/goamaan/Vein/issues/new/choose) with the steps to reproduce it. If a file was lost or ended up in the wrong place, say so in the title.

## Working on your fork

```sh
make check   # tests, type check and lint
make run     # build dist/Vein.app and open it
```

Tests sit next to the code they cover, in `*_tests.blood`. Those that touch the disk use temporary folders, so they never go near your own files.

## Verifying a Vein PR on the owner's Mac

Only the owner runs the Mac suite for PRs. There is no self-hosted runner and no daemon that downloads code from GitHub. Review the code, workflow, Makefile and verification scripts **before** running anything. Fork PRs are refused. A temporary checkout and a reduced environment do not sandbox code from the owner's account. Never run untrusted changes.

1. Open a draft from a branch in `goamaan/Vein`. Use the owner's authenticated GitHub CLI, the pinned Blood toolchain and an Apple Silicon Mac.
2. Fetch main and integrate it. Commit every change on the local PR branch. The local head may be ahead of the published branch.
3. Run `make verify-pr PR=123` with the actual PR number. It takes the shared verification lock, sets the previous result to pending, checks out the exact local commit in a temporary repository, fetches locked packages and runs `make -j2 -f scripts/ci.mk ci-all`. It checks the working tree, branch and PR again before recording success.
4. Push that exact commit, then mark the PR ready. For an already-ready PR, verify before pushing. GitHub checks the actual merge parents, ancestry, tree, stack manifest if present and exact local result on Linux. An absent, failed or stale result fails the required check.

`verify-pr` also checks the [unrounded end of the executable’s text segment](tests/README.md#budgets) before recording a pass. Ready `release/v*` PRs from this repository need a second size measurement on GitHub macOS. Other PRs use only Linux on GitHub.

The non-secret Actions variable `VEIN_MAC_PR_123` holds a version, pass marker, repository ID, PR number, base SHA, head SHA and tree ID. Treat it as public. The workflow token has only contents read access. This trusts maintainers who can write variables or change CI. GitHub does not independently repeat the Mac tests until release.

Changing a variable alone does not start a workflow or revoke a finished check. After a failed verification, keep the PR in draft, fix the failure, verify again and trigger a new ready event. Do the same if CI started before the result was available. Once a PR closes, the owner can remove its record with `gh variable delete VEIN_MAC_PR_123 --repo goamaan/Vein`.
