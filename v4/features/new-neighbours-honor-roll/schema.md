# new-neighbours-honor-roll schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-honor-roll](skills/x-neighbours-honor-roll/SKILL.md) skill (feature name: Honor Roll). In v4 the skill also drafts an X post so the owner can share the roll; the draft is not stored.

## XNeighboursHonorRoll (parent)

- **File name:** `neighbours-honor-roll.yaml` (`metadata.name: neighbours-honor-roll`). **Cardinality:** one per X user, created when the feature is enabled or first used.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created |

| spec field | Type | Meaning |
| --- | --- | --- |
| `honorRollRequests` | list of strings | names of every `HonorRollRequest` |

## HonorRollRequest

- **File name:** `honor-roll-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/source` | string | `summary` (core summary step over `XPosts`) or `manual` (the Good Neighbours list, `XNeighbours`) |
| `neighbours/count` | string number | number of accounts saved |
| `neighbours/time` | time | when the request was written; equals the time in the name |

| spec field | Type | Meaning |
| --- | --- | --- |
| `accounts` | list | honourees, in rank order |
| `accounts[].id` | string | X user id |
| `accounts[].username` | string | X username |
| `accounts[].name` | string, optional | X display name, saved next to `id` and `username` only when it is already in hand from the same lookup (no extra X call); never required and never used to match |

## Open questions

- The `summary` sample (`honor-roll-request-2026-12-07-09-30-00`) lists `example_honoree_1` to `5` (ids `2000000000000000001` to `...005`). None of them appears in the core `XPosts` files, so the sample could not have come from the summary step. The manual sample (12-14) lists the five `XNeighbours` entries, which is consistent.
- No window labels, so the period honoured is not recorded. No `rank` field, so the list order is the rank.
