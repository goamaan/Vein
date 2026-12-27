# What comes next

Select one item and choose Edit Permissions in ⌘K or Edit in Get Info. Use Tab and Space to adjust access, Return to apply and Esc to cancel. Folder changes leave the items inside alone. Vein keeps owner read access and folder traversal so you can undo the edit.

Editing requires a file or folder you own on a writable local APFS or HFS volume that enforces ownership. Vein leaves links, access control lists and special permissions alone. It never asks for administrator privileges. Apply, undo and redo check the item, owner, group and mode on the open file before writing, then verify the result. Another app can still change access during that brief interval.

Settings (⌘,) lets you match Reduce Motion on macOS or reduce motion in Vein, use Return to open or rename the selection, and choose whether Delete goes back. ⌘↓ still opens files and F2 still renames them.

With multiple items selected, F2 previews a batch rename. Use ⌘1 for Replace Text, ⌘2 for Add Text and ⌘3 for Name and Number. Add Text inserts a prefix or a suffix before the file extension. Numbering follows the visible order and accepts a starting number and a minimum width.

Find Duplicates in ⌘K groups matching file contents in the current folder and below it. Press Return to reveal a match. Use Show Duplicates in ⌘K to reopen the last scan without reading the files again. Esc cancels a scan. It skips empty files, links, app bundles and cloud placeholders. It compares the data in each file, so tags and other metadata can differ. The scan reports limits and skipped items and never deletes anything.

From duplicate results, choose Show on Size Map (⌥⌘3) to see which files belong to each set and how many copies are inside each folder. Open a folder to look inside. The map shows the largest items, so small copies may only appear in Results. The counts describe the last scan. If Vein detects a change, Scan Again (F5) checks the original folder. Results or Esc returns to the list and restores the previous view. Esc clears a selection first. The map starts with nothing selected and uses the ordinary file commands.

After a complete scan, use **Select Extra Copies** in Find Duplicates (⌥⌘E) or ⌘K. Review the selection in List, including copies in subfolders. Vein leaves the oldest modified file in each set unselected. Ties use the shortest path, then name order. Change the selection to choose which files to keep. Results or Esc returns without selecting anything.

Move to Trash (⌘⌫) refuses the whole command if a set has no copy left unselected. Vein checks file identities, sizes and modification times again before moving a set and skips sets that changed. It does not compare contents again. It can miss an edit with the same length and restored timestamp, or a change between the check and the move. Undo restores local moves. Use Finder to restore files on other disks.

Use Tags in ⌘K or Get Info to add or remove a Finder tag on one item at a time. Select a tag in Get Info or search for `tag:Blue` or `tag:"Needs Review"` to find matching items. Tag changes support undo and redo. Editing requires a writable APFS or HFS volume and a regular file or folder with a stable identity. Vein leaves legacy Finder labels alone and refuses to remove a tag if its colour would remain as a legacy label.

Search now accepts filters such as `kind:pdf`, `ext:csv`, `size:>5mb`, `modified:week`, `before:2026-01-01` and `after:2025-06-30`. Combine them with a name or phrase in ⌘F. The bookmark saves the folder and query. Type “Saved Search” or part of the query in ⌘K to run it again.

In ⌘K, Search This Mac looks for names. Search Document Contents looks inside indexed PDFs and Office documents under the open folder. Both search the local Spotlight index on Return, so unindexed files won’t appear. Results are limited to 100 and reveal the item in its folder.

Split View opens a selected folder beside the current one with ⌘\. With no folder selected it opens the same location in both panes. Use Tab to switch lists, F5 to copy, F6 to move, and ⌘R to refresh both. Close Split View to keep the active pane. Both panes use List while split.

Peek now keeps the last picture visible between images. Open With, favorites ordering, permission details and path shortcuts are in place.

The order reflects how often we expect a feature to help, the time it saves and what it takes to build safely. These are estimates, not usage data.

| Priority | Work | Expected use | Benefit | Cost |
| --- | --- | --- | --- | --- |
| 1 | Light appearance and more keyboard settings | Daily for people who need them | Make the window comfortable to use | Medium |
| 2 | Rename presets | Occasional | Save repetitive work | Medium |
| 3 | Organize into folders with a preview of every move | Occasional | Sort a backlog in one pass | Large |

Sorting by kind will stay local. Any future AI naming help would be optional and show exactly what would be shared.
