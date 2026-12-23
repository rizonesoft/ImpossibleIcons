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

- **Contrast.** At 16 and 24 pixels an icon has to stand out on a light and on a dark ground.
- **Edges.** Straight edges lie on whole pixels in the two small drawings.
- **One icon in three drawings.** Outline, proportions, colour and middle of the three agree.
- **No mix-ups.** Every 16 pixel drawing is compared with all others. Two that are too close are drawn again.

## What does a person decide?

A measurement cannot say whether an icon is good. Before an icon is finished, somebody looks at it at its true size with the name hidden and says what it is, whether it stands well beside its neighbours, and whether the light is right.

## Where do the ideas come from?

Everybody knows what a folder, a gear or a bin looks like, and an icon has to use that. The shapes are drawn here. Nothing is traced or copied from another set.

## How do I propose an icon?

[Open an issue](https://github.com/rizonesoft/ImpossibleIcons/issues) and say what it stands for and where you would use it. If you draw it yourself, send the three drawings: main, 24 and 16.
