# What the page and the icons have to be

## The page

| Part | What it does |
| --- | --- |
| Family header | The name, the links of this website, light and dark, the same on all family websites |
| First picture | Three icons in five true sizes on the Silk wallpaper, which says in one look what is special here |
| Tools | Search, size, ground. They stay at the top while the icons scroll, on a wide screen |
| Categories | One press shows one category; the numbers say how many it holds |
| Icons | All of them, on one page, each with its name; the size is a real file of that size, never a scaled one |
| Panel | One icon: light and dark, its pixels at 16, 20, 24 and 48, its true sizes, in a title bar and on a taskbar, all downloads |
| Page of an icon | The same as the panel, with an address of its own at `/icons/<name>/` |
| Take all of them | A pack for Windows, one for a Mac and one for Linux, with how to install them; everything, drawings only, icon files only, and the catalogue; under them the newest release, how to check it, and all releases |
| Family footer | Every other website of the family |

- The address keeps the view: `/?q=folder&in=files&size=32&on=dark#folder_music` opens it again.
- The keys: `/` goes to the search, left and right go to the next icon, Escape closes the panel.
- The search finds what a person calls a thing (`trash`, `gear`, `usb`), not only its name. The words stand in `catalogue.json`.
- Widths: 390 and 1280 pixels are drawn on purpose; everything between flows. Light and dark both.
- Without scripts all icons, their pages and downloads are there.
- Colours and type come from the site kit in `tools/common/site/`, which this repository owns for Icons, Cursors, Wallpapers and Sounds.

## The page that makes a folder

`/make/` builds a folder in any of twelve colours, with a sign on it, in the visitor's browser. A visitor sees the finished folder at once and changes one thing at a time.

| Part | What it does |
| --- | --- |
| The folder | Large, on a light and on a dark ground, and under it at 16, 20, 24, 32, 48 and 64 pixels as they really are |
| Colour | Twelve folders in their colours, one press each; the name of the chosen one stands beside the heading |
| Sign | Four ways: the pictures of the folder icons, a symbol of Iodine, one or two letters, a picture of one's own. Nothing is one of them |
| Symbols | A search and the symbols it finds, 60 at a time. They are loaded when somebody asks for them |
| Take it | The ICO first, then SVG for 48, 24, 20 and 16 and a PNG in each size. Under it how a folder gets its icon in Windows and on a Mac |

- At 1280 the folder and its files stay at the left while the choices scroll at the right. At 390 the folder comes first, smaller, then the choices, then the files.
- The controls are those of the first page: the row of choices, the field, the buttons. No new colour and no new shape, the folders are the colour of this page.
- The address keeps the folder: `/make/?colour=violet&sign=heart`, `&face=music` or `&text=AB`. A picture of one's own stays in the browser, so the address cannot hold it, and the page says so.
- A sign at 16 and 24 is another drawing: the filled form of the symbol on the grid of 16, larger on the folder and without what is thinner than a pixel.
- Every choice works with the keyboard and says what it is. Light and dark both, and in a theme with few colours the folder keeps its colours.
- Without scripts the page says that it needs them and leads to the folder icons of the set.

## What an installer survives

The scripts of `install/` change what a person has now, so they note it first. Three rules hold for each row: only the system's own "not found" means that something is not there, a note goes only when what it says is back, and on Windows a folder carries the number of its own note, so the note goes where the folder goes. A row holds when its test passes; the tests run on every system of `.github/workflows/packs.yml`.

| What happens | Linux | Mac | Windows |
| --- | --- | --- | --- |
| The note may not be looked at | L1 | M1 | W1 |
| The note is there and cannot be read | L2 | M2 | W1 |
| A theme, a folder or its icon may not be looked at | L1 | M1 | W1 |
| The desktop or the registry does not answer | L3 | M2 | W1 |
| A program that the script calls fails, at any of its calls | L4 | M2 | none is called |
| A file cannot be written or replaced | L4 | M2 | W2 |
| A run is cut off, and another follows | L4 | M3 | W3 |
| It is installed twice | L5 | M4 | W3 |
| Something else was chosen after the installation | L5 | M4 | W4 |
| A folder was moved, once, twice or to where another one stood | has none | not moved by a Mac | W5 |
| It was moved, and the pack was installed again there | has none | not moved by a Mac | W5 |
| Two folders of one kind, each with an icon of its own | has none | one of each kind | W5 |
| The drive of a folder is away | has none | the home is one drive | W6 |
| The same person uses another desktop | L6 | has one | has one |
| Two runs at the same moment | L7 | M5 | W7 |

| Test | Where it is |
| --- | --- |
| L1 | `tests/desktops/icons.sh`, "cannot be looked at": the note, the note of the other desktop, the theme |
| L2 | `tests/desktops/icons.sh`, "a note that cannot be read" |
| L3 | `tests/desktops/icons.sh`, "a desktop that does not answer" |
| L4 | `tests/desktops/icons.sh`, "Each tool fails once": every call of twelve programs, two states |
| L5 | `tests/desktops/icons.sh`, "twice" and "a theme that was chosen since then" |
| L6 | `tests/desktops/icons.sh`, "removed from the other desktop" |
| L7 | `tests/desktops/icons.sh`, "two runs at the same moment" |
| M1 | `tests/packs_mac.sh`, "a folder that macOS keeps from the Terminal", its icon, and the list |
| M2 | `tests/packs_mac.sh`, "each tool fails once": every call of eight programs, there and back |
| M3 | `tests/packs_mac.sh`, "a run that was cut off after its note" |
| M4 | `tests/packs_mac.sh`, "a second run" and "chosen later" |
| M5 | `tests/packs_mac.sh`, "two runs at the same moment" |
| W1 | `tests/packs_windows.ps1`, "what may not be looked at": the note, a file, a folder and a value |
| W2 | `tests/packs_windows.ps1`, "a folder that can be read and not written" and "an update that is cut off" |
| W3 | `tests/packs_windows.ps1`, "a second installation" and "a run that is cut off" |
| W4 | `tests/packs_windows.ps1`, "a line that was written since then" and "chosen since then" |
| W5 | `tests/packs_windows.ps1`, "a folder that the person moved": seven ways, and what 1.3.0 left |
| W6 | `tests/packs_windows.ps1`, "a folder on a drive that is away" |
| W7 | `tests/packs_windows.ps1`, "two runs at the same moment" |

Outside, because no script can know it: a note that somebody edited or deleted, and a disk that loses what it said it wrote.

## The icons

[The art rules](../docs/icons.md) hold the grid, light, colours and tests. An icon is ready when its four drawings pass `python3 tools/check.py`, its row stands in `catalogue.json`, and a person who sees it without its name says what it is.
