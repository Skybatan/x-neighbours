# new-neighbours-audit schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-audit](skills/x-neighbours-audit/SKILL.md) skill. In v4 the audit covers followers the owner does not follow back, taken from the core `XFollowers` data, in fresh batches of 10 that skip anyone already in an earlier `AuditRequest`. It runs immediately when picked, with no confirmation or Skill Init gate. Each follower gets a simple **Follow back** or **Skip** suggestion from a basic quality standard (real, active human or creator; not scam, spam, bot or NSFW) plus the owner's optional `audit.customRules` in the settings. The outcome stays in the one-line `reason` (a follow reason or a not-follow reason). The Page uses Portal's clean style (no avatars, `Display Name (@handle) ↗` links) with two sections, **Recommended to Follow Back** and **Skip**. Every reviewed account is saved, so the next run picks new people.

## XNeighboursAudit (parent)

- **File name:** `neighbours-audit.yaml` (`metadata.name: neighbours-audit`). **Cardinality:** one per X user, created when the feature is enabled or first used.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created (equals the first request's time in the sample) |

| spec field | Type | Meaning |
| --- | --- | --- |
| `auditRequests` | list of strings | names of every `AuditRequest` |

## AuditRequest

- **File name:** `audit-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many; one per audit run.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/count` | string number | total accounts in both lists |
| `neighbours/time` | time | when the audit was written; equals the time in the name |

| spec field | Type | Meaning |
| --- | --- | --- |
| `followBackAccounts` | list | followers suggested to **follow back** (Page section Recommended to Follow Back) |
| `notFollowBackAccounts` | list | followers suggested to **skip** (Page section Skip) |
| `...Accounts[].id` | string | X user id |
| `...Accounts[].username` | string | X username |
| `...Accounts[].name` | string, optional | X display name, saved only because the audit reads each profile anyway (`user.fields=name`, no extra X call); the Page shows `Display Name (@handle) ↗` from it. Never used to match |
| `...Accounts[].reason` | string | one-line follow reason (Follow back) or not-follow reason (Skip) |

## Open questions

- The candidate follow-back lists (`followedBackAccounts` / `notFollowedBackAccounts`) were removed in v4, so the old naming clash is gone.
- `reason` is free text, which goes beyond id plus username (the owner asked for a reason, so the skill keeps it to one line).
- The sample ids (`1000000000000000001` and so on, `example_follower_N`) coincide with the core samples' `example_neighbour_N` ids. Only a sample issue.
- There is no label for how many followers were waiting; the chat says it.
- The first sample has `neighbours/start-time` equal to the first request time; the skill uses "now" at creation, which gives the same result.
