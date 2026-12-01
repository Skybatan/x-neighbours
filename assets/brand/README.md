# X Neighbours brand

This folder holds the project logo and bot icon: a spinning smiling house. The design history is in [DESIGN.md](DESIGN.md).

## Files

- **[logo.gif](logo.gif)** — the logo and bot icon (400×400, looping GIF). Set the bot's picture to this file.
- **[logo-male.png](logo-male.png)** — static front, square eyes.
- **[logo-female.png](logo-female.png)** — static back, round eyes with lashes.
- **[logo-contact.png](logo-contact.png)** — key angles with a circle-crop guide.
- **[source/spin.py](source/spin.py)** — regenerates the files above.
- **[source/anim.py](source/anim.py)** — earlier blink-and-swing generator, kept for history.

## Colours

- Navy `#14213D` — background, door, eyes
- Off-white `#F5F1E8` — house
- Amber `#FFB703` — smile, X on the sign
- Sign brown `#8C5A28` — sign board

## Sizes

The master is 400×400. It has to stay readable at 32 px and 48 px, and it has to survive X's circle crop. Keep about 15% padding around the house. Test a new version against the circle guide on `logo-contact.png`.

## Do

- Use `logo.gif` as the bot picture and as the logo in the README.
- Use the stills when a GIF cannot play (for example a static preview or print).
- Keep the amber X as our own custom letter.

## Don't

- Don't use a default bot face, a generic smiley, a robot head, or other AI symbols.
- Don't use X's official logo or anything that looks like X's own branding. The amber X on the hanging sign is a custom letter, not that logo.
- Don't add fine detail or small text. It will vanish at 32 px.
- Don't recolour the mark into X's black and white.

## How to regenerate

```bash
cd assets/brand/source
python3 spin.py
```

Pillow is required (`python3 -m pip install -r requirements.txt` from the repo root). The script writes `logo.gif`, `logo-male.png`, `logo-female.png`, and `logo-contact.png` into `assets/brand/`.
