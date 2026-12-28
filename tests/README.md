# Scripted journeys

Run `make verify` in your Git checkout. It queues local verification runs using the shared Git directory. Direct calls to other targets do not join the queue. It runs the same checks as CI and leaves the tested bundle in `dist/Vein.app`. In a source archive, use `make check smoke app` directly. Keep the goals together so the app is linked and signed once. Use `make e2e` for just the journeys, or `make replay SCRIPT=tests/browse.vein OUT=dist/captures` for one. Scripts are trusted test code. Use synthetic data only.

The separate Blood driver replaces the native entry point in a disposable build tree. It dispatches real UI input, renders with OutlineText and drains Vein’s reader, search, size and file operation queues synchronously. The menu bar needs a real window, so `src/menu_tests.blood` builds the menus in a bar of its own. The clipboard is private to the scene and state. Helpers are logged instead of launched. Thumbnails are blank and there is no volume watcher. Each script starts in Work inside a fresh temporary home with its own Trash. The app bundle gets a separate test with the native host and Metal.

- Start with `dir Archive` and `file Archive/note.txt text`. Paths are relative to Work. Make directories before their children. File contents are one word. Modification times are fixed.
- `expect selection a.txt b.txt` checks the entire selection in listing order. `expect held-selection` checks that a press on one of several selected files is still pending. `expect no-drag` checks that no drag or list of files to drag is active.
- Use `mode PATH 644` on a fixture to set a known POSIX mode (600, 644, 700 or 755). `expect mode PATH 644` checks it on disk. `expect permission-focus Owner Write` checks the focused control in the permission editor. Use `stall PATH` to delay a permission read and `expect permission-focus close` for Cancel or Close.
- `replace PATH VALUE` atomically replaces a declared synthetic file outside Vein while keeping its fixed timestamp. `expect unselected` requires an empty selection. `vanish PATH` deletes a declared file and `appear NAME VALUE` adds one to Work, as another program would.
- Use `key Down`, `key f c`, `type text with spaces`, `button replace`, `move X Y`, `down X Y`, `up X Y`, `wheel X Y DY`, `menu X Y [ROW]` for a right click, on that row or on whatever is there, `size W H` and `motion full|reduced|instant`. Modifiers are c for Command, o for Option, s for Shift and t for Control. `expect name shown` and `expect name hidden` say whether the whole name being typed is in sight.
- `choose TITLE` picks an item from the File or Go menu, by sending the window what the menu bar sends. `expect dimmed TITLE` needs it to be unavailable.
- `item TITLE` clicks what the right-click menu, or anything else on screen, calls exactly TITLE. `expect no-menu` needs the right-click menu to be closed. See `slow-menu.vein`, and `slow-command.vein` for the same with ⌘K.
- Each input advances one frame. `frames N` advances N ticks of 16,666,667 ns. `settle` waits for jobs and motion, failing after 240 ticks. Check the scene at each settle, shot and frames in dump.blood: once nothing is moving, text must reach 4.5:1 and symbols 3:1 against what is behind them. Two things are left out: text being typed in a field, and text over a background the toolkit can't work out, such as the gradient behind Veins.
- `readable` makes the same contrast check without waiting for the screen to stop, for one that never does, such as a slow folder opening. Give fades time to finish first.
- `expect view NAME`, `expect cut N` (files are cut and N items are selected) and `expect quit` check state you can't see in the text. `expect shows TEXT` needs a control that says exactly TEXT, or a symbol with that name, and lists what is on screen if there is none. `expect hovering` needs something under the pointer. `surfaces.vein` visits the window’s surfaces this way, and `surfaces-split.vein` those of Split View, so add new ones there.
- `double-click-time MS` sets how quick a double-click has to be, as System Settings does. It starts at 500. Two clicks with `frames N` between them are N + 2 frames apart. See `double-click-speed.vein`.
- `size W H` changes the window without moving the pointer, as tiling from the keyboard does. Vein is told the new size with whatever comes next, as macOS would tell it. `expect fitted` needs Vein to know the size the list was drawn at, `expect in-view` needs the whole selected row on screen, and `expect previews` needs a picture asked for in every Grid cell on screen. See `resize.vein`.
- `button NAME` answers a question about a name that is taken. `hold NAME` presses the same button with the mouse, and `let-go` lets go of it, so a script can do something in between. See `held.vein`.
- `stall-work` holds queued file changes until `release-work` while folder reads continue. `expect scroll 56` checks the list’s scroll offset in points.
- Use `stall PATH`, `release PATH`, and `refuse PATH` for slow and inaccessible folders. `expect opening`, `expect refused` (`expect refused again` after a retry), `expect says TEXT` and `expect quit` check what Vein does about them. The examples exercise the assertions. Encode spaces in file assertion paths as %20.
- In a local replay, `shot NAME` saves a Metal PNG and `dump NAME` saves JSON with node count and row names. The external requests go to helpers.log. `expect opened a.txt b.txt` checks every file opened since the script began, in order. See `double-click.vein`.

## Parallel CI

For PRs, the owner runs `make verify-pr PR=123` on a trusted Mac branch before pushing the final head or marking ready. See [the verification steps](../CONTRIBUTING.md). GitHub checks the recorded result against its merge checkout on Linux. For a release, GitHub runs the Mac suite independently on the exact main SHA. Both Mac paths use `make -j2 -f scripts/ci.mk ci-all`. It runs the same commands as `make check smoke`. Repository rules run first. Driver builds can then overlap the language checks and app build. The app waits for the language checks because they use the same Blood store. Both budget passes run after all builds, scripted journeys and native callbacks finish. Smoke runs last.

# Budgets

The local `verify-pr` guard reads the `# verify-pr.text-end` directive in [budgets.conf](budgets.conf). It checks the largest section end relative to the Mach-O `__TEXT` segment start, including headers and alignment but excluding padding at the end of the segment. Missing or incomplete measurements fail verification. This early warning runs only on the review Mac. Ready same-repository `release/v*` PRs must also pass the actual executable and bundle limits on GitHub macOS.

In [the matched signing run](https://github.com/goamaan/Vein/actions/runs/52109469942), the hosted binary used 113,872 bytes outside `__TEXT`. With 188 pages it measured 3,194,064 bytes. Another 16,384-byte page would exceed the 3,200,000-byte limit. The hosted section end was 5,264 bytes higher than local (3,069,876 vs 3,064,612), also true for [the three-helper build](https://github.com/goamaan/Vein/actions/runs/52107461663) (3,067,828 vs 3,062,564). The local guard reserves 6,144 bytes from 3,080,192. Re-measure after a toolchain change. Raising the guard requires new paired measurements in the PR.

Run `blood pkg fetch` after cloning. `make budgets` builds the release app, then runs the release-mode Blood benchmark twice in separate processes. `make check smoke` runs the complete CI suite. Each process rejects missing or unknown metrics and proves that increasing any one reading to its limit plus one fails the corresponding check. The printed change is the signed difference from the baseline in budgets.conf. A change to a limit needs a measured reason and a council review.

- Binary and bundle measurements count logical file bytes, including the ad hoc signature. Startup measures three complete launches of that bundle, from creating the synthetic home through listing, rendering an offscreen frame and exiting. It includes the shell and PNG write. Peak RSS is the benchmark process high-water mark in bytes.
- Frames at 1120 × 720 use the production scene and OutlineText. List and Grid scroll across 100,000 rows. Sizes and Veins fit their viewport, so each sample forces a full redraw. Test both ascending and mixed file sizes against a complete sort. Interleave five rounds per view. Each round discards three warm-up timings and takes the median of eleven forced redraws. Gate the median of those five wall times, including blocking waits. Gate the maximum node count across all frames and maximum allocations and allocated bytes across all measured frames. Both processes must pass independently.
- Read and sort 100,000 synthetic files with the native fast reader. Search ten nested directories with 1,010 text files and require all 110 matching names and contents. Report median microseconds and maximum per-thread allocation costs over three runs. Fixture creation and cleanup are outside these measurements.
- Timing limits allow for shared runners. Compare against main on the same machine. Counts and size constrain changes even on fast hardware. The worker tests in `src/worker_tests.blood` exercise reordered replies, copy progress and cancellation with a manual clock. They do not exercise the OS scheduler or measure GPU presentation latency.

# Release compiler and native callbacks

`make app`, the budget driver, and `make host-check` share `--release --opt 2 --lto full`. `make run` keeps the faster default release compile for everyday development. The scripted driver still defaults to development mode. To repeat a journey against the release compiler, use `bash scripts/build-check.sh replay --release --opt 2 --lto full` followed by `dist/replay/run tests/*.vein`.

Full LTO can make native callback names private. The separate headless host checks all nine callback paths through their actual function pointers. It posts a native resize for a fill-only view, checks progress during a real synthetic folder copy, and dispatches right-button down and up, drag enter, drop, exit, end and source mask through AppKit. Its test-only selectors are confined to the disposable driver manifest. No real drag session, external application or system clipboard is involved.

## Packaged build hand checks

Use the exact candidate bundle in a fresh account or an isolated test folder. Never replace or drive the owner's installed copy. Use synthetic files only and record the commit, checksum, macOS version and results.

1. Resize the browser continuously from wide to narrow and back. Check redraw, scrolling and pointer hit targets.
2. Right-click a file, use the context menu and the menu bar, then check the matching keyboard actions.
3. Drag a synthetic file out to Finder and drop a different one in. Cancel another drag outside the window. Check the destination, source and drag highlights.
4. Start a long copy. Check progress, Cancel, cleanup and undo for completed items.
5. Open a synthetic file with Option-Space. Check Quick Look and close it. Check Space separately for Peek.

## Disposable experiments

For a one-off comparison or a deliberately broken build, use a trusted commit and a foreground command. For example, run `bash scripts/experiment.sh origin/main bash -ec 'blood pkg fetch && make budgets'` from the repository root. The helper prints the resolved commit, exports tracked source with Git, and removes its private source, build and temporary directories on exit. Redirect any measurements you need to keep outside the copy.

The copy has no Git history, uncommitted edits or warm build cache. Batch related steps in one command. Use the normal worktree for iteration and final verification. This helper does not sandbox commands or clean up writes elsewhere. A forced kill can leave its temporary directory behind.
