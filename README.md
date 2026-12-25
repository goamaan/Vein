# Vein

**Turn any folder into a sortable table.** Vein is a native macOS file browser written in Blood. Describe a column, review the filenames, and ask Codex to label them. Filter or sort by those labels without moving a file.

## Run on a Mac

Use Apple Silicon, macOS 15 or later, Xcode Command Line Tools 16.3 or later, and [Blood 0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22). Browsing works without Codex.

```sh
blood pkg fetch
make check
make run
```

`make app` builds and ad hoc signs `dist/Vein.app` for local use. To start in a particular folder, pass an absolute path to the executable.

```sh
dist/Vein.app/Contents/MacOS/Vein "$HOME/Downloads"
```

## Try a column

1. Open a folder with names like `Atlas_proposal.pdf`, `Northwind_logo.png` and `Atlas_invoice.pdf`.
2. Press ⌘K and enter “Which client? Return just the client name, or Unknown.”
3. Review the names on this page. Choose **Send to Codex** or press ⌘Return. Escape cancels before sending.
4. Click the AI column header to sort, or filter by the suggested client. Use the same question on another page to fill more rows.

The filter matches names, kinds and generated labels in the current directory. Double-click or press Return to open an item with macOS. Use ⌘↑ for the parent folder, ⌘[ for back, ⌘R to refresh and ⇧⌘R to reveal in Finder.

## Data and limits

- The optional column requires a signed-in Codex CLI. The adapter targets the 0.180 CLI flags and checks Homebrew and the Codex app installation paths. Model requests use your account and may consume plan allowance or credits.
- Vein sends the question and up to 32 reviewed basenames with row IDs to the local CLI over stdin. Codex processes requests online. Filenames themselves can contain sensitive information. Vein does not include file bodies or directory paths in the classification payload.
- Responses are suggestions. Vein accepts one ordered plain-text label per row and never executes model output. If the folder changes in Vein during inference, the response is discarded. Explicitly refresh to pick up external disk changes.
- This is a read-only browsing prototype. It skips hidden entries. It keeps one question per folder session in memory. Refreshing, navigating away, clearing or quitting drops the labels. Changing the question replaces the previous column on success. Large directories may take time to list. Closing during a request can wait for the worker's timeout.
- The app uses Blood's UI package and its native AppKit and Metal host. No app-specific Swift is required. See [launch priorities](ROADMAP.md) for the planned work.
