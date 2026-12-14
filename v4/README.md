# X Neighbours (v4 design)

**Get the bot:** [X Neighbours on Grok Bot](https://x.ai/bot/4EusZ7MbVcCzNeYUmPi1p)

A draft of the next X Neighbours bot, developed and tested here before release. The released bot is v3.0 in the public repo [Skybatan/x-neighbours](https://github.com/Skybatan/x-neighbours). Nothing in this folder is in the public repo or the production bot yet. The manifest is [bot.yaml](bot.yaml).

## Overview

The bot helps an X creator keep track of the people who engage with their posts and find people worth following. One **core** keeps all the data: the owner's **posts** with who replied, quoted, liked and reposted in each post's first 24 hours, the owner's **followers and following**, the hand-picked **Good Neighbours list**, and the owner's settings. It syncs once a day, plus a catch-up when the bot is opened, and within an hour of the last sync every 24-hour function reads the stored YAML with no X call (the 1-hour cache, rule DATA-08). Reports read the stored data and never call X, so they are fast and cheap. Older history is loaded only when the owner agrees, preferably at night.

It stays **read-only on X**: it never posts, follows, likes, reposts or sends a DM, and never signs in to x.com. It drafts posts; the owner posts them. The avatar is `logo-female.png`, the non-spinning (still) smiling house from the public repo, our own drawing and never the official X logo.

## Functions

The whole UI is one **Home menu**. Every conversation starts with a warm, relaxed greeting by time of day, addressed to the owner's **X account name** (**Good morning / Good afternoon / Good evening, @handle!**, for example "Good evening, @SkyXFunNext! Winding down — want a quick peek at today's crowd?"), then the menu as a **tappable choice card** (5 buttons: 4 main functions plus More…, no numbers, and the owner can also type anything; laid out like the List mockup picked for phones in `ui-mockups/`), then the bot waits for the owner to choose. **Every function shows its content on its own Page** (clean, with no back-link), and answers in chat with one or two lines plus the Page link. Right after that, the **same tappable menu card always appears at the bottom of the chat** with a friendly next-step prompt ("What should we check next?", "Want to jump into something else?", "Anything else on the block I can help with?"), so you never have to type "home". New owners get **Orientation** (the menu at once, setup and **Skill Init** behind it); existing owners on a new version get **Update** (a quick release note, then the menu). Details and a map of how the functions relate are in [features/README.md](features/README.md).

| Home menu button | What its Page shows |
| --- | --- |
| **24h Report** — Likes, replies & top neighbours | Your posts of the last 24 hours: a totals strip and one stacked bar chart of your neighbours ranked across those posts, with each name linking to their X profile; morning and night |
| **Portal** — Quick links to say hi to your neighbours | `Display Name (@handle) ↗` links only (no profile pictures), to go and say hello: your Good Neighbours List on top, then Last 24h Neighbours at the bottom |
| **Picture Day** — Group thank-you collage of your neighbours | Your closest neighbours in the classic ring picture (dark navy, every avatar in a little house), for any period, drawn by the bundled [render_picture_day.py](features/new-neighbours-picture-day/scripts/render_picture_day.py); one tap adds everyone pictured to your Good Neighbours List |
| **Honor Roll** — Public shout-out for your top neighbours *(under More…)* | A public thank-you to your best neighbours, with a draft post |
| Ghost Neighbours — Accounts you follow who don't follow back *(under More…)* | The latest 10 accounts you follow who don't follow back, newest follow first, each with a short context line (follower counts, a big-account or follow-churn hint, bio). Read-only: you unfollow on X, and the next run shows the next latest 10 |
| Follower Audit — Followers worth following back as neighbours *(under More…)* | The next 10 followers you don't follow back that you haven't reviewed yet: Follow back or Skip, with a short reason |
| Find Following — Good neighbours candidates in your niche | 10 new active accounts in your niche at a time |
| Special Badge — Custom award image for one neighbour *(under More…)* | One badge picture for a neighbour, from your history together, in the "My Special X Neighbour" card style drawn by the bundled [render_special_badge.py](features/new-neighbours-special-badge/scripts/render_special_badge.py) |
| Good Neighbours — View, add or remove your list *(under More…)* | Your Good Neighbours List on a view-only Page (`Display Name (@handle)` links, newest first). Add or remove by typing `add @handle` or `remove @handle` in chat (local list only, no X recommendation calls). Picture Day can also add everyone in its collage with **Add all to Good Neighbours** |

Buttons on the main card: 24h Report (primary), Portal, Picture Day, Find Following and **More…** — Good Neighbours, Follower Audit, Ghost Neighbours, Shout-outs, Setup & Feedback — which opens **Good Neighbours** (view, add or remove your list), Follower Audit, **Ghost Neighbours** (who you follow that doesn't follow back), **Shout-outs** (Honor Roll or Special Badge), **Setup & Feedback** (Refresh Setup or Feedback) and Back to Main Menu. The four names in bold are fixed. **Skill Init** reads your profile and 50 to 100 posts when you start (and when you tap Refresh Setup or say "refresh my setup") and tailors every function, especially the candidate criteria. **Upgrade** (draft) is the technical migration behind Update.

## Folder map

| Path | What it is |
| --- | --- |
| [bot.yaml](bot.yaml) | Bot manifest: functions, skills, connectors, hard rules |
| [rules/](rules/README.md) | Always-on rules, one file per area (including [Grok Bot best practices](rules/best-practices.md)) |
| [routines.yaml](routines.yaml) | Suggested schedules (none are live) |
| [schema.md](schema.md) | Fields of `bot.yaml` and `routines.yaml` |
| [CHANGELOG.md](CHANGELOG.md) | Changes to this bot only |
| [skills/](skills/) | Bot-level skills: [getting-started](skills/x-neighbours-getting-started/SKILL.md) (entry point) and [migrate](skills/x-neighbours-migrate/SKILL.md) |
| [x-neighbours/](x-neighbours/) | **Core**: [schema.md](x-neighbours/schema.md), [core skill](x-neighbours/skills/x-neighbours-core/SKILL.md), [data flow](x-neighbours/workflow/data-flow.md), and `data/` (`XPosts`, `XFollowers`, `XSync`, `XNeighbours`, `XNeighboursSettings`) |
| [features/](features/README.md) | One folder per function, the Home menu and the Page-per-function rule |
| [features/new-neighbours-orientation/](features/new-neighbours-orientation/) | Orientation (new owners) |
| [features/new-neighbours-skill-init/](features/new-neighbours-skill-init/) | Skill Init (tailors the functions to the owner) |
| [features/new-neighbours-update/](features/new-neighbours-update/) | Update (existing owners) |
| [features/new-neighbours-audit/](features/new-neighbours-audit/) | Follower Audit |
| [features/new-neighbours-ghost/](features/new-neighbours-ghost/) | Ghost Neighbours |
| [features/new-neighbours-candidate/](features/new-neighbours-candidate/) | Find Following |
| [features/new-neighbours-honor-roll/](features/new-neighbours-honor-roll/) | Honor Roll |
| [features/new-neighbours-portal/](features/new-neighbours-portal/) | Portal |
| [features/new-neighbours-period-report/](features/new-neighbours-period-report/) | 24h Report |
| [features/new-neighbours-picture-day/](features/new-neighbours-picture-day/) | Picture Day |
| [features/new-neighbours-special-badge/](features/new-neighbours-special-badge/) | Special Badge |
| [features/new-neighbours-upgrade/](features/new-neighbours-upgrade/) | Upgrade (draft) |
| [features/new-neighbours-feedback/](features/new-neighbours-feedback/) | Feedback (under More…): drafts a GitHub issue after the owner's yes |
| [tests/](tests/) | [validate.py](tests/validate.py), its [README](tests/README.md), and the bad-sample fixtures |
| [assets/](assets/README.md) | Pictures: the still bot picture `logo-female.png` and why it replaces the spinning GIF |
| `ui-mockups/` | Home menu (tile vs list) and Page mockups; the List layout was picked |

Every function folder has `skills/` (one skill, with a Mermaid flow), `data/` (samples of that function's logs) and `schema.md`. Candidate also has `test-data/` and its own [data-flow](features/new-neighbours-candidate/workflow/data-flow.md).

The data in `data/` here is **sample data** with made-up neighbours. At run time a real user's live data lives in a user-level folder outside any single bot, `/workspace/x-neighbours-data/<x-username>/` (the owner's lowercased X username), with the same `x-neighbours/data/` and `features/<feature>/data/` layout underneath, never in this repo. So deleting and recreating the bot keeps the history: on first start a new bot that finds existing data for that `@username` loads the saved history automatically, says so in one short line, and opens straight into the 5-button Home menu. Only if the owner later explicitly asks to start fresh or reset, the old folder is archived to `/workspace/x-neighbours-data/<x-username>-backup-<yyyy-mm-dd-hh-mm-ss>/` and Orientation runs from scratch. See rule DATA-07 in [rules/data.md](rules/data.md).

## How the pieces fit

Only the core skill calls X for the owner's posts and followers and writes core data; reports read it; each function writes only its own folder.

```mermaid
flowchart LR
    xApi([X API, read-only]) --> coreSkill[[x-neighbours-core]]
    coreSkill --> coreData[(x-neighbours/data:<br/>posts, followers, list, settings)]
    coreData --> reports[24h Report, Portal,<br/>Picture Day, Honor Roll]
    coreData --> people[Audit, Candidates,<br/>Special Badge]
    xApi -.->|profiles and posts of others| people
    reports --> logs[(Each function's data/<br/>request logs)]
    people --> logs
    startSkill[[getting-started]] --> orientSkill[[Orientation or Update]]
    orientSkill --> coreSkill
    orientSkill --> initSkill[[Skill Init]]
    initSkill --> coreSkill
    startSkill --> home{{Home menu: greeting + list}}
    home --> reports
    home --> people
    reports --> pages[One Page per function]
    people --> pages
```

Detailed flows (first run, daily sync, history load, reports) are in [x-neighbours/workflow/data-flow.md](x-neighbours/workflow/data-flow.md). Format rules for every YAML file are in [yaml-resource-storage](skills/yaml-resource-storage/SKILL.md). All data uses `apiVersion: neighbours.sky/v1`.

## Routines

Suggested only, in [routines.yaml](routines.yaml): the daily sync (posts and followers, 6:00), a one-time night history load (2:00, only after the owner agrees), the morning (8:00) and night (21:00) 24h Report, a weekly Audit, a monthly Picture Day and Honor Roll, and the Monday update check. Orientation and Update offer them; a live routine is created only when the owner says yes.

## Skills

| Skill | Purpose |
| --- | --- |
| [x-neighbours-getting-started](skills/x-neighbours-getting-started/SKILL.md) | Entry point: new owners to Orientation, existing owners to Update; greeting and Home menu at every start |
| [x-neighbours-orientation](features/new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md) | New owners: greeting and Home menu at once, quiet setup, Skill Init, history load offer, routines |
| [x-neighbours-skill-init](features/new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) | Skill Init: tailor every function to the owner's profile and posts, especially candidate criteria |
| [x-neighbours-update](features/new-neighbours-update/skills/x-neighbours-update/SKILL.md) | Existing owners: quick release note, new settings, Skill Init offer, Home menu |
| [x-neighbours-migrate](skills/x-neighbours-migrate/SKILL.md) | Check and migrate data versions |
| [x-neighbours-core](x-neighbours/skills/x-neighbours-core/SKILL.md) | Only writer of core data: posts sync, followers sync, history load, Good Neighbours list, settings, summary step |
| [x-neighbours-audit](features/new-neighbours-audit/skills/x-neighbours-audit/SKILL.md) | Follower Audit |
| [x-neighbours-ghost](features/new-neighbours-ghost/skills/x-neighbours-ghost/SKILL.md) | Ghost Neighbours: the latest 10 accounts the owner follows who don't follow back (read-only) |
| [x-keyword-neighbour-finder](features/new-neighbours-candidate/skills/x-keyword-neighbour-finder/SKILL.md) | Find Following (10 at a time) |
| [x-neighbours-honor-roll](features/new-neighbours-honor-roll/skills/x-neighbours-honor-roll/SKILL.md) | Honor Roll |
| [x-neighbours-portal](features/new-neighbours-portal/skills/x-neighbours-portal/SKILL.md) | Portal |
| [x-neighbours-period-report](features/new-neighbours-period-report/skills/x-neighbours-period-report/SKILL.md) | 24h Report |
| [x-neighbours-picture-day](features/new-neighbours-picture-day/skills/x-neighbours-picture-day/SKILL.md) | Picture Day |
| [x-neighbours-special-badge](features/new-neighbours-special-badge/skills/x-neighbours-special-badge/SKILL.md) | Special Badge |
| [x-neighbours-upgrade](features/new-neighbours-upgrade/skills/x-neighbours-upgrade/SKILL.md) | Upgrade (draft): migration plan and upgrade log |
| [x-neighbours-feedback](features/new-neighbours-feedback/skills/x-neighbours-feedback/SKILL.md) | Feedback: idea or bug report, drafted as a GitHub issue and sent only after the owner's yes |

## Install

Not released, so there is no bot link yet (`TODO`). To try it in a test bot:

1. Clone this repo where the bot can read it, keeping the folder layout: the skills link to each other and to `skills/yaml-resource-storage` at the repo root with relative paths.
2. Connect the X plugin with one account. Nothing else is needed, and no key or password is ever asked for.
3. Give the bot the sixteen skills in the table (`TODO`: how skills are published for a released bot is not decided).
4. Ask the bot to run `x-neighbours-getting-started`.

A test bot stays read-only on X and makes no pull requests unless the owner asks.

## Check the folder

```bash
python3 tests/validate.py --strict
```

It checks every YAML file, the manifest, the routines, and every relative link. See [tests/README.md](tests/README.md).

## Links

- Released bot source: [Skybatan/x-neighbours](https://github.com/Skybatan/x-neighbours) (public)
- Repo conventions: [yaml-resources](https://github.com/Skybatan/bot-dev-docs/blob/main/conventions/yaml-resources.md), [bot-structure](https://github.com/Skybatan/bot-dev-docs/blob/main/conventions/bot-structure.md), [mermaid](https://github.com/Skybatan/bot-dev-docs/blob/main/conventions/mermaid.md), [releases](https://github.com/Skybatan/bot-dev-docs/blob/main/conventions/releases.md)
- Design issue for v3.0.1: [issue #61](https://github.com/Skybatan/x-neighbours/issues/61)
