# Cut a Vein release

The lead decides when to release on the owner's behalf. The owner can call for or stop a release at any time. If the owner stops a release, get fresh lead approval before resuming. Work locally in a clean checkout of the current `origin/main`. Never push to main, bypass branch protection, publish on a schedule, or put the signing identity in CI. A request to cut a release authorizes preparation through the verified draft. Publication needs a separate, explicit decision from the lead.

## Rehearse

Run `make release-dry-run` anywhere in a checkout. It creates a disposable repository, prepares a version branch, simulates a PR merge and a later main commit, resumes an interrupted upload, downloads the fixture and runs the publication checks without publishing. It uses simulated GitHub, CI, signing and Gatekeeper services. It needs no credentials. `blood test src/release_tests.blood` checks the refusal paths. The real workflow through `release-stage` is the live rehearsal and stops at a private draft.

## Prepare the version PR

1. Use an Apple Silicon Mac with Xcode, Git, Python 3.9+, the pinned Blood toolchain and authenticated GitHub CLI with write access to goamaan/Vein. Keep one Developer ID Application identity and a local notarytool profile named `Vein` (or set `NOTARY_PROFILE`). Use `xcrun notarytool store-credentials Vein` interactively if needed. Never put credentials in a shell argument, file in Git, logs or chat.
2. Run `make release-plan`. It checks the working tree and the protected main branch. It proposes the manifest version for the first release, then the next patch unless the manifest is already ahead. Tell the lead the proposed version. Use a requested higher version when appropriate.
3. Run `make release-prepare VERSION=X.Y.Z` with the selected numeric version. It creates a local `release/vX.Y.Z` branch and a commit updating the manifest, plist, build number and `releases/vX.Y.Z.md`. Edit the notes into short plain English. Use the included first-parent merged PR titles as leads, include user-facing changes from any combined layers, verify claims and remove internal changes. Commit edits on the release branch.
4. Open or resume the version PR using T3's `pull_request_create` with that branch as head and `main` as base. Include the notes, version, build number and council results. Keep the PR current with main. Check for intervening user-facing changes before merge. Require clearance from all available reviewers and a successful, non-skipped `check` for the latest ready head. Have the lead merge through the protected PR. Never merge or push directly to main.

For both the version PR and the release council, use the three council providers. If one is unavailable, record “no score” and the reason in the PR. Never substitute a different provider. Unavailability alone does not block merging or releasing. Resolve any outstanding blockers and require every available reviewer to clear the change.

## Exact release check

Before marking the version PR ready, run `make verify-pr PR=123` with its number on the reviewed local branch, then push that exact verified head. The owner’s Mac tests the proposed tree. GitHub checks the local result against its merge checkout on Linux and refuses version or build changes outside a `release/v*` branch. For a ready `release/v*` PR from this repository, **Measure version on macOS** then builds that same tree and checks the executable and bundle limits. The required `check` fails if this measurement is missing, skipped, cancelled or unsuccessful.

Before merging, record the local and hosted executable and bundle bytes side by side in the version PR. Use the local budget output and the hosted job summary for the same tree. After merge, the manual dispatch runs the full suite independently on GitHub macOS without a local result. A release still needs a successful `release-check` for the actual merge commit SHA. Regular main pushes do not start a second macOS build.

After the version PR merges, dispatch **CI** from **main** with the full 40-character merge SHA as `expected_sha`. Coordinate with the lead to hold the next merge until this run exists at the intended SHA. From a clean checkout of that commit you can use the following command.

```sh
gh workflow run ci.yml --repo goamaan/Vein --ref main -f expected_sha="$(git rev-parse HEAD)"
```

A later main merge cannot cancel this run. If necessary, rerun the existing run for the same SHA. If main moved before dispatch, do not substitute its new tip. Stop and agree on a new reviewed release commit with the lead. A dispatch builds and tests only. It cannot publish, access signing credentials or provide the protected PR job named `check`.

## Stage and verify

Switch to an up-to-date, clean main checkout again before staging and before publishing. Run `make release-stage VERSION=X.Y.Z PR=N` with the merged version PR number. This pins the PR's merge SHA even when main advances, verifies its first-parent ancestry, versions and successful release dispatch, and runs `make release` in a clean clone. The local build signs, timestamps, notarizes, staples and verifies the final ZIP. The command stages a GitHub draft, downloads both assets, checks the trusted SHA-256 and checksum file, rejects AppleDouble sidecars, and compares the results of extracting with both `ditto` and `/usr/bin/unzip`. Both quarantined copies must pass signature, staple, Gatekeeper and synthetic launch checks.

Rerun the same command to resume. If the release run was cancelled, rerun that exact dispatch and wait for success. Keep the local `dist/releases/vX.Y.Z-COMMIT/` directory, including its checkout, `build.json`, `draft.json` and `verified.json`. A verified artifact is reused byte for byte. Missing uploads can resume before verification. A different tag, changed assets, different draft or missing approved build stops the workflow. Restore the original local artifacts or investigate with the lead. Do not overwrite assets. If GitHub left a partial asset in `starter` state, confirm the recorded draft ID and that there is no verification receipt. Have the lead remove just that incomplete upload before retrying. If a draft was created but its ID was never saved, stop for the lead to reconcile it. If a build was interrupted before its record was written, confirm no draft exists and move the incomplete directory aside before rerunning. A rebuild needs new verification and approval.

## Manual checks and lead approval

Run a release council against the pinned commit and exact artifact. Send the lead the draft link, downloaded ZIP path, version, full commit, SHA-256 and scores.

Only the owner may explicitly waive the hand check for one named version. Record “Hand check: waived by the owner, not performed.” in that version PR. The waiver does not carry over to another version. All automated verification, the release council and the lead's separate approval still apply.

Otherwise use a fresh macOS user account (`fresh-account`) or the owner's manual checks (`owner`). Record which was used and the results for this version and checksum in the version PR description. Use synthetic data only. Do not replace or drive the owner's installed Vein.

1. Download the ZIP in Safari, extract it, and open the new copy in Finder. A normal downloaded-app confirmation is fine. Stop for unidentified-developer or damaged-app warnings.
2. Browse synthetic items in Desktop, Documents and Downloads. Check access prompts and refused-folder recovery when possible.
3. Resize the window, use menus, and drag a synthetic file into and out of Vein.
4. Verify Show in Finder, Open in Terminal and Option-Space Quick Look.
5. Copy and cancel a large synthetic folder, then check Trash and undo. Record any checks the environment prevents.

## Publish only after the lead's separate go

Require the lead's explicit approval of **this version and this full SHA-256**, clearance from all available council reviewers and either completed manual checks or a recorded owner waiver. Never infer approval from a green build or a request to stage. Supply the actual check method, replacing `owner` with `fresh-account` if applicable. Leave `WAIVED_BY` unset for performed checks.

```sh
make release-publish VERSION=X.Y.Z PR=N LEAD_GO=vX.Y.Z@SHA256 COUNCIL=clear MANUAL=owner
```

For a recorded waiver only, replace `MANUAL=owner` with `MANUAL=waived WAIVED_BY=owner` on that one invocation. The approval record stores both values with the version and checksum. Do not export them for later releases.

The command checks the pinned PR again, downloads and verifies the draft again, records the method and artifact identity in `approval.json`, then publishes that draft only. It verifies the public tag and both public assets. If post-publication verification fails, report it immediately. Repeating the same command checks the existing public release without creating another.

After verification, open a separate PR to update the README download link and review the positioning against the published version. Follow the [shipping guidance](AGENTS.md#shipping) for the README and GitHub About description.
