# Assets

Pictures for the v4 bot.

| File | What it is |
| --- | --- |
| [logo-female.png](logo-female.png) | The bot picture: the still back of the smiling house, round eyes with lashes, amber X on its sign (400×400). Our own drawing, never the official X logo. |

## Why a still picture

The released bot uses the animated `logo.gif` from the public [x-neighbours](https://github.com/Skybatan/x-neighbours) repo as its picture. The Grok Bot app plays an uploaded GIF all the time, so the house kept spinning and the bot looked busy, as if it were using tokens nonstop. Built-in avatars only move while the bot works. A still picture fixes that.

## To do when v4 is released

In the public x-neighbours repo:

- `skills/x-neighbours/FIRST_RUN.md` step 2: set the bot picture to `assets/brand/logo-female.png` instead of `logo.gif`.
- `assets/brand/README.md` and `DESIGN.md`: call `logo-female.png` the bot picture, and keep `logo.gif` as the logo at the top of the main README.
- `CHANGELOG.md`: add a line saying the bot picture is now the still.

Bots that already use the GIF keep it until their owner uploads `logo-female.png` in the app.
