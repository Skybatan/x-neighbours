# x-neighbours (core) schema

Format conventions (four keys, label rules, quoting, minimum info) are in [yaml-resource-storage](../skills/yaml-resource-storage/SKILL.md). This page lists the kinds in `data/` (`XPosts`, `XFollowers`, `XSync`, `XNeighbours`, `XNeighboursSettings`), matching the sample files. All files use `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss` in America/Toronto. Written only by the [x-neighbours-core](skills/x-neighbours-core/SKILL.md) skill. Flows: [workflow/data-flow.md](workflow/data-flow.md).

**Where the data lives.** The `data/` folder next to this page holds **sample data**. A real user's live core data is in `/workspace/x-neighbours-data/<x-username>/x-neighbours/data/`, a user-level folder outside any single bot instance (`<x-username>` is the owner's X username in lowercase), so deleting and recreating the bot keeps the Good Neighbours list (`addedDate`), the follower history (`firstSeenDate`, `leftDate`), the stored posts and the sync state. A recreated bot loads it automatically on first start and tells the owner in one short line. Only if the owner later explicitly asks to start fresh or reset is the folder archived (never deleted) to `/workspace/x-neighbours-data/<x-username>-backup-<yyyy-mm-dd-hh-mm-ss>/`. Rule DATA-07 in [rules/data.md](../rules/data.md) and `spec.dataRoot` in [bot.yaml](../bot.yaml).

v4 keeps two kinds of tracking data: **posts** (`XPosts`, the owner's posts and who engaged in their first 24 hours) and **followers** (`XFollowers`, who follows the owner and whom the owner follows). `XSync` records how far the stored data reaches, so a sync or a history load knows where to start.

## XPosts

- **File name:** `x-posts-<yyyy-mm-dd>.yaml`; `metadata.name` is the same without `.yaml`.
- **Cardinality:** one per Toronto day on which the owner posted. Days with no posts have no file.

### Labels

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/date` | `yyyy-mm-dd` | the day of the posts in this file |
| `neighbours/time` | time | last update (the last pull that touched this file) |

### spec

| Field | Type | Meaning |
| --- | --- | --- |
| `posts` | list | the owner's posts for that day |
| `posts[].id` | string | X post id |
| `posts[].time` | time | when the post was made |
| `posts[].name` | string | first 80 characters of the post text, trailing spaces trimmed (79 possible); not a summary |
| `posts[].repliedAccounts` | list, optional | accounts that replied |
| `posts[].quotedAccounts` | list, optional | accounts that quoted the post |
| `posts[].likedAccounts` | list, optional | accounts that liked the post |
| `posts[].repostedAccounts` | list, optional | accounts that reposted the post |
| `...Accounts[].id` | string | X user id |
| `...Accounts[].username` | string | X username |
| `...Accounts[].name` | string, optional | X display name (for example `SkybatanX`), from the same engagement response (`user.fields=username,name`, no extra X call). Used by Portal for `Display Name (@handle) ↗`. Refreshed when the account is seen again |
| `repliedAccounts[].time`, `quotedAccounts[].time` | time | when the reply or quote was posted |

Likes and reposts have no `time`: X does not provide it. A list with no accounts is left out. The key for dedupe is the post `id` plus the account `id`.

**The 24-hour rule.** Engagement is pulled while a post is younger than `sync.engagementHours` (24) and once more at the first sync after it turns 24 hours old. Older posts are not pulled again. After 24 hours a post rarely gains reach on X, so a late reply or like may be missed; that is the accepted trade-off for fewer reads and faster reports. A history load (mode F) pulls each old post's engagement once.

## XFollowers

- **File name:** `x-followers.yaml`; `metadata.name` is `x-followers`.
- **Cardinality:** one per owner. Written by core mode E (followers sync). It is the only place follow relationships are kept: a candidate or follower the owner follows is tracked here, so no feature runs its own follow-back check.

### Labels

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/x-user-id` | string | X user id of the owner |
| `neighbours/start-time` | time | when the file was created (the first followers sync) |
| `neighbours/time` | time | the last sync that changed the file |

### spec

| Field | Type | Meaning |
| --- | --- | --- |
| `followers` | list | accounts that follow the owner, or did |
| `following` | list | accounts the owner follows, or did |
| `followers[].id`, `following[].id` | string | X user id |
| `followers[].username`, `following[].username` | string | X username |
| `...[].firstSeenDate` | string `yyyy-mm-dd` | the Toronto day a sync first saw the relationship. X gives no follow date, so this cannot be rebuilt later. For the first sync it is the sync day |
| `...[].leftDate` | string `yyyy-mm-dd`, optional | the day a sync found the relationship gone (unfollow). Removed again if the relationship comes back; `firstSeenDate` is kept |

A **follow-back** is an id in both lists with no `leftDate`; it is worked out when needed, never stored. When the owner follows a suggested candidate, the next sync adds it to `following`; if it follows back, it appears in `followers`. Counts, ratios and profile data are not stored.

## XSync

- **File name:** `x-sync.yaml`; `metadata.name` is `x-sync`.
- **Cardinality:** one per owner. Bot-owned state, written only by the core skill. It holds only what cannot be rebuilt from the other files: when each sync last ran, how far back the stored posts reach, and the owner's answer about a history load.

### Labels

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/time` | time | last change to the file |

### spec

| Field | Type | Meaning |
| --- | --- | --- |
| `posts.lastSyncTime` | time | when mode A last finished |
| `posts.storedFrom` | string `yyyy-mm-dd` | the oldest Toronto day whose posts are fully stored (days without posts have no file, so this cannot be read from the file names) |
| `followers.lastSyncTime` | time | when mode E last finished |
| `history.status` | string | `not-asked`, `declined`, `scheduled`, `running`, `partial` (stopped at a limit, resumes on the next run) or `done` |
| `history.days` | number, optional | how many days back the owner agreed to load |
| `history.approvedTime` | time, optional | when the owner said yes |
| `history.loadedFrom` | string `yyyy-mm-dd`, optional | the oldest day loaded so far |

## XNeighbours

- **File name:** `x-neighbours.yaml`; `metadata.name` is `x-neighbours`.
- **Cardinality:** one per owner. The owner's hand-picked **Good Neighbours list** (the custom list). It is section 1 (Good Neighbours List, on top) of Portal and the `manual` source of Picture Day and Honor Roll.

### Labels

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/x-user-id` | string | X user id of the owner |
| `neighbours/start-time` | time | when the list was created |
| `neighbours/time` | time | last change to the list |
| `neighbours/timezone` | string | `America_Toronto` (a label value cannot contain `/`) |

### spec

| Field | Type | Meaning |
| --- | --- | --- |
| `neighbours` | list | the owner's hand-picked list, added and removed only by the owner |
| `neighbours[].id` | string | X user id |
| `neighbours[].username` | string | X username |
| `neighbours[].name` | string, optional | X display name (for example `FSDMedic`), used by Portal for `Display Name (@handle) ↗`. Saved when the person is added (free in the same lookup) or by the v3 import; refreshed by a later sync that sees the account. Missing: Portal shows `@handle ↗` |
| `neighbours[].addedDate` | string `yyyy-mm-dd` | the day the owner added the person |

No totals, scores or ranks are stored.

## XNeighboursSettings

- **File name:** `x-neighbours-settings.yaml`; `metadata.name` is `x-neighbours-settings`.
- **Cardinality:** one per owner. Created by core mode D after the owner accepts the [Skill Init](../features/new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) suggestions during [Orientation](../features/new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md) (or [Update](../features/new-neighbours-update/skills/x-neighbours-update/SKILL.md) adds new fields for an existing owner); changed only on the owner's request. Every feature skill **reads** it for its defaults and never writes it.
- **Ownership:** `spec` is owner-owned (changed only when the owner asks, written only by the core skill). `neighbours/time` is bot-owned (set when the core skill changes the file). `goodNeighboursPageId` is bot-owned too: the core skill saves it when it first writes the Good Neighbours Page.

### Labels

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/x-user-id` | string | X user id of the owner; the id every skill uses to skip the owner's own account |
| `neighbours/start-time` | time | when the settings were created |
| `neighbours/time` | time | last change |
| `neighbours/timezone` | string | `America_Toronto` (a label value cannot contain `/`); the zone for every file name, time label and window |

### spec

| Field | Type | Built-in default | Meaning |
| --- | --- | --- | --- |
| `weights` | list | quote 4, reply 3, repost 2, like 1 | points per engagement type for the core summary step |
| `weights[].name` | string | | `quote`, `reply`, `repost` or `like` |
| `weights[].points` | number | | points for one engagement |
| `ratioBand.tolerancePercent` | number | 50 | a peer's following/follower ratio may differ from the owner's by this percent |
| `ratioBand.maxRatio` | number | 3 | an account that follows more than it is followed is fine up to this ratio |
| `sync.days` | number | 7 | how far back mode A looks for new posts when nothing newer is stored (how far, not how often) |
| `sync.hour` | number | 6 | the Toronto hour of the one daily sync (posts and followers) |
| `sync.catchUpOnOpen` | boolean | true | run a catch-up sync when a conversation starts, only if `posts.lastSyncTime` is missing or 60 minutes old or older (the 1-hour YAML cache, rule DATA-08). Never hourly polling |
| `sync.engagementHours` | number | 24 | engagement is pulled only while a post is younger than this (the 24-hour rule) |
| `sync.followers` | boolean | true | include the followers sync (mode E) in the daily sync |
| `history.days` | number | 90 | how far back a history load reaches, when the owner agrees to one |
| `history.hour` | number | 2 | suggested Toronto hour for a history load: night, when the owner is not using X or the bot |
| `candidate.keyword` | string | `tesla` | the main keyword when the owner gives none; Skill Init suggests one from the owner's profile and posts |
| `candidate.relatedTerms` | list of strings | `tesla`: FSD, cybertruck, robotaxi, Model Y, Optimus | extra pool search terms |
| `candidate.topicFigure` | list of strings | `tesla`: Elon, Musk | the person most tied to the keyword, for the fan/critic filter; empty for none |
| `candidate.ownerStance` | string | `positive` | `positive` (keep fans, drop critics) or `critical` (the reverse) |
| `candidate.count` | number | 10 | accounts per candidate request; kept at 10 for speed |
| `candidate.activityDays` | number | 3 | the activity window, in days |
| `candidate.minKeywordPosts` | number | 3 | keyword posts for Tier A (a bio mention counts as 1) |
| `candidate.recentDays` | number | 14 | an id suggested within this many days is skipped |
| `candidate.readBudget` | number | 80 | X reads per candidate run; hard stop at 1.5 times this |
| `features` | list | see sample | one entry per feature, keyed by `name` |
| `features[].name` | string | | `period-report`, `portal`, `picture-day`, `honor-roll` or `audit`. Find Following, Special Badge, Feedback and Skill Init have no entry: they read the `candidate.*` fields or need no defaults |
| `features[].window` | string | | `day` (24 hours), `week` (7 days) or `month` (30 days) before now. Always `day` for `period-report` and `portal` |
| `features[].hours` | list of numbers | `period-report`: 8 and 21 | the suggested Toronto hours to run it (morning and night) |
| `features[].count` | number | | how many accounts to take (period-report: neighbours chart rows 20; portal: Last 24h Neighbours tiles 20; picture-day 10, honor-roll 5, audit 10) |
| `features[].source` | string | `summary` | picture-day and honor-roll only: `summary` (core summary step over `XPosts`) or `manual` (the Good Neighbours list) |
| `features[].manualOrder` | string | `engagement` | `engagement` or `addedDate`: how a `manual` source is ordered |
| `features[].rings` | number | 3 | picture-day only: the most rings the renderer may draw (1 to 3); it uses fewer when there are few neighbours |
| `features[].activeDays` | number | 7 | audit only, **retired**: the simplified audit (2026-12-12) ignores it; an old file may still carry it, and it is never written again |
| `features[].topicCues` | list of strings | empty | audit only, **retired**: the simplified audit (2026-12-12) ignores it; an old file may still carry it, and it is never written again |
| `audit.customRules` | list of strings, optional | empty | the owner's own extra Follower Audit rules, in plain words (for example "skip accounts with no profile picture"), added on top of the basic default standard. Written by core mode D only when the owner asks; empty or missing means the basic standard only |
| `goodNeighboursPageId` | string, optional | the canvas id of the owner's Good Neighbours Page (core mode B, step 6). Saved when the Page is first written and reused to rewrite that same Page after a change. Only the id, never the URL or the list. Missing: no Page has been written yet |
| `orientation.postCount` | number | 100 | how many of the owner's latest original posts Skill Init reads (50 to 100) |

A field left out of the file means its built-in default. [Skill Init](../features/new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) tailors the functions by suggesting these values (candidate criteria first); the owner accepts them and core mode D writes them. A request label (`neighbours/source`, `neighbours/count`, `neighbours/window`, `neighbours/rings`) records what that run actually used, so a later change of settings does not rewrite history. Scoring for candidates (the finder's own points) stays in its skill: it is not an engagement score.

## Open questions

- `XPosts` has no `neighbours/x-user-id` label; the id comes from settings.
- Sample ids (`1000000000000000001` and so on) are reused with other usernames in the audit and followers samples. Real ids are unique per account, so this only matters for tests.
- `firstSeenDate` of the first followers sync is the sync day, not the real follow day; X does not give it.
- `tour.postCount` (4.0 drafts before 2026-12-11) is now `orientation.postCount`. The Good Neighbours Newsletter of the earlier 4.0 drafts became Portal (2026-12-12): `features[newsletter]` is now `features[portal]`, built-in count 20.
