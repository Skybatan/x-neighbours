# new-neighbours-period-report schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-period-report](skills/x-neighbours-period-report/SKILL.md) skill (feature name: 24h Report). The `postId` values point to `id` in `../../x-neighbours/data/x-posts-<day>.yaml`.

In v4 the 24h Report covers **24 hours only**, picked by **post time**, and is shown on a **Page with charts**: a totals strip, then one stacked horizontal bar chart of the neighbours (everyone who engaged, ranked across all those posts, since one follower may like or reply to several). The Page has no By Post section, no "By People" heading and no `# | Neighbour` table; each neighbour's name label on the chart links to their X profile (`https://x.com/<username>`). It has no unreplied-reply reminder. Every number, person and rank is worked out from the stored `XPosts` lists each time and is not stored.

## XNeighboursPeriodReport (parent)

- **File name:** `neighbours-period-report.yaml` (`metadata.name: neighbours-period-report`). **Cardinality:** one per X user.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created |

| spec field | Type | Meaning |
| --- | --- | --- |
| `periodReportRequests` | list of strings | names of every `PeriodReportRequest` |

## PeriodReportRequest

- **File name:** `period-report-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many; usually two a day (morning and night).

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/window` | string | always `day` (the 24 hours before `period-end`) |
| `neighbours/slot` | string | `morning`, `night` or `other` (asked outside the two suggested times) |
| `neighbours/period-start` | time | start of the window |
| `neighbours/period-end` | time | end of the window |
| `neighbours/count` | string number | number of the owner's posts in the report |
| `neighbours/time` | time | when the report was written; equals the time in the name |

| spec field | Type | Meaning |
| --- | --- | --- |
| `posts` | list | the owner's posts made in the window, newest first |
| `posts[].postId` | string | X post id; key into `XPosts` |

No accounts, numbers, ranks, charts or post text are stored: the neighbours chart can be built again from the `XPosts` day files.

## Open questions

- The label `neighbours/time` equals `period-end`, so one of them is redundant.
- A post's numbers can grow until its final 24-hour pull, so a morning report and the night report may show different numbers for the same post. That is expected.
- The neighbours chart ranks by total actions; whether ties should use the settings weights or the number of posts is open (today: weights, then posts).
