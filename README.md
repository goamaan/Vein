<p align="center"><img src="assets/Vein.svg" width="112" alt=""></p>
<h1 align="center">Vein</h1>
<p align="center">A fast, native Finder replacement for macOS, written in <a href="https://blood-lang.org">Blood</a>.</p>
<p align="center">Find duplicates by content, save searches and work in two folders at once.</p>

<p align="center"><strong><a href="https://github.com/goamaan/Vein/releases/download/v0.2.0/Vein-macOS.zip">Download Vein 0.2.0</a></strong> · 1.82 MB ZIP · Apple silicon · macOS 15 or later</p>

![Vein groups Teaser.mov and Preview.mov together because their contents match](assets/screenshots/duplicates.png)

## Find the same file under different names

Is `Teaser.mov` in Archive the same video as `Preview.mov` in Delivery’s Trailers folder? Press ⌘K and choose **Find Duplicates**. Vein compares file contents in the open folder and its subfolders. In this example the two videos match byte for byte.

Press Return to reveal a copy in its folder. **Show Duplicates** in ⌘K brings back the last results. The scan never deletes anything.

## Save a search you’ll use again

Press ⌘F in a project folder and type `kind:pdf size:>5mb` to find large PDFs. Click the bookmark to save the folder and query together. Next time, type **Saved Search** in ⌘K and choose it to see what matches now.

- **Search this folder.** ⌘F filters the open folder, then searches subfolders by name and looks inside text and code files up to 2 MB. Combine a phrase with filters like `modified:week` or `ext:csv`.
- **Search by Finder tag.** Select a file or folder and choose **Tags** in ⌘K to add or remove a tag. Try `tag:"Needs Review"` in ⌘F.
- **Search with Spotlight.** In ⌘K, **Search This Mac** finds names across your Mac. **Search Document Contents** looks inside indexed PDFs and Office documents under the open folder. Both use the local Spotlight index and show up to 100 results.

## Keep both folders in sight

![Split View with Credits.txt selected in Studio and the Delivery folder open beside it](assets/screenshots/split.png)

Select a folder and press `⌘\` to open it beside the one you’re in. **Tab** switches between the two lists. Select files and press **F5** to copy them across or **F6** to move them. The buttons at the bottom show where they’ll go.

If there’s already a `Credits.txt` in Delivery, Vein shows the sizes and dates side by side. Keep both copies, skip the file or replace it. For folders, you can also merge without overwriting files.

![Vein compares the two copies of Credits.txt and highlights Keep Both](assets/screenshots/replace.png)

**Changed your mind?** Press ⌘Z. Vein remembers up to 100 changes, even after you quit and reopen it. Put Back returns items Vein put in your Mac’s Trash to their original folders. [Some changes can’t be undone.](#good-to-know)

## See where your disk space went

In **Veins** (⌥⌘4), the thicker the branch, the more space it takes. Here, Archive takes up 25.9 MB, and 18.9 MB of that is the video we found in two places. Double-click a folder to explore it, or switch to the **size map** (⌥⌘3) to compare files and folders by area.

![Veins shows the Studio folder branching into Archive, Delivery and other folders, with Teaser.mov inside Archive](assets/screenshots/veins.png)

## Stay on the keyboard

- **Flip through photos.** Press Space to peek, then use the arrow keys. The last picture stays visible until the next one is ready. Space also previews text. ⌥Space opens Quick Look.
- **Rename a whole selection.** Press F2 to replace text, add a prefix or suffix, or number files in the order shown. Choose the starting number and digit count, then preview the changes side by side.
- **Jump to a folder or run a command.** Press ⌘K and type a path or a command name. Try Open With to choose an app for up to 20 files without changing the default.
- **Paste paths into Terminal.** Choose Copy Shell-Quoted Path in ⌘K to quote each selected path separately. Copy Name and Copy Relative Path are there too. Right-click a folder to open it in Terminal.

## Fast in large folders

On an M1 Pro, the median time to redraw the list while scrolling through 100,000 items was **under 1 ms** in our [headless benchmark](https://github.com/goamaan/Vein/blob/v0.2.0/tests/README.md#budgets). The app is about **3.45 MB** installed. It has no network code and needs no account.

## Install

Open the ZIP, drag Vein to Applications, then open it there. Vein is signed with Developer ID and notarized by Apple.

## Keyboard shortcuts

These are the defaults. In **Settings**, you can reduce motion, use Return to rename files or make the Delete key do nothing.

| Shortcut | Action |
| --- | --- |
| Return, ⌘↓ | Open |
| Space, ⌥Space | Peek, Quick Look |
| F2 | Rename one or more files |
| `⌘\` | Open or close Split View |
| Tab, F5, F6 | Switch panes, copy across, move across in Split View |
| ⌘C, ⌘X, ⌘V | Copy, cut, paste |
| ⌥⌘V | Move the copied files here |
| ⌘D | Duplicate |
| ⌥⌘C | Copy absolute paths |
| ⇧⌘H, ⇧⌘D, ⇧⌘O, ⌥⌘L | Home, Desktop, Documents, Downloads |
| ⌘⌫, Forward Delete | Move to Trash |
| ⌘Z, ⇧⌘Z | Undo, redo |
| ⌘F, ⌘K | Search the current folder, open commands |
| ⌘, | Settings |
| ⌘T, ⌘W, ⌘1 to ⌘9 | New tab, close tab, go to tab |
| ⌘[ or Delete | Back |
| ⌘], ⌘↑ | Forward, enclosing folder |
| ⌥⌘1 to ⌥⌘4 | List, grid, size map, Veins |
| ⌘B, ⌘I | Sidebar, Get Info |
| ⇧⌘N, ⇧⌘. | New folder, hidden files |

## Good to know

- **Undo and other disks.** Permanent deletion can’t be undone. Vein also can’t undo changes that send files to another disk’s Trash. This includes moving files off that disk, trashing them there or replacing them there. Use Finder to restore those originals.
- **Trash access.** Without Full Disk Access, Vein shows only the items it put in the Trash itself.
- **Duplicates.** Vein skips empty files, links, app bundles and cloud placeholders. Matching files can have different tags or other metadata.
- **Search.** ⌘F skips your Library folder when searching from Home. For text inside PDFs and Office files, use **Search Document Contents** in ⌘K.
- **Tags.** Edit one item at a time on a writable APFS or HFS volume. ⌘Z undoes a tag change.
- **Favorites.** Select a folder and press ⌃⌘T to add it to the sidebar. Use Edit next to Favorites to reorder shortcuts. Removing a shortcut leaves the folder alone.
- **Permissions.** ⌘I shows the POSIX permissions for the selection or, with nothing selected, the open folder. Access lists and macOS privacy controls also affect what you can do.
- **Local data.** Vein keeps settings and undo history in `~/Library/Application Support/Vein`.

## Build from source

To build Vein yourself, you need an Apple silicon Mac with macOS 15 or later, Xcode Command Line Tools 16.3 or later, and [Blood 0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22).

```sh
git clone https://github.com/goamaan/Vein.git
cd Vein
blood pkg fetch
make run
```

This builds `dist/Vein.app` and opens it. Drag the app to Applications to keep it.

By default, `make app` signs the app only for this Mac, so macOS asks for permissions again after each build. Use `make app SIGN="Apple Development"` to sign with your own certificate instead.

## The code

Everything is in `src`. `ops.blood` makes every change to your files, `folder.blood` reads folders, `browser.blood` holds what the window knows, and `window.blood`, `views.blood`, `veins.blood` and `sheets.blood` draw it. `make verify` runs the [full checks](tests/README.md).

Vein isn't taking pull requests, but [bug reports](https://github.com/goamaan/Vein/issues/new/choose) are welcome. See [Contributing](CONTRIBUTING.md) to build your own version.

[MIT license](LICENSE)
