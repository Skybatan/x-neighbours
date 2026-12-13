# new-neighbours-picture-day schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-picture-day](skills/x-neighbours-picture-day/SKILL.md) skill (feature name: Picture Day).

## XNeighboursPictureDay (parent)

- **File name:** `neighbours-picture-day.yaml` (`metadata.name: neighbours-picture-day`). **Cardinality:** one per X user, created when the feature is enabled or first used.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created |

| spec field | Type | Meaning |
| --- | --- | --- |
| `pictureDayRequests` | list of strings | names of every `PictureDayRequest` |

## PictureDayRequest

- **File name:** `picture-day-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/source` | string | `summary` (core summary step over `XPosts`) or `manual` (the Good Neighbours list) |
| `neighbours/window` | string | `day`, `week`, `month` or `custom`; the owner is asked, and it may be longer than 24 hours |
| `neighbours/period-start` | time | start of the window |
| `neighbours/period-end` | time | end of the window |
| `neighbours/data` | string | where the engagement came from: `stored` (the YAML already covered the period), `synced` (core sync filled the missing recent days first) or `history` (a history load the owner agreed to filled older days) |
| `neighbours/rings` | string number | number of rings drawn (1 to 3; the renderer prints it) |
| `neighbours/count` | string number | number of accounts saved |
| `neighbours/time` | time | when the request was written; equals the time in the name |

| spec field | Type | Meaning |
| --- | --- | --- |
| `periodReport` | object, optional | link to a 24h Report for the same 24 hours (a `day` window only) |
| `periodReport.kind` | string | `PeriodReportRequest` |
| `periodReport.name` | string | name of that `PeriodReportRequest` |
| `accounts` | list | accounts in the circle, ordered by rank |
| `accounts[].rank` | integer | 1-based position; 1 is the closest to the owner |
| `accounts[].id` | string | X user id |
| `accounts[].username` | string | X username |
| `accounts[].name` | string, optional | X display name, saved next to `id` and `username` only when it is already in hand from the same lookup (no extra X call); never required and never used to match |

The ring of each account is not stored; it follows from `rank` and `neighbours/rings`. The picture itself (and the small input JSON the renderer reads) are generated exports in the owner's `reports/` folder, safe to delete and never listed in the YAML. [scripts/render_picture_day.py](scripts/render_picture_day.py) is the bundled renderer (classic dark-navy rings, every avatar in a house outline); run it with `--self-test` to prove it works without any X call.

**Good Neighbours.** After the collage is delivered, Picture Day offers **Add all to Good Neighbours** when some pictured `accounts` (by `id`) are not yet in the core `x-neighbours.yaml`. The core skill (mode B) adds them with their `id`, `username` and optional `name`, and today's `addedDate`. Nothing about that choice is stored in the `PictureDayRequest`, and no display name is added to `accounts`.

## Open questions

- Data strategy is v4.0: stored YAML first, then a core sync for missing recent days, then a history load (with the owner's yes) for older days. It will be revised in v4.x (for example, a direct X API path for long periods without storing).
- The ring rule (one ring up to 8 neighbours, two up to 22, three beyond, 8 / 14 / 20 per ring) comes from the v3 picture and lives in the renderer, not in the data.
- `neighbours/time` equals `period-end`, so one is redundant.
