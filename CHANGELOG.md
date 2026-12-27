# What changed

An icon that is new, redrawn or taken away gets a line here. Each version is [a release](https://github.com/rizonesoft/ImpossibleIcons/releases) with its archives and checksums, and [the guide](docs/use.md#is-what-i-downloaded-whole) says how to check one archive or all.

## 1.3.1 (2026-12-27)

- Each ICO holds plain bitmaps up to 128 pixels and a PNG for 256. Programs on the .NET Framework drew noise from the small ones before; Windows itself reads both.
- The packs take more care of what you had: nothing that cannot be read is taken for "not there", and a folder that you moved gets back its own icon.

## 1.3.0 (2026-12-27)

- Packs for the whole computer. Linux gets a light and a dark theme for GNOME and KDE Plasma with 325 standard names, the Mac an `.icns` of each icon with sizes from 16 to 512 pixels, and Windows a script that gives the desktop, the drives and the user folders these icons and can bring back what was there.
- For high contrast the hard drive shows its lid and its front, and the torrent file a magnet with long arms. An outside reader names both at 16 pixels now.

## 1.2.0 (2026-12-27)

- A set for high contrast: 128 icons for system, tools, settings, access, files, folders and devices, in two flat colours for a black and for a white ground, as SVG and as PNG of 16, 24, 32 and 48 pixels. `contrast/index.json` leads to every file.
- Projects, archives and phone storage are drawn again: a briefcase, a zipper with its pull, and a memory card beside the phone. An outside reader names them at 16 pixels now.
- CSV file is new: a page with a small table and a comma, for `.csv` and `.tsv`, which showed the page of a data file before.
- Icon file shows the letters ICO under its three small icons, so it is not taken for a page of pictures.

## 1.1.0 (2026-12-26)

- Nineteen kinds of file: spreadsheet, presentation, database, data, web page, vector drawing, e-book, subtitle, playlist, 3D model, icon, cursor, script, settings, log, certificate, key, shortcut and torrent.
- Fifteen devices: phone, tablet, laptop, monitor, headphones, microphone, game controller, battery, router, media server, television, watch, memory card, phone storage and Bluetooth.
- Six folders: projects, games, code, archives, shared and favourites.
- Every icon has a drawing of its own for 20 pixels, the size that a screen at 125 percent shows in place of 16.
- PNG files of 20, 40, 60 and 80 pixels, and 20 and 40 in every ICO: sharp at 125 and 250 percent.
- PDF file: at 16 pixels the red band is lower and shows more of the page.

## 1.0.0 (2026-12-25)

The first release: 129 colour icons for programs, files, folders, settings and devices. Each has three drawings (SVG, with one of its own for 24 and one for 16 pixels), nine pictures (PNG from 16 to 256 pixels) and one ICO file for Windows.

- `impossible-icons-1.0.0.zip` holds everything, with `catalogue.json`: the names, categories and search words.
- `impossible-icons-svg-1.0.0.zip` holds only the drawings.
- `impossible-icons-ico-1.0.0.zip` holds only the ICO files.

`sha256sum -c SHA256SUMS` checks what you downloaded.
