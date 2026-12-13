# new-neighbours-upgrade schema (draft)

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-upgrade](skills/x-neighbours-upgrade/SKILL.md) skill. **Draft** for review. Upgrade is the technical migration; the owner-facing release note and Home menu after it are [Update](../new-neighbours-update/schema.md).

## XNeighboursUpgrade (parent)

- **File name:** `neighbours-upgrade.yaml` (`metadata.name: neighbours-upgrade`). **Cardinality:** one per X user, created on the first upgrade run.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created |

| spec field | Type | Meaning |
| --- | --- | --- |
| `upgradeRequests` | list of strings | names of every `UpgradeRequest`, oldest first |

The installed version is not stored here: it is the `neighbours/to-version` of the newest request with `neighbours/outcome: upgraded`.

## UpgradeRequest (upgrade log)

- **File name:** `upgrade-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many; one per upgrade run that reached a decision or a result.

### Labels

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/from-version` | string | installed bot version before the run, as in `VERSION` (`3.0.0`) |
| `neighbours/to-version` | string | the released version the run moved to, or offered |
| `neighbours/trigger` | string | `owner` (the owner asked), `routine` (the Monday update check), `mismatch` (the bot noticed the versions differ) |
| `neighbours/outcome` | string | `upgraded`, `nothing-to-migrate` (updated, no migration needed), `declined` (the owner said no), `rolled-back` (a step or check failed and the backup was restored) |
| `neighbours/time` | time | when the log was written; equals the time in the name |

### spec

| spec field | Type | Meaning |
| --- | --- | --- |
| `migrationPlan` | object, optional | the plan for this run; left out when nothing needed migrating |

### spec.migrationPlan (migration plan)

| Field | Type | Meaning |
| --- | --- | --- |
| `migrationPlan.changes` | list | what changed between the two versions that affects the owner |
| `migrationPlan.changes[].area` | string | `data`, `settings`, `skills`, `routines`, `rules` |
| `migrationPlan.changes[].change` | string | one line |
| `migrationPlan.steps` | list | the migration steps, in run order |
| `migrationPlan.steps[].name` | string | short step name, unique in the plan |
| `migrationPlan.steps[].area` | string | the area the step migrates |
| `migrationPlan.steps[].action` | string | one line: what the step does |
| `migrationPlan.steps[].runBy` | string | the skill that runs it: `x-neighbours-migrate`, `x-neighbours-core`, a feature skill, `x-neighbours-orientation`, `x-neighbours-update`, or `x-neighbours-upgrade` |
| `migrationPlan.steps[].migrateSection` | string, optional | the row in the [migrate](../../skills/x-neighbours-migrate/SKILL.md) table the step uses (`legacy-import`, `sandbox-import`) |
| `migrationPlan.steps[].approvalRequired` | boolean, optional | `true` when the step needs the owner's yes; left out when false |
| `migrationPlan.steps[].status` | string | `done`, `skipped`, `failed`, `not-run` |
| `migrationPlan.checks` | list | the checks run after the steps |
| `migrationPlan.checks[].name` | string | `validate` (`tests/validate.py --strict`), `api-version` (every data file at the target), `orientation` (setup complete) |
| `migrationPlan.checks[].result` | string | `passed`, `failed`, `not-run` |
| `migrationPlan.rollback` | object | how to undo the run |
| `migrationPlan.rollback.backup` | string | name of the backup folder, outside the bot folder |
| `migrationPlan.rollback.status` | string | `kept` (checks passed, backup still kept), `restored` (rolled back), `removed` |
| `migrationPlan.approval` | object | the owner's decision on the plan |
| `migrationPlan.approval.required` | boolean | `true` when any step needs the owner's yes |
| `migrationPlan.approval.decision` | string | `approved`, `declined`, `pending` |
| `migrationPlan.approval.time` | time, optional | when the owner decided |
| `migrationPlan.orientationRerun` | boolean, optional | `true` when Orientation was rerun after the migration; left out when not |

## Open questions

- Orientation ends every run with the migrate check. Should it skip that check while an Upgrade run is under way, or is "migrate steps are safe to run twice" enough?
- The backup folder is outside the bot folder, so the log keeps only its name. Where should backups live in the bot's persistent storage, and when may they be removed?
- Where does an installed v4 bot keep its version? The samples use the newest `upgraded` log. A label on this parent, or `bot.yaml` `spec.version`, are other options.
- `neighbours/outcome: nothing-to-migrate` records an update that needed no migration. Should a plain update be logged at all?
- Versions are written without `v` (`3.0.0`), as in the public `VERSION` file.
