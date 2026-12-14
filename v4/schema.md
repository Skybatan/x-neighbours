# X Neighbours bot schema (manifest and routines)

Format conventions (four keys, label rules, quoting, minimum info) are in [yaml-resource-storage](skills/yaml-resource-storage/SKILL.md). This page lists the two bot-level kinds at the root of this folder. The kinds of the data files are in each folder's own schema.md: the core's [x-neighbours/schema.md](x-neighbours/schema.md) and one per feature (listed in [bot.yaml](bot.yaml)). All files use `apiVersion: neighbours.sky/v1`. Neither kind holds personal data. They are written by hand when the bot's design changes, never by a skill at run time. [tests/validate.py](tests/validate.py) checks both against this page.

## XNeighboursBot

- **File name:** `bot.yaml`; `metadata.name` is `bot`. The bot's own name is `spec.displayName`.
- **Cardinality:** one per bot.

### metadata

| Field | Meaning |
| --- | --- |
| `annotations.description` | one line on what the file is |
| `annotations.versionNote` | why `spec.version` is a design target |

### spec

| Field | Type | Meaning |
| --- | --- | --- |
| `displayName` | string | the name shown to users |
| `version` | string | design target version; the published `VERSION` is written by the release workflow |
| `dataApiVersion` | string | the `apiVersion` every data file must have; the [migrate](skills/x-neighbours-migrate/SKILL.md) skill's target |
| `description` | string | what the bot does, in two sentences |
| `sourceRepo` | string | the public repo of the released bot |
| `avatar.url` | string | where the bot picture lives: the non-spinning (still) `logo-female.png`; never the official X logo |
| `avatar.note` | string | what it shows |
| `connectors` | list | `connectors[].name` (`X`), `connectors[].required`, `connectors[].access` (`ReadOnly`) |
| `entryPoint` | object | `entryPoint.skill` and `entryPoint.path`: the getting-started skill |
| `migration` | object | `migration.skill` and `migration.path`: the migrate skill |
| `settings` | object | `settings.kind` and `settings.path`: the owner's defaults file in core |
| `routines` | object | `routines.path`: the suggested schedules, see `XNeighboursRoutines` |
| `tests` | object | `tests.path`: how to run the validation |
| `dataRoot` | object | where a real user's live data lives, outside any single bot (rule DATA-07 in [rules/data.md](rules/data.md)): `dataRoot.path` (`/workspace/x-neighbours-data/<x-username>/`, `<x-username>` lowercased), `dataRoot.backupPath` (where a manual reset the owner explicitly asks for moves the old folder), `dataRoot.layout` (the folders under it), `dataRoot.note` |
| `home` | object | the Home menu: `home.path` (where the menu and the Page-per-function rule are written), `home.layout` (`choice-card`: tappable `SendQuestion` buttons, no numbers), `home.greeting` (the time-of-day greeting), `home.menu` (the tappable choice card: the 5 main buttons and `home.menu.more`, the 7-button More… card whose last button is Back to Main Menu), `home.subMenuBackButton` (every other question card ends with Back to Main Menu, which shows the Home menu at once), `home.afterFunction` (the menu card shown at the bottom of chat after every function, with its next-step prompt examples), `home.pagePerFunction` (`true`: every function shows its content on its own Page), `home.pageBackLink` (`false`: Pages carry no back-link or navigation hint) |
| `home.menu.more.buttons[].choices` | list, optional | the options of the follow-up card a More… button opens |
| `home.menu.buttons` | list | the 5 main Home buttons, in order: `home.menu.buttons[].label` (title — quick description), `home.menu.buttons[].style` (`primary` for the first), `home.menu.buttons[].opens` (a skill, or `more`); `home.menu.more.buttons` has the same fields for the More… card, which has at most 6 buttons (a choice card holds at most 6 options) and ends with Back to Main Menu, which opens `home`. A More… button that opens a follow-up card (`opens` `shout-outs` or `setup-feedback`) lists that card's options in `home.menu.more.buttons[].choices`, a list with the same `label` and `opens` fields, ending with Back to Main Menu |
| `core` | object | the core folder: `core.name`, `core.folder`, `core.skill`, `core.skillPath`, `core.schema`, `core.dataFlow`, `core.writes`, `core.kinds` |
| `functions` | list | one entry per function: `functions[].name`, `functions[].fixedName` (true for the four fixed feature names), `functions[].mainFunction` (true for the seven functions on the Home menu or under More…, not Good Neighbours, Feedback or Refresh Setup), `functions[].audience` (`new-owner` for Orientation, `existing-owner` for Update, `every-owner` for Skill Init), `functions[].folder`, `functions[].skill`, `functions[].skillPath`, `functions[].schema`, `functions[].kinds`, `functions[].scripts` (optional: bundled scripts the skill runs, such as Picture Day's renderer; each must exist, compile and be named in its skill) |
| `rules` | list | the hard rules: `rules[].name` and `rules[].text` |

All paths are relative to this folder. `core.writes` is the only folder the core skill writes, and the only folder only the core skill writes (the single-writer rule).

## XNeighboursRoutines

- **File name:** `routines.yaml`; `metadata.name` is `routines`.
- **Cardinality:** one per bot. These are **suggestions**. A live routine exists only after the owner accepts one, through the `routines` skill.

### Labels

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/timezone` | string | `America_Toronto`; the zone every cron below runs in |

### spec

| Field | Type | Meaning |
| --- | --- | --- |
| `routines` | list | the suggested schedules |
| `routines[].name` | string | unique routine name |
| `routines[].cron` | string | five-field cron, in the labelled zone |
| `routines[].skill` | string | the skill the routine runs; its prompt names it |
| `routines[].writes` | string | the folder the run writes, relative to this folder (the core folder for the sync) |
| `routines[].once` | boolean, optional | `true` for a one-time routine (the history load), removed after it finishes; left out for repeating routines |
| `routines[].prompt` | string | the text the routine runs |

## Open questions

- The `Requests`-list parents of the features (for example `periodReportRequests`) are the only cross-file links; the validator checks them in both directions.
