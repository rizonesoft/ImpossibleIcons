# Why every icon is drawn three times

An icon of 16 pixels has 256 points to say what it is. A large drawing scaled down to that blurs: thin lines become grey, gaps close, and details fall between two pixels. So every icon has three drawings.

| Drawing | File | Used at |
| --- | --- | --- |
| Main | `mail.svg` | 32 pixels and larger |
| For 24 | `mail.24.svg` | 24 pixels |
| For 16 | `mail.16.svg` | 16 pixels |

## What is different in a small drawing?

- **Fewer details.** The calendar has fewer days, the page fewer lines. What stays is what tells you which icon it is.
- **Edges on the pixels.** Straight edges start and end on a whole pixel, so they are sharp.
- **Heavier lines.** A line that carries meaning is never thinner than what the eye sees at that size.

## How do they stay one icon?

A test compares the three drawings of every icon: the outline, the proportions, the mean colour and the middle have to agree. [How an icon is drawn](drawing.md) says what else is measured. A drawing that breaks one is drawn again.

## Can I see the difference?

Open any icon on [the website](https://icons.impossibleos.co/) and look at "Close up": it shows the pixels of the 16, the 24 and the 48. The slider above the icons shows the whole set at every size, each with the file made for it.
