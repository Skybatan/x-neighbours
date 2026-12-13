# new-neighbours-ghost schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-ghost](skills/x-neighbours-ghost/SKILL.md) skill (the **Ghost Neighbours** button under More…). Ghost Neighbours lists the **latest 10 accounts the owner follows who do not follow back**, most recently followed first. X calls this kind of behaviour **follow churn** (follow someone, wait for the follow back, then unfollow); the neighbours name for the one-way ones is a ghost. It runs immediately when picked, with no confirmation or Skill Init gate, and is read-only on X: the owner unfollows on X, and the next run simply shows the next latest 10. There is **no skip list**: a run never needs to know what an earlier run showed, because anyone the owner unfollowed is gone from the live following list. The Page uses Portal's clean style (no avatars, `Display Name (@handle) ↗` links) with a one-line context under each person. The log keeps only who was shown.

## XNeighboursGhost (parent)

- **File name:** `neighbours-ghost.yaml` (`metadata.name: neighbours-ghost`). **Cardinality:** one per X user, created when the feature is enabled or first used.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created (equals the first request's time in the sample) |

| spec field | Type | Meaning |
| --- | --- | --- |
| `ghostRequests` | list of strings | names of every `GhostRequest` |

## GhostRequest

- **File name:** `ghost-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many; one per run that found at least one account.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/count` | string number | accounts shown in this run (10 or fewer) |
| `neighbours/time` | time | when the run was written; equals the time in the name |

| spec field | Type | Meaning |
| --- | --- | --- |
| `accounts` | list | the accounts shown, most recently followed first |
| `accounts[].id` | string | X user id |
| `accounts[].username` | string | X username |
| `accounts[].name` | string, optional | X display name, saved only because the run reads each profile anyway (`user.fields=name`, no extra X call); the Page shows `Display Name (@handle) ↗` from it. Never used to match |

Not stored, because the next run looks it up again: follower and following counts, bios, the one-line context, and any "looks like follow churn" hint.

## Open questions

- The log is only a record of what was shown. No later run reads it to skip anyone (the live following list already drops anyone the owner unfollowed), so it could be dropped; it stays because every function keeps a minimal request log.
- X returns the following list newest first, but gives no follow date, so the Page shows no "followed on" date.
- The sample ids (`1000000000000000021` and so on, `example_ghost_N`) are only samples.

