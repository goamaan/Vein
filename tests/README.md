# Scripted journeys

Run `make check` and `make smoke` locally, as CI does. Use `make e2e` for just the journeys, or `make replay SCRIPT=tests/browse.vein OUT=dist/captures` for one. Scripts are trusted test code. Use synthetic data only.

The separate Blood driver replaces the native entry point in a disposable build tree. It dispatches real UI input, renders with OutlineText and drains Vein’s reader, search, size and file operation queues synchronously. The clipboard is private to the scene and state. Helpers are logged instead of launched. Thumbnails are blank and there is no volume watcher. Each script starts in Work inside a fresh temporary home with its own Trash. The app bundle gets a separate test with the native host and Metal.

- Start with `dir Archive` and `file Archive/note.txt text`. Paths are relative to Work. Make directories before their children. File contents are one word. Modification times are fixed.
- Use `key Down`, `key f c`, `type text with spaces`, `button replace`, `move X Y`, `down X Y`, `up X Y`, `wheel X Y DY`, `size W H` and `motion full|reduced|instant`. Modifiers are c for Command, o for Option and s for Shift.
- Each input advances one frame. `frames N` advances N ticks of 16,666,667 ns. `settle` waits for jobs and motion, failing after 240 ticks. Check the scene at each settle and shot in dump.blood.
- Use `stall PATH`, `release PATH`, and `refuse PATH` for slow and inaccessible folders. `expect opening`, `expect refused` (`expect refused again` after a retry), `expect says TEXT` and `expect quit` check what Vein does about them. The examples exercise the assertions. Encode spaces in file assertion paths as %20.
- In a local replay, `shot NAME` saves a Metal PNG and `dump NAME` saves JSON with node count and row names. The external requests go to helpers.log.
