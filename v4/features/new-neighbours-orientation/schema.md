# new-neighbours-orientation schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-orientation](skills/x-neighbours-orientation/SKILL.md) skill, the first-run setup for **new owners**: a time-of-day greeting and the **Home menu** (tappable choice card) in front, and the quiet setup, the first syncs and [Skill Init](../new-neighbours-skill-init/schema.md) behind it. Existing owners get [Update](../new-neighbours-update/schema.md) instead. Orientation writes only this folder's `data/`; core files are written by [x-neighbours-core](../../x-neighbours/skills/x-neighbours-core/SKILL.md).

## XNeighboursOrientation

- **File name:** `neighbours-orientation.yaml` (`metadata.name: neighbours-orientation`). **Cardinality:** one per owner. It records which setup steps are finished, so a rerun can skip them. It stores **no analysis results** and not the function the owner picked: they can be worked out again or live only in the chat. What Skill Init changed is logged in its own folder.

### Labels

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner, from the connected X account |
| `neighbours/x-user-id` | string | X user id of the owner, from the connected X account |
| `neighbours/start-time` | time | when Orientation first ran (the file was created) |
| `neighbours/time` | time | when a step was last recorded |
| `neighbours/timezone` | string | `America_Toronto`; the zone of every time in the file |

### spec

| spec field | Type | Meaning |
| --- | --- | --- |
| `steps` | list | one entry per setup step that finished, was scheduled or was skipped |
| `steps[].name` | string | the step, see the step table below |
| `steps[].status` | string | `done`, `scheduled` (`history-load` only: a one-time night routine was created) or `skipped` (optional step the owner declined) |
| `steps[].time` | time | when the step first finished, was scheduled or was skipped; a rerun does not change it |

### Steps

| `steps[].name` | Part of the flow | Meaning |
| --- | --- | --- |
| `connect-x` | start | the X connection is checked and the owner's id and username are recorded |
| `home-menu` | front | the greeting and the Home menu (tappable choice card) were shown |
| `bot-profile` | behind the menu | the bot's name and picture are set from [bot.yaml](../../bot.yaml) |
| `rules` | behind the menu | the Active rules in [rules/](../../rules/README.md) are saved as memory |
| `feature-parents` | behind the menu | every feature's parent file exists |
| `import-v3` | behind the menu | the owner's v3 Good Neighbours list was found and imported into `x-neighbours.yaml` (automatic, no X call); not recorded when no v3 data was found |
| `seed-data` | behind the menu | the first posts and followers syncs seeded core |
| `skill-init` | behind the menu | Skill Init ran and its summary card was answered (saved, edited or declined) |
| `neighbours-list` | after the first function, optional | the starter Good Neighbours list: `done` when the owner accepted some people, `skipped` when declined |
| `history-load` | after the first function, optional | the history load offer: `done` (ran now), `scheduled` (tonight's one-time routine), `skipped` (not now) |
| `routines` | after the first function | the routines were offered; only the ones the owner said yes to are live |

The steps behind the menu run in parallel with the owner's choices, so their entries can be in any order. A step with no entry is not done yet. The migrate check is not recorded.

### Earlier step names

A file written by an earlier Orientation may list `profile`, `welcome-tour`, `feature-tour`, `main-function-guide`, `xposts-sync`, `background-analysis`, `settings` or `suggestions-review`. They count as done for `bot-profile`, `home-menu` (the three tour names), `seed-data` (`xposts-sync`, `background-analysis`) and `skill-init` (`settings`, `suggestions-review`). Old entries are not rewritten.

## Open questions

- The final menu look (icons, colours) follows the List mockup in `ui-mockups/`; the button labels are in [features/README.md](../../README.md#home-menu).
- Whether the owner's last pick should be remembered across conversations (today it lives only in the chat).
