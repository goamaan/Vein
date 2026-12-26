<p align="center"><img src="assets/Vein.svg" width="112" alt=""></p>
<h1 align="center">Vein</h1>
<p align="center">A fast, small Finder alternative for the Mac, written in <a href="https://blood-lang.org">Blood</a>.</p>

![The Veins view: a folder drawn as branches, each as thick as the space it takes](assets/screenshots/veins.png)

- **Fast.** On an M1 Pro, scrolling a folder of 100,000 files takes about 1.5 ms per frame.
- **Small.** The app is about 3 MB, and it's native: no web view and no account.
- **Safe.** Vein asks before it replaces anything, and ⌘Z takes back almost every change, even after you quit.
- **Private.** Vein has no network code.

## Download

[Download Vein 0.1.0](https://github.com/goamaan/Vein/releases/download/v0.1.0/Vein-macOS.zip) for Apple silicon Macs running macOS 15 or later.

Open the ZIP, drag Vein to Applications, then open it there. Vein is signed with Developer ID and notarized by Apple.

## Build from source

To build Vein yourself, you need an Apple Silicon Mac with macOS 15 or later, Xcode Command Line Tools 16.3 or later, and [Blood 0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22).

```sh
git clone https://github.com/goamaan/Vein.git
cd Vein
blood pkg fetch
make run
```

This builds `dist/Vein.app` and opens it. Drag the app to Applications to keep it.

## What it does

**See where your space went.** The size map draws a folder by how much room each item takes, and opening one zooms into it. Veins draws the folder as branches: the thicker the branch, the more it holds.

**Look without opening.** Space shows a picture, the start of a text file, or the facts about anything else. Use the arrow keys to step through pictures. The last picture stays on screen until the next is ready.

**Check permissions.** ⌘I shows the selected item’s POSIX mode and the permissions for its owner, group and everyone else. With nothing selected, it shows the open folder. Access lists and macOS privacy controls can affect what you can do.

**Keep folders close.** Right-click a folder and choose Add to Sidebar, or press ⌃⌘T. Edit next to Favorites lets you reorder your folders and the standard ones. In ⌘K, use Move Favorite Up or Down. Removing a shortcut leaves the folder alone.

**Choose an app.** Right-click up to 20 files and choose Open With, or find it in ⌘K. Type to filter the apps macOS lists for all the selected files. This opens them once without changing the default. Terminal is offered separately for folders.

**Find things.** ⌘F filters the open folder as you type, then looks through every folder below it, first at names and then inside text and code files up to 2 MB. ⌘K runs any command, jumps to a folder, or opens a path you type.

**Work with paths.** Right-click to open a folder in Terminal. For a file, Terminal opens its enclosing folder. In ⌘K, try Copy Name, Copy Relative Path or Copy Shell-Quoted Path. The last one quotes each absolute path separately for pasting into a shell.

**Copy without surprises.** When a name is taken, choose Replace, Merge, Keep Both or Skip, for one item or all of them. Merge never overwrites. Cancelling a copy never leaves a half-copied file.

![Vein asks whether to replace, skip or keep both files](assets/screenshots/replace.png)

**Change your mind.** Undo covers the last 100 changes and survives a restart. Put Back returns a file from the Trash to where it came from.

**And the rest.** Tabs, list and grid views, folder sizes, renaming many files at once, a details pane, zip, and drag and drop with other apps.

## Keys

| Key | Does |
| --- | --- |
| Return, ⌘↓ | Open |
| Space, ⌥Space | Peek, Quick Look |
| F2 | Rename |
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

- **Trash:** macOS hides it from apps without Full Disk Access. Until you allow that, Vein shows only what it put there itself.
- **Permissions:** `make app` signs the app only for this Mac, so macOS asks for them again after each build. `make app SIGN="Apple Development"` signs with your own certificate instead, which should keep them.
- **Other disks:** a file you replace on another disk goes to that disk's Trash, and Vein can't undo it.
- **Version 0.1.0** skips your Library folder in search. It can show permissions but can’t edit them, tag files or search PDF and Office document contents.
- **When building from source**, you can use Edit Permissions in ⌘K or Get Info on one file or folder you own. Preview the mode before applying it. ⌘Z restores the previous mode if the item and permissions still match. See the [roadmap](ROADMAP.md) for limits and other changes since 0.1.0.
- **Settings and undo history** are kept in `~/Library/Application Support/Vein`.

## The code

Everything is in `src`. `ops.blood` makes every change to your files, `folder.blood` reads folders, `browser.blood` holds what the window knows, and `window.blood`, `views.blood`, `veins.blood` and `sheets.blood` draw it. `make check` runs the tests.

Vein isn't taking pull requests, but [bug reports](CONTRIBUTING.md) are welcome.

[MIT license](LICENSE)
