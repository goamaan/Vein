# Scripted journeys

Run `make check` and `make smoke` locally, as CI does. Use `make e2e` for just the journeys, or `make replay SCRIPT=tests/browse.vein OUT=dist/captures` for one. Scripts are trusted test code. Use synthetic data only.

The separate Blood driver replaces the native entry point in a disposable build tree. It dispatches real UI input, renders with OutlineText and drains Vein’s reader, search, size and file operation queues synchronously. The clipboard is private to the scene and state. Helpers are logged instead of launched. Thumbnails are blank and there is no volume watcher. Each script starts in Work inside a fresh temporary home with its own Trash. The app bundle gets a separate test with the native host and Metal.

- Start with `dir Archive` and `file Archive/note.txt text`. Paths are relative to Work. Make directories before their children. File contents are one word. Modification times are fixed.
- Use `key Down`, `key f c`, `type text with spaces`, `button replace`, `move X Y`, `down X Y`, `up X Y`, `wheel X Y DY`, `menu X Y [ROW]` for a right click, `size W H` and `motion full|reduced|instant`. Modifiers are c for Command, o for Option and s for Shift.
- Each input advances one frame. `frames N` advances N ticks of 16,666,667 ns. `settle` waits for jobs and motion, failing after 240 ticks. Check the scene at each settle, shot and frames in dump.blood: once nothing is moving, text must reach 4.5:1 and symbols 3:1 against what is behind them. Two things are left out: text being typed in a field, and text over a background the toolkit can't work out, such as the gradient behind Veins.
- `readable` makes the same contrast check without waiting for the screen to stop, for one that never does, such as a slow folder opening. Give fades time to finish first.
- `expect view NAME`, `expect cut N` (files are cut and N items are selected) and `expect quit` check state you can't see in the text. `expect shows TEXT` needs a control that says exactly TEXT, or a symbol with that name, and lists what is on screen if there is none. `surfaces.vein` visits every surface this way, so add new ones there.
- Use `stall PATH`, `release PATH`, and `refuse PATH` for slow and inaccessible folders. `expect opening`, `expect refused` (`expect refused again` after a retry), `expect says TEXT` and `expect quit` check what Vein does about them. The examples exercise the assertions. Encode spaces in file assertion paths as %20.
- In a local replay, `shot NAME` saves a Metal PNG and `dump NAME` saves JSON with node count and row names. The external requests go to helpers.log.

# Budgets

Run `blood pkg fetch` after cloning. `make budgets` builds the release app, then runs the release-mode Blood benchmark twice in separate processes. `make check smoke` runs the complete CI suite. Each process rejects missing or unknown metrics and proves that increasing any one reading to its limit plus one fails the corresponding check. The printed change is the signed difference from the baseline in budgets.conf. A change to a limit needs a measured reason and a council review.

- Binary and bundle measurements count logical file bytes, including the ad hoc signature. Startup measures three complete launches of that bundle, from creating the synthetic home through listing, rendering an offscreen frame and exiting. It includes the shell and PNG write. Peak RSS is the benchmark process high-water mark in bytes.
- Frames at 1120 × 720 use the production scene and OutlineText. List and Grid scroll across 100,000 rows. Sizes and Veins fit their viewport, so each sample forces a full redraw. Test both ascending and mixed file sizes against a complete sort. Discard three warm-up frames, then take the median of eleven timings and the highest node, allocation and allocated-byte counts.
- Read and sort 100,000 synthetic files with the native fast reader. Search ten nested directories with 1,010 text files and require all 110 matching names and contents. Report median microseconds and maximum per-thread allocation costs over three runs. Fixture creation and cleanup are outside these measurements.
- Timing limits allow for shared runners. Compare against main on the same machine. Counts and size constrain changes even on fast hardware. These checks do not measure thread scheduling races, live progress during long copies or GPU presentation latency.
