# The book: eight pictures to make

`trailer/index.html` is the story before the game, as a book whose pages turn. It works now with no pictures: each page says what its picture will be. This brief is for making the eight pictures on the local graphics card (NVIDIA 3070, 8 GB) with whatever image generator is already installed there.

## Before making anything
1. Say which generator and which model are installed. The settings below assume an SDXL-type model; if something else is installed, keep the size and the wording and use that model's usual settings.
2. Make pages 1, 4 and 7 only, and stop. The look has to be approved on those three before the other five are made.

## The look
The feeling of *This War of Mine*: a very poor house, cold, quiet, people as dark shapes. Only the feeling: do not copy that game's characters, rooms or drawings.

- Charcoal and black ink on aged paper, rough hatching, deep shadow.
- One colour only: amber, and only where there is light (a candle, a lamp, the hatch, the ore).
- No faces. People are seen from behind or as dark shapes.
- No writing of any kind in the picture. The text under each picture is set by the page, not drawn.
- Never gory. Nobody is shown hurt or dead.

**Size:** 896 × 1152 (upright, 7 by 9). **Files:** `trailer/pages/01.png` to `08.png` (`.webp` or `.jpg` also work).

**Put at the start of every prompt:**
> charcoal and black ink wash illustration on aged paper, rough pencil hatching, deep shadows, high contrast, monochrome, the only colour is a warm amber glow from the light source, bleak and quiet, people as dark silhouettes seen from behind, no faces visible

**Negative prompt (every page):**
> text, letters, writing, caption, speech bubble, watermark, signature, frame, border, colourful, blue, green, red, photograph, 3d render, glossy, face close-up, detailed face, extra limbs, blood, corpse

Use one seed for all eight if the generator allows it, and change only the scene part.

## The eight pages

The pictures are made (`pages/01.png` to `08.png`). After that the words were rewritten as a longer story, told by the miner's child, and fitted to the pictures as they came out. The words now live in `index.html`; the short lines in the last column below are the first versions, kept only to show what each picture was made for.

| Page | Scene to add to the prompt | Text under it (already in the page) |
|---|---|---|
| 1 | interior of a one-room wooden hut at night, bare table with empty bowls, a mother and two children as dark shapes sitting around a single candle, the candle flame is the only amber | The third winter of the Long Hunger. |
| 2 | a father standing at the open door of the hut seen from behind, holding a small oil lamp with an amber flame, a child's small hand gripping the edge of his coat, dark snow outside | So father went to the hill. |
| 3 | a bare hill at night, a tall timber mine headframe with a bell hanging at the top, a line of men waiting below it seen from far away, each carrying a tiny amber lamp | Under the hill, something hums. |
| 4 | close view of a heavy iron hatch set in frozen ground, open, a thin line of amber light rising from inside, a pair of worn boots standing at its edge | The hatch opens when it wants. Nobody knows for how long. |
| 5 | deep underground mine tunnel, one man alone seen from behind holding a lamp, a small circle of lamp light, veins of glowing amber in the rock wall in front of him, everything else black | What glows down there buys one more day. |
| 6 | a rough rock wall covered in scratched marks and tally lines like carved names, one small lit lamp left on the ground beneath it, nobody there | More go down than come up. |
| 7 | looking up at an iron bell on a timber frame against a night sky, its rope hanging perfectly still, far below and small a hut with one amber window and dark shapes of a family standing at it | When the bell rings, whoever is below stays below. |
| 8 | interior of the poor hut at dawn, the door opening, a man standing in the doorway as a dark shape against pale light, a small amber glow in his closed hand, the family as dark shapes turning toward him | That day, they ate. Tomorrow he goes down again. |

Page 6: the marks must not form readable words. If the model writes letters, ask for "tally marks and scratches" only.

## Checking each picture
- Is amber the only colour, and only where there is light?
- Is any face clearly visible? If yes, make it again.
- Is there any writing, signature or frame? If yes, make it again.
- Does the father look like the same man (same coat, same lamp) on pages 2, 5 and 8?

## Seeing it
Open `trailer/index.html` through a local web server (for example `python -m http.server` in the repository folder, then `http://localhost:8000/trailer/`).
- A page stays as long as its words take to read (about 20 seconds). `?secs=8` gives every page the same time. `?auto=0` stops the pages turning by themselves.
- `?clean=1` hides the hint line, for recording the screen as a video.
- The bell rings once on page 7. **M** silences it.
