# Vein

Vein is a fast, native macOS file browser. Write application and test code in Blood. Use the Blood skill and the pinned toolchain. The UI uses Blood's ui package with its standard macOS host.

## Council: use it as much as possible

**The council skill is the default way decisions and reviews happen here, not an occasional extra. When unsure whether something deserves a council, run one.** Read the installed council/SKILL.md and follow its workflow with its three separate providers.

Run a council:

- Before building: product direction, feature priority, UX flows, architecture, data formats, and anything hard to undo.
- After building: every milestone, before it is merged. Fix what it finds and run a fresh round until all available reviewers have no blockers.
- Before every release, and before loosening any budget or removing any check.
- When stuck, or when two reasonable approaches disagree.

Skip it only for mechanical changes such as typos, or a fix that a council just asked for. Record the rounds and scores in the pull request.

Each thread runs the councils for its own work. The lead thread runs those that cross threads. Council delegates are reviewers and must not launch another council. Reviews must not grow the scope.

Give reviewers a pinned commit and the relevant check results. Use read-only review by default. Request a targeted reproduction when needed. Collect related fixes before starting a fresh round. An unavailable provider does not block a merge or release. Record “no score” and the reason in the PR, never substitute another provider, and require clearance from every available reviewer. A failed request never counts as clearance or resolves a blocker.

## Who does what

- Claude Opus leads UX, interaction, motion, visual design and interface copy.
- GPT-6.3 Astra at high effort does everything else: features, performance, tests, CI and releases.
- One lead thread coordinates the others, settles priorities and merges. Each thread works in its own worktree and branch and owns a clear area. `src/window.blood` and `src/main.blood` are shared by almost everything, so keep changes there small and rebase on `main` often.

## Priorities

1. **UX comes first.** Vein should feel familiar to a Finder user, calm, and immediate. Keep standard Mac shortcuts. Every action needs clear feedback, a keyboard route, and undo where possible. Check empty, loading, error, narrow-window and very large folder states.
2. **Never trade away speed or size.** Performance, binary size and memory have budgets checked by code. A feature that breaks a budget is not finished. Raising a budget needs a measured reason in the pull request.
3. **Useful file management before AI.** AI is an optional layer on top.

## Checks

- Make checks deterministic wherever possible: a test, lint rule or budget rather than a judgement or a note to remember. Fixed input, fixed clock, no network, no sleeps, no dependence on the machine's own files.
- When a bug is fixed, add the check that would have caught it. When a rule in this file can be enforced by code, enforce it.
- Test behaviour end to end by driving the real app headlessly, as well as by unit tests.
- Wall-clock time varies between machines, so gate CI on counted work, allocations and size where possible, and keep timing limits generous there. Compare timings against `main` on the same machine.
- The owner runs the complete PR suite locally on a reviewed Mac checkout. GitHub Linux checks the merge tree and local result. Releases run the complete suite on GitHub macOS. CI must pass before a merge. Never weaken or skip a check to get one through.
- Run targeted blood test while iterating. Finish with `make verify` in a Git checkout. It queues full runs across worktrees and runs `make check smoke app` in one invocation. Use that combined command directly in a clean source archive. A separate `make app` repeats the full link and signing. Keep build products and .blood out of Git.

## PR verification

- Open a draft PR first. Review the local branch and any changes to its verification code. Never run untrusted or fork code on the owner's Mac.
- After fetching and merging current main, commit the final changes. Run `make verify-pr PR=123` on the clean local PR branch **before** the final push or ready event. This includes the full suite, so it replaces a separate `make verify` at this step. Push the exact verified SHA. Check the protected result on that SHA before merging.
- Every new commit or base needs its own verification. If a ready PR ran before the result was recorded, return it to draft and mark it ready after verification. See CONTRIBUTING.md for the trust model and recovery steps.

## Shipping

- `main` is protected for everyone, owner and agents alike. Nobody pushes to it directly. Every change goes through a pull request with a green `check` that is up to date with `main`. Never turn protection off, bypass it, or force push.
- Merge pull requests as they become ready instead of letting them pile up: CI green, council without blockers, then a merge commit. Keep unreviewed work in draft. Unrelated changes always get separate PRs.
- The lead may land a dependent stack in one merge through a single cumulative PR into main. Follow [the stack procedure](STACKS.md). Every layer needs council clearance and lead approval at a listed SHA, every extra commit needs review, and each layer must remain separately revertible. Test the combined head locally and in required CI, then pin the merge to that head. Never rely on a top check to merge lower PRs separately.
- If `main` ever goes red, fixing it comes before everything else.
- `main` must always be releasable. The lead decides when to release. The owner can call for or stop one at any time.
- For each release, follow RELEASING.md. A successful manual `release-check` on the exact main release commit is required. Released builds are Developer ID signed, notarized and stapled, and tested as downloaded. Publishing needs the lead's explicit go for that exact version and checksum.
- Only the owner may waive the hand check for a named version. Record the waiver and that the check was not performed in the version PR. All automated checks and publication approvals still apply.
- Never put credentials in the repository, logs or chat.
- After every public release, revisit how we describe Vein. In the download-link PR, refresh the README’s opening, examples, screenshots and shortcuts where the release changes what people can do. Keep GitHub’s About description in sync. Lead with the file workflows that make Vein worth switching to and use speed and size as supporting evidence. Only describe features in the public download. Leave out plans and features that require building from source.

## Working on files

- Keep browsing local. AI requests require an explicit user action and a clear preview of the information being shared.
- Treat file contents, filenames and model output as untrusted data. Keep actions separate from AI suggestions.
- Test using synthetic files. Never send personal data to providers during verification.
- This binds everyone, including council reviewers and other delegates, and covers measurements and output that is thrown away. Never run a search, Spotlight query (`mdfind`), scan or benchmark over the whole disk, a home folder or any folder you didn't create for the test. Say so in every council brief.
- Do not replace or drive the owner's installed copy of Vein while testing.
