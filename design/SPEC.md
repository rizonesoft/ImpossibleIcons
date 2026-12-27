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

## The icons

[The art rules](../docs/icons.md) hold the grid, light, colours and tests. An icon is ready when its four drawings pass `python3 tools/check.py`, its row stands in `catalogue.json`, and a person who sees it without its name says what it is.
