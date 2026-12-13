# new-neighbours-special-badge schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-special-badge](skills/x-neighbours-special-badge/SKILL.md) skill (function name: Special Badge). Inspired by the two special badges made by hand for Ari.

## XNeighboursSpecialBadge (parent)

- **File name:** `neighbours-special-badge.yaml` (`metadata.name: neighbours-special-badge`). **Cardinality:** one per X user, created when the function is enabled or first used.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created |

| spec field | Type | Meaning |
| --- | --- | --- |
| `specialBadgeRequests` | list of strings | names of every `SpecialBadgeRequest` |

## SpecialBadgeRequest

- **File name:** `special-badge-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many; one per badge the owner kept.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/count` | string number | number of accounts the badge honours (usually 1) |
| `neighbours/time` | time | when the badge was made; equals the time in the name |

| spec field | Type | Meaning |
| --- | --- | --- |
| `badge` | string | the badge title in the owner's words (kept in the log and used in the chat summary and draft post; the picture itself is headed "My Special X Neighbour" unless the owner asks for other title words), at most 40 characters (for example "First Neighbour"); it cannot be rebuilt, so it is kept |
| `accounts` | list | the people honoured |
| `accounts[].id` | string | X user id |
| `accounts[].username` | string | X username |
| `accounts[].name` | string, optional | X display name, saved next to `id` and `username` only when it is already in hand from the same lookup (no extra X call); never required and never used to match |

Not stored: the picture, the facts behind the badge (they come from core data and the other features' logs) and the post text.

## Open questions

- Should a badge also be listed on the honoured person's entry in the Good Neighbours list? Not for now: the list keeps only id, username and addedDate.
