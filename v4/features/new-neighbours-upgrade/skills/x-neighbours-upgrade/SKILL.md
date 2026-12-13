---
name: x-neighbours-upgrade
description: "Draft. Use when the owner asks to upgrade X Neighbours, when the Monday update check finds a newer release, or when the bot notices that its installed version differs from the released one: finds what changed between the installed version and the latest, builds a migration plan, shows it to the owner, and only after a yes backs up, updates, runs the migrate skill's steps, checks, writes an upgrade log, and rolls back on failure. Calls the migrate skill for data files and does not repeat its steps."
---

# Upgrade (draft)

Upgrade is the repeatable process the bot runs every time it gets a newer version of its files from our GitHub: the released bot in [Skybatan/x-neighbours](https://github.com/Skybatan/x-neighbours), and later the v4 design from this folder. Each run writes one **upgrade log** (`UpgradeRequest`). When something needs migrating, the log holds the **migration plan**. Fields: [schema.md](../../schema.md).

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** An upgrade makes no X call. Nothing irreversible happens without the owner's yes.

## How it relates to migrate, Update and Orientation
- **[Migrate](../../../../skills/x-neighbours-migrate/SKILL.md)** owns the data-version logic: each file's own `apiVersion` is the marker, the table of "From / To" steps, and the rules for a step (write to `.tmp` and rename, safe to run twice, keep ids and list entries, never delete a file). Upgrade reads that table to fill the plan's data steps, and asks the migrate skill to run them. Upgrade keeps no copy of the table.
- **Upgrade** decides *when* to migrate and records *what happened*: it compares bot versions, covers settings, skills and routines as well as data, asks the owner, backs up, checks, and writes the log.
- **[Update](../../../new-neighbours-update/skills/x-neighbours-update/SKILL.md)** is the owner-facing part after an upgrade: the quick release note, new settings with the owner's OK, the Skill Init offer, and the Home menu. Upgrade hands over to Update at the end of every successful run (step 13); Upgrade itself never shows the menu.
- **Orientation's end-of-run migrate check** also runs the migrate skill, but only checks. Upgrade is the only process that plans and runs a release migration and writes the upgrade log. When Upgrade reruns Orientation (step 10), the data steps are already done, so Orientation's check finds every file current and says nothing. Migrate steps are safe to run twice, so a repeated check changes nothing. Whether Orientation should skip its check while an upgrade is under way is an open question ([schema.md](../../schema.md)).

## Flow

One upgrade run, from the version check to the hand-over to Update.

```mermaid
flowchart TD
    trigger([Owner asks, Monday check,<br/>or version mismatch]) --> latest{Newer release?}
    latest -->|no| stopNode([Say so, no log])
    latest -->|yes| plan[Diff and migration plan]
    plan --> ask{Owner says yes?}
    ask -->|no| declined[(Log: declined)]
    ask -->|yes| backup[Back up data and bot files]
    backup --> apply[[Apply: pull, migrate steps]]
    apply --> validate{Checks pass?}
    validate -->|no| rollback[Restore the backup]
    validate -->|yes| orientCheck[[Orientation, only if setup<br/>needs checking again]]
    rollback --> failLog[(Log: rolled-back)]
    orientCheck --> okLog[(Log: upgraded)]
    okLog --> update[[Update: release note<br/>+ Home menu]]
```

## Reads and writes
- **Reads:** the installed version (newest `upgraded` log in `data/`; if there is none, `bot_version` in the released bot's `state.json`, or the `VERSION` of the installed clone), the latest release (`versions/latest.json` in the public repo: `version`, `release_notes`, `min_compatible_version`), `CHANGELOG.md` between the two versions, the migrate skill's table, [bot.yaml](../../../../bot.yaml) (functions and skills), [routines.yaml](../../../../routines.yaml), [rules/](../../../../rules/README.md), and the data files' `apiVersion`.
- **Writes:** only this folder's `data/`: the parent `neighbours-upgrade.yaml` and one `upgrade-request-<time>.yaml` per run.
- **Asks to write:** the migrate skill (data files, through the skill that owns each file: core files by [x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md), feature files by that feature's skill), [Orientation](../../../new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md) when setup needs checking again, and [Update](../../../new-neighbours-update/skills/x-neighbours-update/SKILL.md) for the release note and the Main Function Guide.
- Format rules are in [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md); they are not repeated here.

## When it runs
1. **The owner asks** to upgrade, or to check for a new version.
2. **The Monday update check** (suggested in [routines.yaml](../../../../routines.yaml), not live) finds a newer release. As in the released bot, it only asks; it never upgrades on its own.
3. **The bot notices a mismatch**: the installed version differs from the released one, for example after files were pulled outside Upgrade.

## Steps
1. **Parent.** Look up `data/neighbours-upgrade.yaml` by `neighbours/x-username`. If it is missing, create it with labels `neighbours/x-username` and `neighbours/start-time` (now, `yyyy-mm-dd-hh-mm-ss`, America/Toronto), and an empty `spec.upgradeRequests`.
2. **Installed version.** Read it as under Reads and writes.
3. **Latest release.** Read `versions/latest.json` and `CHANGELOG.md` from the public repo. If the latest is not newer, say so in one line and stop; write no log. A broken or pre-release version is not an upgrade.
4. **Diff.** List what changed between the two versions, by area: `data` (kinds, fields, `apiVersion`), `settings`, `skills`, `routines`, `rules`. Leave out docs-only changes.
5. **Migration plan.** For each change that touches the owner's data, settings, skills or routines, add a step: what, which files, and who runs it. Data steps name the row in the migrate skill's table (`migrateSection`); if that row is `TODO`, the plan says so and Upgrade does not run it. Add the checks and the rollback (restore the backup). Mark `approvalRequired` when a step changes, removes or replaces an owner file, a live routine, or the bot's skills.
6. **Show the owner the plan** in a few short, plain lines: versions, what changed, what will be migrated, and a yes/no question. Use everyday words (rule GB-07): no file names, commit ids or internal step names in chat. If they say no, write the log with `declined` and stop. Without the owner present (a routine), stop after showing the plan; write no log.
7. **Back up.** Before any change, copy every `data/` folder, the settings and the installed bot files to a backup folder outside the bot folder, named `upgrade-backup-<time>`. The owner decides when it can be removed.
8. **Apply.** Update the bot files (`git pull --ff-only`, as the released bot does). Run the plan's steps in order, data steps through the migrate skill. Never delete a request or day file, and never change a paused routine.
9. **Validate.** Run `python3 tests/validate.py --strict` on the bot folder, and check that every data file has the target `apiVersion`.
10. **Orientation, when setup needs checking again.** If the new version adds a setup step, changes the rules, the bot name or picture, or the list of features, or a check found a missing settings or parent file, run [Orientation](../../../new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md). It is safe to rerun and runs only the steps that are missing or whose result is gone. Its end-of-run migrate check then finds nothing to do. Set `orientationRerun: true` in the plan.
11. **Roll back on failure.** If a step or a check fails, restore the backup and check that the old version runs again. Tell the owner what failed in one line.
12. **Write the upgrade log.** Write `upgrade-request-<time>.yaml` with the labels (`neighbours/outcome` is `upgraded`, `nothing-to-migrate` or `rolled-back`) and the plan, with each step's `status` as it ended. Then append its name to `spec.upgradeRequests`. On success, tell the owner the result and the short release notes.
13. **Hand over to Update.** On success, run [Update](../../../new-neighbours-update/skills/x-neighbours-update/SKILL.md): it shows the quick release note, adds new settings with the owner's OK, and ends with the Home menu. Do not repeat the release notes here.

## Rules
- Read-only on X. Never post, and never open a pull request.
- Never update, migrate or roll back without the owner's yes to that plan.
- One migration at a time: do not start while Orientation or another Upgrade run is migrating.
- Only the skill that owns a file writes it; Upgrade asks.
- Keep the backup until the checks pass; never delete the owner's data.
- Save minimum info: versions, outcomes, areas and one-line steps. No release notes, file contents or totals in the log.
- Draft: not in the released bot.
