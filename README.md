<p align="center"><img src="assets/Vein.svg" width="112" alt=""></p>
<h1 align="center">Vein</h1>
<p align="center">A fast, native Finder replacement for macOS, written in <a href="https://blood-lang.org">Blood</a>.</p>
<p align="center">Work in two folders at once. See what’s taking up space. Undo a move even after you quit.</p>

<p align="center"><strong><a href="https://github.com/goamaan/Vein/releases/download/v0.1.0/Vein-macOS.zip">Download Vein 0.1.0</a></strong> · Apple silicon · macOS 15 or later</p>

![Split View with Credits.txt selected in Studio and the Delivery folder open beside it](assets/screenshots/split.png)

## Keep both folders in sight

Select a folder and press `⌘\` to open it beside the one you’re in. **Tab** switches between the two lists. Select files and press **F5** to copy them across or **F6** to move them. The buttons at the bottom show where they’ll go.

If there’s already a `Credits.txt` in Delivery, Vein shows the sizes and dates side by side. Keep both copies, skip the file or replace it. For folders, you can also merge without overwriting files.

![Vein compares the two copies of Credits.txt and highlights Keep Both](assets/screenshots/replace.png)

**Changed your mind?** Press ⌘Z. Vein remembers up to 100 changes, even after you quit and reopen it. Put Back returns items Vein put in your Mac’s Trash to their original folders. [Some changes can’t be undone.](#good-to-know)

## See where your disk space went

In **Veins** (⌥⌘4), the thicker the branch, the more space it takes. Follow the thickest branch below and you’ll find 31.9 GB of your 32.2 GB in one folder, Studio. Double-click a folder to explore it, or switch to the **size map** (⌥⌘3) to compare files and folders by area.

![Veins shows the thick branch from Documents to Studio and a 12.8 GB Brand film folder inside it](assets/screenshots/veins.png)

## Stay on the keyboard

- **Find a file by a line you remember.** ⌘F filters the open folder as you type, then searches subfolders by name and looks inside text and code files up to 2 MB.
- **Flip through photos.** Press Space to peek, then use the arrow keys. The last picture stays visible until the next one is ready. Space also previews text. ⌥Space opens Quick Look.
- **Rename a whole selection.** Press F2 to replace text or number files in order. Preview the old and new names side by side before you apply the change.
- **Jump to a folder or run a command.** Press ⌘K and type a path or a command name. Try Open With to choose an app for up to 20 files without changing the default.
- **Paste paths into Terminal.** Choose Copy Shell-Quoted Path in ⌘K to quote each selected path separately. Copy Name and Copy Relative Path are there too. Right-click a folder to open it in Terminal.

## Fast in large folders

On an M1 Pro, Vein took about **0.5 ms per frame** to redraw a list while scrolling through 100,000 items in our [headless benchmark](https://github.com/goamaan/Vein/blob/v0.1.0/tests/README.md#budgets). The app is about **3.4 MB** installed. It has no network code and needs no account.

## Install

Open the ZIP, drag Vein to Applications, then open it there. Vein is signed with Developer ID and notarized by Apple.

## Keyboard shortcuts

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
| ⌘⌫, Delete | Move to Trash |
| ⌘Z, ⇧⌘Z | Undo, redo |
| ⌘F, ⌘K | Search, commands |
| ⌘T, ⌘W, ⌘1 to ⌘9 | New tab, close tab, go to tab |
| ⌘[, ⌘], ⌘↑ | Back, forward, enclosing folder |
| ⌥⌘1 to ⌥⌘4 | List, grid, size map, Veins |
| ⌘B, ⌘I | Sidebar, Get Info |
| ⇧⌘N, ⇧⌘. | New folder, hidden files |

## Good to know

- **Undo and other disks.** Permanent deletion can’t be undone. Vein also can’t undo changes that send files to another disk’s Trash. This includes moving files off that disk, trashing them there or replacing them there. Use Finder to restore those originals.
- **Trash access.** Without Full Disk Access, Vein shows only the items it put in the Trash itself.
- **Search.** ⌘F skips your Library folder and doesn’t search inside PDFs or Office documents.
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

Vein isn't taking pull requests, but [bug reports](CONTRIBUTING.md) are welcome.

[MIT license](LICENSE)
