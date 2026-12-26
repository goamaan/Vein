# One merge for a dependent stack

Use this only when the lead approves changes that depend on each other. Keep independent work on separate PRs. One combined check covers one merge into main. It cannot authorize a series of separate merges.

## Assemble the reviewed changes

1. Keep the layer PRs in draft. Each layer must contain its predecessor’s approved head. Check the current head and unresolved conversations on every PR. Require clear councils and the lead’s explicit approval at each exact SHA. Keep their evidence in the layer PRs.
2. Fetch main. Start a fresh `stack/NAME` branch at `origin/main`. In dependency order, run `git merge --no-ff APPROVED_SHA` once per layer. Keep these merges on the first-parent path so each change has a separate revert point. Document conflict fixes and any extra integration commits.
3. Open one draft PR from the cumulative branch **into main**. List the layers, changes, council scores, approvals and revert points in its body. Include these machine-readable lines, using full lowercase SHAs. Use a separate integration line for **every** commit outside main and the approved layers, including merges from main, conflict fixes and the final head.

```text
Layer: #123 FIRST_APPROVED_SHA
Layer: #124 SECOND_APPROVED_SHA
Integration: FIRST_MERGE_SHA
Integration: SECOND_MERGE_SHA
```

Generate the integration list with `git rev-list HEAD --not origin/main FIRST_APPROVED_SHA SECOND_APPROVED_SHA`. Include all approved layer SHAs in that command. The layer order matters. The integration list order does not.

## Verify and merge

1. Fetch main again. Save the current combined PR body outside the checkout. Run `python3 scripts/ci_tree.py stack /path/to/body.md`, then `make verify-pr PR=123` with the combined PR number on its clean, reviewed head. Push that exact commit. Record the head SHA, tree ID and results in the PR. Verify the recorded layer heads, councils, lead approvals and resolved threads again. The script checks Git history and current remote tips. The lead checks approval and review evidence.
2. Have the lead run a council on the entire combined diff against current main, including every integration commit. Resolve all blockers and conversations. Mark only the combined PR ready. GitHub checks the owner’s local Mac result against the [merge ref](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request). The job requires the exact base and head parents, current main as an ancestor, and an identical head and merge tree.
3. Before merging, recheck the manifest, all PR heads and conversations, and the successful required `check` on the exact reviewed combined SHA. A changed layer, integration commit, base, or manifest invalidates readiness. Return to draft, refresh and review, then run checks again. Editing the PR body alone does not trigger CI. Do not enable unattended auto-merge for a stack.
4. Merge only the top PR, using a protected merge commit pinned to the verified head SHA. Fetch main and compare the actual merge tree with the recorded tree using `git rev-parse MERGE_SHA^{tree}`. Stop on a mismatch. GitHub may [mark the lower PRs merged indirectly](https://docs.github.com/en/pull-requests/reference/pull-request-merges#indirect-merges). Close any remaining lower PRs with a link to the combined PR. Never merge them again.

To undo a layer, use a new PR with `git revert -m 1 LAYER_MERGE_SHA`. Address dependent layers in reverse order and rerun the full checks.
