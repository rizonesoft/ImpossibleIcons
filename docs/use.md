# Use the icons

Download one icon or all of them on [the website](https://icons.impossibleos.co/), or take the PNG files from [`icons/color/`](../icons/color/). The SVG files in this repository name their colours from the palette, which no browser knows: the ones of the website have them filled in. They are free to use in anything, also in a product you sell: the [MIT licence](../LICENSE) asks only that its notice stays with the files.

## Which file do I need?

| You make | Take |
| --- | --- |
| A Windows program or shortcut | The ICO. It holds 16, 20, 24, 32, 40, 48, 64, 128 and 256 pixels, so that it is sharp at 125 and 250 percent too |
| A website | The SVG, or a PNG at the size you show and one at twice that size |
| A phone or Mac app, a document or a slide | The PNG of 256 pixels |
| A toolbar or a list with small icons | The PNG of 16, 20, 24 or 32 pixels. The first three are [drawings of their own](sizes.md) |
| Your whole computer | [The pack for Windows, a Mac or Linux](#how-do-i-use-the-icons-on-my-whole-computer) |

## How do I put one in a web page?

```html
<img src="mail.svg" width="48" height="48" alt="Mail">
```

In React or Vue, press `Copy for React` or `Copy for Vue` on the page of an icon and save it as a component. It takes a width, a class and a label as any element does: `<Mail width="24" aria-label="Mail" />`.

At 16, 20 and 24 pixels use the small drawings, `mail.16.svg`, `mail.20.svg` and `mail.24.svg`. The large one scaled down is never as clear. Leave `alt` empty when the name stands beside the icon, so that a screen reader does not say it twice.

On a sharp screen a PNG needs more pixels than it is wide. Name the files, and the browser takes the one that fits:

```html
<img src="16/mail.png" srcset="16/mail.png 1x, 20/mail.png 1.25x, 24/mail.png 1.5x, 32/mail.png 2x, 40/mail.png 2.5x" width="16" height="16" alt="Mail">
```

## How do I make a folder in my own colour?

[Make a folder](https://icons.impossibleos.co/make/) puts a sign on a folder in one of twelve colours: a sign of the ready-made folders, one of 3,960 symbols, one or two letters, or a picture of your own. Take the ICO for Windows, the PNG of 512 pixels for a Mac, or the SVG. All of it happens in your browser, and your picture is sent nowhere.

The address holds the folder, so you can keep it or share it: [`/make/?colour=violet&sign=heart`](https://icons.impossibleos.co/make/?colour=violet&sign=heart). A picture of your own is not in the address.

## How do I give a Windows folder or shortcut an icon?

1. Download the ICO and keep it in a folder that stays where it is.
2. Right-click the shortcut or folder and choose "Properties".
3. For a shortcut choose "Change Icon" on the tab "Shortcut". For a folder choose it on the tab "Customize".
4. Press "Browse" and choose the file.

## How do I use the icons on my whole computer?

Take the pack for your system and extract the whole archive first. None of them needs an administrator, and only your own account changes.

### Windows 11

1. Take [the pack for Windows](https://icons.impossibleos.co/download/impossible-icons-windows.zip) and extract it.
2. Start `Install.cmd` in the folder. This PC, the Recycle Bin, Network, Control Panel, your drives and your own folders (Desktop, Documents, Downloads, Music, Pictures and Videos) get the icons.
3. To go back, start `Remove.cmd`. It brings back exactly the icons that you had before. An icon that you chose yourself in the meantime stays.

To see first what would change, run this in the folder: `powershell -ExecutionPolicy Bypass -File windows.ps1 -List`. The icons are copied to your account, so you can delete the download; to go back later, take it again and start `Remove.cmd`. To give any other folder or a shortcut an icon, follow [these steps](#how-do-i-give-a-windows-folder-or-shortcut-an-icon) with a file from the folder `ico`. Windows keeps the icons of files and of its own programs.

### Linux, in GNOME or KDE Plasma

Take [the pack for Linux](https://icons.impossibleos.co/download/impossible-icons-linux.zip) and extract it. In that folder run:

```sh
sh install.sh
```

The light theme is chosen on a light desktop and the dark one on a dark desktop; both are in the settings of your desktop afterwards. The drawings are the same in both, because each is made for a light and a dark ground; the two differ in where your desktop takes all other icons from. To go back to the icons that you had:

```sh
sh install.sh --remove
```

The themes cover folders, drives, devices, kinds of files and common programs, 325 names in all. For anything else your desktop shows its own icon. Programs from Flatpak or Snap bring their own icons and may not see these.

### Mac

1. Take [the pack for a Mac](https://icons.impossibleos.co/download/impossible-icons-mac.zip) and open it.
2. Open the Terminal, type `cd ` with a space after it, drag the folder with the icons into the window and press Return.
3. Run `sh install.sh`. Desktop, Documents, Downloads, Movies, Music, Pictures and Public get their icons. A folder that already has an icon of its own keeps it.

macOS may ask whether the Terminal may use these folders. To have them back as they were, run `sh install.sh --remove` in the same folder.

Any other folder, a drive or a program gets its icon by hand:

1. Open an `.icns` file in Preview, select all of it with Command-A and copy it with Command-C.
2. Select the folder in Finder and press Command-I.
3. Click the small icon at the top left of that window and paste with Command-V. To go back, click it again and press Delete.

macOS has no setting for the icons of all folders, and it lets nobody change its own programs and folders, so those keep theirs.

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

Windows and other systems have themes with a black or a white ground and few colours. For those, 128 icons have a version of their own, for system, tools, settings, access, files, folders and devices. A program keeps the icon people know it by.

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
