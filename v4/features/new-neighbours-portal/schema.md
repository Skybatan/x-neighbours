# new-neighbours-portal schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-portal](skills/x-neighbours-portal/SKILL.md) skill (feature name: **Portal**). It replaces the Good Neighbours Newsletter of the earlier 4.0 drafts.

The Portal is a Page of **clickable `Display Name (@handle) ↗` links only** (for example `SkybatanX (@SkyXFunNext) ↗`, or `@handle ↗` when no display name is stored yet), so the owner can click through and greet their neighbours on X. **v4 skips profile/avatar pictures**: they cost extra X API calls, slow image downloads and uploads, and sometimes rendered broken. Portal reads stored YAML only and makes **zero live X API calls at runtime**, like the 24h Report and Honor Roll. It has **two sections**: (1) **Good Neighbours List** on top, the owner's hand-picked list (`XNeighbours`); (2) **Last 24h Neighbours** at the bottom, the people who engaged with the owner's posts made in the last 24 hours (core summary step, by post time), because the 24h Report already shows these neighbours with clickable links. No post summaries, no newsletter text. Only the Last 24h Neighbours are logged, because the Good Neighbours List is the list itself.

## XNeighboursPortal (parent)

- **File name:** `neighbours-portal.yaml` (`metadata.name: neighbours-portal`). **Cardinality:** one per X user, created when the feature is first used (or by Orientation's `feature-parents` step).

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created |

| spec field | Type | Meaning |
| --- | --- | --- |
| `portalRequests` | list of strings | names of every `PortalRequest` |

## PortalRequest

- **File name:** `portal-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many; one per Portal Page built.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/window` | string | always `day` (the 24 hours before `period-end`) |
| `neighbours/period-start` | time | start of the 24 hours |
| `neighbours/period-end` | time | end of the 24 hours |
| `neighbours/count` | string number | number of Last 24h Neighbours accounts logged (`accounts`) |
| `neighbours/time` | time | when the request was written; equals the time in the name |

| spec field | Type | Meaning |
| --- | --- | --- |
| `accounts` | list | the Last 24h Neighbours shown (second section, at the bottom), in Page order |
| `accounts[].id` | string | X user id |
| `accounts[].username` | string | X username |

Not stored: the Good Neighbours List (read from `XNeighbours` each time), display names (read from the stored optional `name` in core `XPosts` and `XNeighbours`), profile pictures (not used in v4), scores, counts per person and the Page itself.

## Open questions

- The Last 24h Neighbours can be rebuilt from `XPosts`; it is logged only so Special Badge and later runs can see who was featured. Drop `accounts` if that history is not needed.
- Resolved (2026-12-12): profile pictures are dropped in v4, so Portal needs no live lookup and no fallback circles.
