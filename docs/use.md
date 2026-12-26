# Use the icons

Download one icon or all of them on [the website](https://icons.impossibleos.co/), or take the PNG files from [`icons/color/`](../icons/color/). The SVG files in this repository name their colours from the palette, which no browser knows: the ones of the website have them filled in. They are free to use in anything, also in a product you sell: the [MIT licence](../LICENSE) asks only that its notice stays with the files.

## Which file do I need?

| You make | Take |
| --- | --- |
| A Windows program or shortcut | The ICO. It holds 16, 20, 24, 32, 40, 48, 64, 128 and 256 pixels, so that it is sharp at 125 and 250 percent too |
| A website | The SVG, or a PNG at the size you show and one at twice that size |
| A phone or Mac app, a document or a slide | The PNG of 256 pixels |
| A toolbar or a list with small icons | The PNG of 16, 20, 24 or 32 pixels. The first three are [drawings of their own](sizes.md) |

## How do I put one in a web page?

```html
<img src="mail.svg" width="48" height="48" alt="Mail">
```

At 16, 20 and 24 pixels use the small drawings, `mail.16.svg`, `mail.20.svg` and `mail.24.svg`. The large one scaled down is never as clear. Leave `alt` empty when the name stands beside the icon, so that a screen reader does not say it twice.

On a sharp screen a PNG needs more pixels than it is wide. Name the files, and the browser takes the one that fits:

```html
<img src="16/mail.png" srcset="16/mail.png 1x, 20/mail.png 1.25x, 24/mail.png 1.5x, 32/mail.png 2x, 40/mail.png 2.5x" width="16" height="16" alt="Mail">
```

## How do I give a Windows folder or shortcut an icon?

1. Download the ICO and keep it in a folder that stays where it is.
2. Right-click the shortcut or folder and choose "Properties".
3. For a shortcut choose "Change Icon" on the tab "Shortcut". For a folder choose it on the tab "Customize".
4. Press "Browse" and choose the file.

## How do I put one in a program?

In a resource script the lowest number is the icon that Windows shows for the program:

```rc
1 ICON "calculator.ico"
```

[Impossible SDK](https://sdk.impossibleos.co/) sets it in the project file, and its tools check that all sizes are inside.

## Is what I downloaded whole?

Each [release](https://github.com/rizonesoft/ImpossibleIcons/releases) has a file `SHA256SUMS` with the checksum of every archive. Save it beside the archives you took, one or all of them, and run this in that folder. Each archive answers `OK`, or `FAILED` when it is damaged or not ours. An archive that your browser renamed, such as `impossible-icons-1.0.0 (1).zip`, is not checked: give it its name back first.

On Windows, in PowerShell:

```powershell
Get-ChildItem *.zip | ForEach-Object { "$($_.Name): $(if (Select-String -Quiet -SimpleMatch "$((Get-FileHash $_.FullName).Hash)  $($_.Name)" SHA256SUMS) { 'OK' } else { 'FAILED' })" }
```

On a Mac, in the Terminal:

```zsh
shasum --algorithm 256 --check --ignore-missing SHA256SUMS
```

On Linux:

```bash
sha256sum --check --ignore-missing SHA256SUMS
```

The notes of version 1.0.0 name a shorter command, `sha256sum -c SHA256SUMS`. It asks for all three archives and calls each one you did not take `FAILED open or read`: use the commands here.

## Which file do I take for high contrast?

Windows and other systems have themes with a black or a white ground and few colours. For those, 127 icons have a version of their own, for system, tools, settings, access, files, folders and devices. A program keeps the icon people know it by.

| On the screen | Take |
| --- | --- |
| 16, 24, 32 or 48 pixels | `contrast/black/16/settings.png`, or the folder of that size |
| 20 pixels and less | `contrast/black/svg/settings.16.svg` |
| any other size | `contrast/black/svg/settings.svg` |

`black` is for a black ground and `white` for a white one. Take them all as [one archive](https://icons.impossibleos.co/download/impossible-icons-contrast.zip), or find the files of an icon by its key in `https://icons.impossibleos.co/contrast/index.json`: each has its path beside the index, its size and its SHA-256.

A web page changes with the theme of the visitor:

```html
<picture>
  <source media="(forced-colors: active) and (prefers-color-scheme: dark)" srcset="settings-black.svg">
  <source media="(forced-colors: active)" srcset="settings-white.svg">
  <img src="settings.svg" width="48" height="48" alt="Settings">
</picture>
```

## How does a script find an icon?

[`catalogue.json`](../catalogue.json) holds every icon with its title, its category and the words people search for. The website serves it at `https://icons.impossibleos.co/catalogue.json`. Every file has a fixed address:

| File | Address |
| --- | --- |
| PNG | `https://icons.impossibleos.co/png/48/mail.png`, in 16, 20, 24, 32, 40, 48, 60, 64, 72, 80, 96, 128 and 256 |
| SVG | `https://icons.impossibleos.co/svg/mail.svg`, `mail.24.svg`, `mail.20.svg` and `mail.16.svg` |
| ICO | `https://icons.impossibleos.co/ico/mail.ico` |
| High contrast | `https://icons.impossibleos.co/contrast/white/svg/settings.svg`, and as in the table above |

Copy the files into your project and do not load them from there: then your program works without this website, and an icon changes only when you say so.
