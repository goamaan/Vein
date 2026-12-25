# Vein launch priorities

Lead with a short demo. Show a Downloads folder mixing three clients, ask for “Client”, sort by the inferred labels, then reveal one original in Finder. Include an ambiguous filename to show how Vein handles uncertainty.

| Rank | Feature | User benefit | Status |
| --- | --- | --- | --- |
| 1 | Describe a column | Turn names into sortable client, topic or version labels | Prototype, one column per session |
| 2 | Fast native browsing | Navigate, filter, sort, open and reveal without needing AI | Prototype, paged |
| 3 | Review before sharing | See the exact set of names before sending a request | Prototype, 32 per page |
| 4 | Saved views | Reopen a project across folders without moving originals | Planned |
| 5 | Editable labels | Correct guesses and reuse verified labels | Planned |
| 6 | Quick Look with evidence | Check a label against a document or image from the keyboard | Planned |
| 7 | Search by memory | Find a screenshot from a description using local OCR and indexing | Planned |
| 8 | Compare versions | Identify duplicates and tell revisions apart | Planned |
| 9 | Preview bulk changes | Inspect and exclude proposed renames or moves before applying | Planned |
| 10 | Undo a batch | Recover from a bad change with a journal and conflict checks | Planned |

## Why Blood first

The same language covers the UI, directory model, simulated filesystem tests and worker. Native rendering and the small local binary are useful for a daily utility. The Mac host still uses Apple's frameworks. Swift and AppKit would give more direct access to Quick Look, drag and drop, accessibility and system integration. Measure large-directory responsiveness and test VoiceOver and keyboard behavior before committing to wider distribution. Revisit the host if these features require maintaining a custom bridge.
