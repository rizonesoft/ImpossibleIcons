# How an icon is drawn

These rules make any two icons look like one set. The exact limits, the tools and the record of every icon stand in [the working file for people who draw](icons.md).

## What are the rules?

| Rule | Value |
| --- | --- |
| Grid | 48 by 48, with 2 left empty on every side |
| View | From the front, with gentle depth. Registry Editor and Installer are seen from a corner, on purpose |
| Light | One light from straight above: lighter at the top, a thin bright edge along the top |
| Outline | No black outline. A faint edge only where the shape would vanish on a light or a dark ground |
| Corners | 2 on containers, 3 on devices and windows, 1 to 1.5 on small signs |
| Colours | The named colours of [`palette.json`](../palette.json), which Impossible Brand owns |

## Why do all folders look alike?

They are built from the same parts. The folder, the page, the monitor and the drive stand once in [`parts/`](../parts/); an icon puts its sign on one. When the folder gets better, all folders do.

## What does a test measure?

- **Contrast.** At 16, 20 and 24 pixels an icon has to stand out on a light and on a dark ground.
- **Edges.** Straight edges lie on whole pixels in the three small drawings.
- **One icon in four drawings.** Outline, proportions, colour and middle of the four agree.
- **No mix-ups.** Every 16 pixel drawing is compared with all others. Two that are too close are drawn again.

## How is the drawing for 20 made?

`tools/snap.py` makes it from the drawing for 24. Every straight edge, up and down or from side to side, moves to a whole pixel of the 20 grid, and curves and slopes move along with the edges around them. These rules decide where an edge goes:

- **Nothing is lost.** Each part, each gap and each margin that was there keeps at least one pixel.
- **What was equal stays equal.** Parts of one width keep one width, equal gaps stay equal, and parts with one middle keep it.
- **A line keeps its ends.** A line that ends flat starts and stops on a whole pixel too.
- **As near as it can be.** Of all places that keep these rules the nearest wins. No edge moves more than 1.6 pixels, and a small part rather grows than shrinks.

Every drawing is read back by the checks before one file is written. Some icons do not fit in so few pixels with all of that kept, or lose what tells you which icon they are. Then the 20 is made from the drawing for 16 instead, or a person draws it. [`design/twenty.json`](../design/twenty.json) says for each icon where its 20 comes from, and why when it is not the 24. When its source changes, `python3 tools/check.py` asks for a new 20:

```bash
python3 tools/snap.py --write mail
python3 tools/snap.py --sheet sheet.png mail
```

The first makes it. The second puts the 24, both ways to a 20 and the stored one side by side, on light and on dark: look at it before you commit. With `--from 16 --why "..."` or `--hand --why "..."` you choose another way. A drawing that a person made is never written over.

## What does a person decide?

A measurement cannot say whether an icon is good. Before an icon is finished, somebody looks at it at its true size with the name hidden and says what it is, whether it stands well beside its neighbours, and whether the light is right.

## Where do the ideas come from?

Everybody knows what a folder, a gear or a bin looks like, and an icon has to use that. The shapes are drawn here. Nothing is traced or copied from another set.

## How do I propose an icon?

[Open an issue](https://github.com/rizonesoft/ImpossibleIcons/issues) and say what it stands for and where you would use it. If you draw it yourself, send three drawings: main, 24 and 16. The 20 is made from them.
