# Vein

**Give a folder a column you can describe.** Vein is a native Mac file browser written in Blood. A local Codex or Claude Code installation can suggest sortable labels from filenames. Search, OCR, Quick Look, saving views, comparing and organizing files work without a model.

## Run

Use an Apple Silicon Mac running macOS 15 or later with Xcode Command Line Tools 16.3+ and [Blood 0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22). The first build downloads the locked UI dependencies.

```sh
blood pkg fetch
make check
make run
```

`make app` builds and ad hoc signs `dist/Vein.app` locally. The binary accepts an absolute folder path as its first argument. This is a development build for local testing. It has no Developer ID signature or notarization.

## Start with a folder

- Click the path or press ⇧⌘G to go to a directory. ⌘↑ goes up, ⌘[ goes back, and ⌘R refreshes. Use the arrows to select, Return to open, ⌥Space for Quick Look and ⇧⌘R to reveal the item in Finder.
- ⌘F filters by name, type, label, comparison or indexed text. Save View stores your folder, filter and sort. Add an optional second absolute folder path to combine two directories. Saved views reference the originals.
- ⌘K opens the column review. Try **Client** on files named Atlas-proposal and Jasper-invoice. Check the names and press ⌘Return to send. Sort via the Label heading. Click a label to correct it. A green check indicates manual verification. The same question respects corrections. A new question replaces the current column, including its corrections.
- **Index Text** reads selected images, PDFs, Markdown, CSV, log and TXT files locally using Apple Vision, PDFKit and Blood. The search index lasts until folder reload. Label shows an indexed excerpt. Saved views only remember the query, so reindex before relying on text hits.
- **Compare** uses byte comparison to find exact copies. Revision groups are filename heuristics, such as draft, v2 or final.
- **Organize** adds a common prefix and/or moves regular files into an existing immediate subfolder. Review each change and uncheck exclusions before applying. **Undo** previews the latest batch, even after restart. Applying another batch replaces that history. Use disposable files first.

## AI setup

Use a current official CLI signed in with your subscription. Tested with Codex CLI 0.180.0 and Claude Code 2.1.358. Open **Settings** with ⌘, and choose a provider. Check connection checks CLI login, not model entitlement. Save the choice. If detection fails, enter the absolute path of your trusted executable.

- Codex uses ChatGPT login (`codex login`). GPT-6.2 Sol with low effort and Fast mode is the default. Priority processing may consume more allowance. Disable Fast if unsupported. GPT-6.1 Terra is another option.
- Claude Code uses Claude account login (`claude auth login`) and Haiku with low effort.
- The question and checked basenames with row IDs go to the CLI over stdin. Inference is online and may use credits. Don't include private information in the question or filenames. Vein requests no model tools and validates ordered, display-only responses. Vein never supplies document contents, OCR results or parent paths for classification. The CLI manages its own authentication and data practices.

## Boundaries

Each page contains up to 32 items. Review tools operate on the current page. Indexing reads up to 64 KiB of plain text, 32 MiB per image/PDF and 32 PDF pages. Results may be incomplete. Large or remote directories can pause browsing during enumeration. Quick Look runs independently of the analysis worker.

Vein stores settings, saved paths, labeled file paths, labels and the most recent batch journal in ~/Library/Application Support/Vein. Filesystem changes outside the app require a refresh. Renames refuse overwrites, links and cross-volume moves. Each rename is atomic, but an entire batch can partially succeed. Keep folders stable during writes. File identity checks cannot exclude concurrent source replacement between checking and moving. Use backups.

The UI package supplies the AppKit and Metal host. The app uses macOS command-line tools for opening files and Quick Look, a fixed JavaScript for Automation bridge to Vision and PDFKit, and a Darwin binding for exclusive renames. No Swift build step.

### Recovery limits

If a source disappears mid-batch and the partial journal also fails to save, the earlier full journal remains. Undo may then refuse the batch rather than risk moving the wrong item. Inspect both directories and preserve the journal before attempting further changes. This build has a single level of batch history.
