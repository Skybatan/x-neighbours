---
name: x-neighbours-update
description: "Use when an existing X Neighbours owner opens the bot on a newer version than the last release note they saw, right after an Upgrade, or when the owner asks what is new: shows a quick release note, adds any new settings with the owner's OK, offers Skill Init and the history load when they never ran, then greets the owner by their X account name (@handle) and shows the Home menu (a tappable choice card) like every other start. Writes only the XNeighboursUpdate file."
---

# Update (existing owners)

Update is Orientation's counterpart for **existing owners**. When the bot is on a newer version than the last release note the owner saw, it gives a **quick release note**, offers anything new that needs the owner's yes, and then shows the same **Home menu** as every start (warm greeting by time of day addressed to the owner's X account name, the tappable choice card, wait for the owner to choose). New owners get [Orientation](../../../new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md) instead. Fields: [schema.md](../../schema.md).

**Update and Upgrade.** [Upgrade](../../../new-neighbours-upgrade/skills/x-neighbours-upgrade/SKILL.md) (draft) is the technical process: migration plan, backup, migrate, checks, rollback, upgrade log. Update is the owner-facing part that follows it: what is new, then the Home menu. Upgrade hands over to Update when it finishes; Update also runs on its own when the files were updated outside Upgrade.

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.**

## Flow

When Update runs and what it shows.

```mermaid
flowchart TD
    open([Existing owner opens the bot,<br/>or Upgrade finished]) --> seen{Release note for this<br/>version already shown?}
    seen -->|yes| home
    seen -->|no| note[Quick release note card:<br/>3 to 6 lines]
    note --> record[(Record the version<br/>in neighbours-update.yaml)]
    note --> newSettings{New settings fields<br/>missing?}
    newSettings -->|yes| addFields[[Core mode D: add with<br/>the owner's OK]]
    newSettings -->|no| init
    addFields --> init{Skill Init<br/>never ran?}
    init -->|yes| offerInit[[Offer Skill Init:<br/>tune to your profile]]
    init -->|no| hist
    offerInit --> hist{History load<br/>never asked?}
    hist -->|yes| offer[Offer it: warn, suggest tonight]
    hist -->|no| home
    offer --> home{{Home menu: greeting + choice card,<br/>wait for a choice}}
    home --> run[[Run the pick on its own Page]]
```

## Reads and writes
- **Reads:** the installed version (`spec.version` in [bot.yaml](../../../../bot.yaml), or the newest `upgraded` Upgrade log), [CHANGELOG.md](../../../../CHANGELOG.md), the settings and `x-sync.yaml` in core, the Skill Init parent, [features/README.md](../../../README.md#home-menu).
- **Writes:** only `data/neighbours-update.yaml` (kind `XNeighboursUpdate`): which release notes were shown, and when.
- **Asks to write:** the core skill ([x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md)) to add new settings fields (mode D), for the first followers sync (mode E) and a history load (mode F); [Skill Init](../../../new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) for tailored settings.
- Format rules are in [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md).

## Steps
1. **Existing owner?** An owner is existing when the core settings file or the Orientation setup file exists (or v3 data was migrated by Upgrade). If not, hand over to Orientation and stop.
2. **File.** Read `data/neighbours-update.yaml`; create it if missing with labels `neighbours/x-username`, `neighbours/x-user-id`, `neighbours/start-time`, `neighbours/time`, `neighbours/timezone: "America_Toronto"` and an empty `spec.releaseNotes`.
3. **Version check.** If the installed version is already in `spec.releaseNotes`, say nothing new: greet and show the Home menu.
4. **Quick release note.** One card, 3 to 6 short lines, from the CHANGELOG entry of this version. For 4.0:
   - **A simpler home:** a friendly greeting and one tappable menu with short names; every function opens its own Page.
   - **24h Report** is 24 hours only, on a Page with charts: a totals strip and the neighbours stacked bar chart, whose name labels link to each neighbour's X profile.
   - New: **Portal**, `Display Name (@handle) ↗` links (no profile pictures) to say hello to your last-24h neighbours and your Good Neighbours list (it replaces the newsletter).
   - New: **Follower Audit**, **Ghost Neighbours** (the latest 10 accounts you follow who don't follow back, so you can unfollow the sneaky ones on X), **Find Following** (good neighbours candidates in your niche, 10 at a time), **Honor Roll** and **Special Badge**, all under the five-button menu (all but Find Following live under **More…**).
   - **More…** also holds **Good Neighbours** (view, add or remove your list; `add @handle` or `remove @handle` works anywhere), **Shout-outs** (Honor Roll or Special Badge) and **Setup & Feedback** (Refresh Setup or Feedback). **Picture Day** can add everyone in its collage to your list with one tap, and draws the classic navy ring picture with every avatar in a little house.
   - Your posts and followers are now stored, so reports load fast; older history can load at night, only if you want.
5. **v3 Good Neighbours import** (`import-v3`). If `x-neighbours/data/x-neighbours.yaml` in the owner's data folder is missing or its list is empty, look for the owner's v3 Good Neighbours list and ask the core skill (mode G) to import it, exactly as in the [Legacy import](../../../../skills/x-neighbours-migrate/SKILL.md#legacy-import-v3-good-neighbours) section. Tell the owner in one line, for example "Imported 42 Good Neighbours from your v3 backup." Nothing found: skip silently. Record `import-v3` in the Orientation log (`data/neighbours-orientation.yaml` steps) so it runs once. Never after a manual reset the owner explicitly asked for.
6. **New settings.** Compare the settings file with the [core schema](../../../../x-neighbours/schema.md). For missing fields, show the suggested values in one short list (built-in defaults) and ask the core skill to add only the accepted ones (mode D). Never change a value the owner set. If `x-followers.yaml` does not exist, ask the core skill for the first followers sync.
7. **Skill Init.** If there is no `SkillInitRequest` yet, offer it in one line ("Want me to tune the functions to your profile and recent posts? About a minute."). On a yes, run [Skill Init](../../../new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) with trigger `update`.
8. **History load.** If `history.status` in `x-sync.yaml` is missing or `not-asked`, offer it as rule DATA-05 says: the time and usage warning, the night suggestion, schedule tonight / now / not now.
9. **Record** `{version, time}` in `spec.releaseNotes` and set `neighbours/time`, as soon as the release note was shown.
10. **Home menu.** Greet by time of day with the owner's X account name ("Good evening, @handle!" plus a warm, light line) and show the tappable choice card (4 buttons + **More…**, `allowCustom: true`), as in [features/README.md](../../../README.md#home-menu). Mark new functions with "New" in the button label for this one time. Wait for the owner to choose. On the first open, add one short warm line that explains the X Neighbours idea, for example "Good evening, @SkyXFunNext! X Neighbours keeps track of the people who show up for your posts — your neighbours on the block."
11. **Run the pick** on its own Page (no back-link on the Page). When it finishes, send the 1–2 line summary and the Page link in chat without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu. Offer routines for it only when the owner asks or the function's skill suggests one (for example the morning and night 24h Report).

## Rules
- Short: the release note is one card, then the same Home menu as every start; never a second, different tour.
- After every function, the same menu card appears at the bottom of the chat with a friendly next-step prompt.
- Never overwrite an owner's setting; new fields only with the owner's OK.
- No history load without the owner's yes (DATA-05).
- The four feature names are fixed: 24h Report, Portal, Picture Day, Honor Roll.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
