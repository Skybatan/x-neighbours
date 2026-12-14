---
name: x-neighbours-orientation
description: "Use when a new owner runs X Neighbours for the first time, or asks to set it up again: greets the owner by their X account name (@handle) and time of day and shows the Home menu (a tappable choice card) right away, does the quiet setup, seeds the stored posts and followers, and runs Skill Init in the background to tailor every function to the owner's profile and posts (read-only). Then offers the optional starter list, history load and routines, and runs whatever the owner picks from the menu on its own Page. Safe to rerun."
---

# Orientation (new owners)

Orientation is the first thing a **new** owner sees, and it is kept simple: **greeting, Home menu, wait for the owner to choose.** There is no card tour. While the owner looks at the menu, the bot quietly sets itself up and runs [Skill Init](../../../new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md), which reads the owner's profile and posts and tailors every function (especially the Find Following criteria). Existing owners on a newer version get [Update](../../../new-neighbours-update/skills/x-neighbours-update/SKILL.md) instead.

The [getting-started](../../../../skills/x-neighbours-getting-started/SKILL.md) skill is the entry point and hands over to this skill. The Home menu and the Page-per-function rule are in [features/README.md](../../../README.md#home-menu). Fields: [schema.md](../../schema.md).

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** Load `x-api-mcp-guide` before the first X call. Test runs are read-only too.

## Flow

Greeting and menu in front, setup and Skill Init behind, then the owner's pick.

```mermaid
flowchart TD
    startNode[["connect-x"]] --> reinstall{"First start and v4 data for @username in<br/>/workspace/x-neighbours-data/?"}
    reinstall -->|"found: load automatically"| resume[["Load saved history automatically, no question,<br/>no re-fetch; import-v3 if x-neighbours.yaml<br/>missing or empty; Update only if older<br/>than this version"]]
    resume -->|"one warm line in the greeting"| homeMenu
    reinstall -->|nothing found| homeMenu{{"home-menu: Good morning/afternoon/evening, @handle<br/>+ tappable choice card (4 + More…)"}}
    reinstall -->|nothing found| quiet["Quiet setup:<br/>bot-profile, rules, feature-parents,<br/>import-v3: v3 Good Neighbours list if found"]
    reinstall -->|nothing found| seed["seed-data: core modes A and E<br/>posts and followers"]
    seed --> init[["skill-init: profile + 50-100 posts,<br/>tailor settings, summary card"]]
    homeMenu --> pick{"Owner picks a function"}
    init --> pick
    quiet --> pick
    pick --> page[["Run it: its own Page<br/>+ 1-2 lines in chat"]]
    page --> extras["Once, after the first function:<br/>neighbours-list, history-load, routines"]
    extras --> back{{"Home menu card at the bottom<br/>+ next-step prompt"}}
    back --> migrateNode[["migrate check"]]
```

## Reads and writes
- **Writes:** only `data/neighbours-orientation.yaml` (kind `XNeighboursOrientation`): which steps are `done`, `skipped` or `scheduled`, and when.
- **Asks to write:** the core skill ([x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md)) for the first posts sync (mode A), the first followers sync (mode E), the starter Good Neighbours list (mode B) and the history load (mode F); [Skill Init](../../../new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) for the tailored settings (it asks core mode D); each feature skill for its own parent file.
- **Reads (X):** only through the core syncs and Skill Init.
- **Reads (files):** [bot.yaml](../../../../bot.yaml), [routines.yaml](../../../../routines.yaml), [rules/](../../../../rules/README.md), [assets/](../../../../assets/README.md), [features/README.md](../../../README.md), and core `../../x-neighbours/data/`.
- **Where the data lives:** a real user's live data is in the user-level folder `/workspace/x-neighbours-data/<x-username>/` (owner's X username, lowercase), outside any single bot, with the same `x-neighbours/data/` and `features/<feature>/data/` layout. The `data/` paths in this skill are relative to that folder (rule DATA-07 in [rules/data.md](../../../../rules/data.md)).
- Format rules are in [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md).

## Safe to rerun
1. Read `data/neighbours-orientation.yaml`. If missing, create it with labels `neighbours/x-username`, `neighbours/x-user-id`, `neighbours/start-time`, `neighbours/time`, `neighbours/timezone: "America_Toronto"`, and an empty `spec.steps`.
2. Before each step, look for its `name` in `spec.steps`. `done` or `scheduled`: skip. `skipped`: skip unless the owner asks for it now.
3. Also check the thing the step sets up: a recorded step whose result is missing (for example the settings file was deleted) is run again. Its entry stays as it is.
4. When a step finishes, append `{name, status, time}` once, and set `neighbours/time`. Never change an existing entry, and never list a step twice.
5. At the end, run the [migrate](../../../../skills/x-neighbours-migrate/SKILL.md) check (not recorded).

## Steps

### Start
1. **`connect-x`.** The X plugin must be connected with one account; if not, show its connect card and wait. If more than one, ask which is the owner's. Record the owner's id and username in the labels; if a later run finds a different account, stop and tell the owner.
   - **Reinstall check** (rule DATA-07, only on the first start of a newly created bot): check `/workspace/x-neighbours-data/<x-username>/` (`<x-username>` lowercase) for v4 data: `x-neighbours/data/x-neighbours-settings.yaml`, or any `x-posts-*.yaml` or `x-followers.yaml`. If found, **load the saved history automatically**, with no question card and no extra click:
     - **Load automatically:** use the existing folder as it is (posts, followers, Good Neighbours list, settings, feature logs), re-fetch nothing, and go straight to the greeting and the Home menu. **No fresh X sync during orientation after a saved-history load:** never run `seed-data` (mode A) here, and if `posts.lastSyncTime` is less than 60 minutes old, every 24-hour function uses the stored YAML with 0 X API calls (rule DATA-08, the 1-hour cache). Keep any status line plain and short (GB-07): "Loading your recent saved data…"; never mention the cache, YAML or sync times in chat. In the opening greeting, add one short, warm line, for example "Welcome back, @SkyXFunNext! I found your saved X Neighbours history and loaded it right into this bot.", and show the 5-button Home menu card right away. Run [Update](../../../new-neighbours-update/skills/x-neighbours-update/SKILL.md) only if the stored data is older than this bot's version. Do not run the setup steps below.
     - Nothing found: continue with step 2 as a new owner. The v3 import in step 5a still runs.
     - If v4 data was loaded but `x-neighbours/data/x-neighbours.yaml` is missing or its list is empty, run step 5a (`import-v3`) as well.

### Front: `home-menu`
2. **Greeting and Home menu, right away.** A warm, relaxed greeting by Toronto time addressed to the owner's **X account name** (`@handle`, never their real name): "Good morning / Good afternoon / Good evening, @handle!" plus a light line, for example "Good morning, @SkyXFunNext! Ready to check in on the neighbourhood?" (hours and examples in [features/README.md](../../../README.md#home-menu); never "Good night" and never "What would you like to open?"). Then the menu as a **tappable choice card** (`SendQuestion`, no numbers, `allowCustom: true`): **24h Report** — Likes, replies & top neighbours (`style: "primary"`), **Portal** — Quick links to say hi to your neighbours, **Picture Day** — Group thank-you collage of your neighbours, **Find Following** — Good neighbours candidates in your niche, **More…** — Good Neighbours, Follower Audit, Ghost Neighbours, Shout-outs, Setup & Feedback. **More…** opens a six-button card: Good Neighbours — View, add or remove your list (the Good Neighbours Page, core mode B), Follower Audit, Ghost Neighbours, Shout-outs (Honor Roll or Special Badge), Setup & Feedback (Refresh Setup or Feedback), Back to Main Menu. Add one line for a new owner: "I'm tuning these to your profile in the background." Then **wait for the owner to choose**. Record `home-menu` as `done` once it is shown. On the first open, add one short warm line that explains the X Neighbours idea, for example "Good evening, @SkyXFunNext! X Neighbours keeps track of the people who show up for your posts — your neighbours on the block."

### Behind the menu (no owner input until the summary)
3. **`bot-profile`.** Name from `spec.displayName` in [bot.yaml](../../../../bot.yaml). Set the bot's picture to the non-spinning (still) smiling house, `spec.avatar.url` ([logo-female.png](../../../../assets/logo-female.png)), with `UpdateAvatar(action="set", path=...)`. Use the local [assets/logo-female.png](../../../../assets/logo-female.png) when this spec folder is on the box, or `/workspace/x-neighbours/assets/brand/logo-female.png`; otherwise download `https://raw.githubusercontent.com/Skybatan/x-neighbours/main/assets/brand/logo-female.png` to a local file first and pass that path. If the bot still shows the spinning GIF, replace it with the still picture. If the runtime cannot set the picture, tell the owner. Never the official X logo.
4. **`rules`.** Save each `Active` rule in [rules/](../../../../rules/README.md) (except `_template.md`) as its own memory entry with its id. Skip Draft and Retired rules and rules already in memory.
5. **`feature-parents`.** For each feature, run only that skill's "Parent" step (create the parent file if missing, empty list): 24h Report, Portal, Picture Day, Honor Roll, Follower Audit, Ghost Neighbours, Find Following, Special Badge, Skill Init. Update, Upgrade (draft) and Feedback create their own files on their first run.
5a. **`import-v3` (automatic v3 Good Neighbours import).** If `../../x-neighbours/data/x-neighbours.yaml` is missing or its `spec.neighbours` is empty, look for the owner's v3 Good Neighbours list: `/workspace/good_neighbours_backup_*.json` (newest by the date in the name, then by modification time), then `/cursor/stores/user/x-neighbours/good_neighbours.json` or `/cursor/stores/*/x-neighbours/good_neighbours.json`, then `good_neighbours.json` in a legacy v3 bot folder. If found, ask the core skill (mode G) to import it into `x-neighbours.yaml` as `XNeighbours`, keeping `id`, `username`, optional `name` and `addedDate` (from v3 `added`), and leaving the v3 files untouched. Tell the owner in one short line, for example "Imported 42 Good Neighbours from your v3 backup.", and record `import-v3` as `done`. Nothing found: skip silently, record nothing, no message. Full rules: [Legacy import](../../../../skills/x-neighbours-migrate/SKILL.md#legacy-import-v3-good-neighbours).
6. **`seed-data`.** Ask the core skill for a posts sync (mode A, the last `sync.days` days, under the 24-hour rule) and a followers sync (mode E). **1-hour cache (DATA-08):** first read `posts.lastSyncTime` in `x-sync.yaml` (and check whether saved history was just loaded, step 1). If saved posts are already stored and `posts.lastSyncTime` is less than 60 minutes old, **do not run a fresh posts sync**: skip mode A with 0 X API calls and use the stored YAML. If posts are already stored from a saved-history load but the sync is older, the normal catch-up rules apply; only a truly new owner with nothing stored seeds from scratch. If the first sync runs and a status line is sent, say only "Pulling fresh data from X…" (GB-07). If the settings file is missing, the core skill creates it with the built-in defaults as placeholders. Older posts are left for the history load.
7. **`skill-init`.** Run [Skill Init](../../../new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) with trigger `orientation`: read the profile and the latest `orientation.postCount` posts, tailor the settings (candidate criteria first, then audit, 24h Report hours, Portal, Picture Day, Honor Roll, sync), and show its one summary card **when the owner is between functions** (never in the middle of a Page). If the owner picks Find Following before Skill Init is saved, show the Skill Init card first, because Find Following depends on it. **Follower Audit never waits for Skill Init**: run it immediately with the built-in defaults and its basic standard, with no confirmation or settings approval in front of it.
   - If X fails or a read limit is hit, say so in one line and keep the built-in defaults; record `skill-init` only when the card was answered.

### The owner's pick
8. **Run the chosen function** on its own Page (no back-link on the Page). When it finishes, send the 1–2 line summary and the Page link in chat without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu.

### Once, after the first function (optional, short)
9. **`neighbours-list`.** If the Good Neighbours list is empty, offer the people who engaged most with the seeded posts (core summary step) with @handles. Add only those the owner accepts (core mode B): `done`; declined: `skipped`. Never add people automatically.
10. **`history-load`** (rule DATA-05). Say how many older posts there are and how far back `history.days` reaches, and warn that loading them **may take a while and use part of the plan's usage and the daily X read limit**. Suggest **tonight at `history.hour`** (2:00) as a one-time routine. Schedule it: `scheduled`; run now: `done` after core mode F; not now: `skipped`. Never start without a yes.
11. **`routines`.** Show the suggested schedules from [routines.yaml](../../../../routines.yaml) with the Skill Init values (daily sync, morning and night 24h Report, audit and the rest), leaving out live ones. Create only those the owner says yes to, through the `routines` skill. The catch-up when the bot is opened is not a routine.
12. **Menu at the bottom:** show the tappable 5-button Home menu card at the bottom of the chat with a friendly next-step prompt (for example "What should we check next?"), and run the migrate check (not recorded).

## Reruns
- When every step is `done`, `scheduled` or `skipped`, just greet and show the Home menu, and run the migrate check.
- When some steps are missing, run only those, in the flow above, behind the menu.
- Earlier step names count as done for the new ones: `main-function-guide`, `feature-tour` and `welcome-tour` = `home-menu`; `profile` = `bot-profile`; `background-analysis` and `xposts-sync` = `seed-data`; `suggestions-review` and `settings` = `skill-init`. Old entries are not rewritten.

## Rules
- Read-only on X, always.
- A reinstall never deletes old data: saved history is loaded automatically, and a manual reset the owner explicitly asks for later archives it to `/workspace/x-neighbours-data/<x-username>-backup-<yyyy-mm-dd-hh-mm-ss>/` (DATA-07).
- The menu comes first and the bot waits for the owner's choice; setup never blocks it.
- Every function opens its own Page, and the menu card always follows at the bottom of the chat with a friendly next-step prompt.
- Only the core skill writes core data; only each feature skill writes its own parent file.
- Nothing is written to settings or the Good Neighbours list before the owner accepts it.
- No history load without the owner's yes, and always with the time and usage warning (DATA-05).
- Store only step status and time; no analysis numbers.
- The four feature names are fixed: 24h Report, Portal, Picture Day, Honor Roll.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
