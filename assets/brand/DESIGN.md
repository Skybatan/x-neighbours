# X Neighbours logo and bot icon — design record

This file tracks the logo and bot icon: the goal, the ideas we considered, the decision history, the palette, and the files. For everyday use (sizes, do and don't, how to regenerate), see [README.md](README.md).

## Goal

The picture should mean neighbourhood, belonging, and appreciation. It should not read as "AI assistant" or "robot," and it should not look like an official X product. It has to stay clear at 32 px inside a circle crop.

## Concepts considered

These were the starting ideas, written down before any drawing:

1. **Porch Light** (the recommendation). A simple house with one warm, lit window or porch light. It means "the light's on, neighbours are welcome." It ties to the name Neighbours, and it works with all four functions: the Period Report shows who came by, the Good Neighbours Newsletter is mail to the house, Neighbours Picture Day is a group photo out front, and the Community Honor Roll is a plaque on the door.
2. **Two linked houses.** Two house outlines sharing one wall or roof line. This shows community and mutual support, and it hints at the Honor Roll's "recommended by 2+ creators."
3. **Heart-shaped roof.** A house whose roof is the top of a heart. Warm and simple, but closer to a cliché.
4. **"N" doorway.** A letter N built as a house front with a door. It works as a monogram, but it is less friendly.

## Decision history — 30 November 2026 (America/Toronto)

1. **Porch Light house.** First pass: an off-white house on a night-navy background, with a glowing amber window and a small porch light by an open door. No robot, no generic smiley face.
2. **X sign and a smiling face.** The windows became the eyes, and a hanging sign by the door carried an X. That X is our own custom amber letter, not X's official logo, so the bot will not look like an official X account.
3. **Animated blink and swing.** The picture became a looping GIF: the window eyes blink, and the X sign swings gently on its hook.
4. **Eyes from amber to dark navy.** The eyes changed to `#14213D`, the same navy as the background and the door. The smile and the X sign stayed amber.
5. **360° spin, male and female faces.** The house turns a full circle like a turntable. The front (male) has dark square eyes. The back (female) has dark round eyes with lashes. Each face pauses and blinks once, and the X sign is drawn so it never appears reversed. This became the final logo and bot icon.

## Palette

| Name | Hex | Use |
|---|---|---|
| Navy | `#14213D` | Background, door, eyes |
| Off-white | `#F5F1E8` | House |
| Amber | `#FFB703` | Smile, X on the sign, accents |
| Sign brown | `#8C5A28` | Hanging sign board |

Side walls and eaves in the spin use slightly darker tints of the house colour so the turn reads in three dimensions. Do not use X's official black-and-white logo or mark.

## Files

| File | What it is |
|---|---|
| [logo.gif](logo.gif) | Animated logo and bot icon, 400×400, ~4 second loop |
| [logo-male.png](logo-male.png) | Static front (square eyes) |
| [logo-female.png](logo-female.png) | Static back (round eyes with lashes) |
| [logo-contact.png](logo-contact.png) | Contact sheet of key angles, with a circle-crop guide |
| [source/spin.py](source/spin.py) | Generator for the current logo |
| [source/anim.py](source/anim.py) | Earlier blink-and-swing generator, kept for history |

## How to regenerate

From this folder's `source/` directory:

```bash
python3 spin.py
```

The script writes `logo.gif`, `logo-male.png`, `logo-female.png`, and `logo-contact.png` into `assets/brand/`. It needs Pillow. `anim.py` is the earlier generator and is not the source of `logo.gif`.

## Changelog

### 2026-11-30

- Adopted the spinning smiling house as the logo and bot icon.
- Recorded the Porch Light starting point, the X sign and smile, the blink-and-swing GIF, the dark navy eyes, and the 360° male/female spin.
- Files live in `assets/brand/`. `source/spin.py` regenerates them.

