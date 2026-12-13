---
name: x-neighbours-migrate
description: "Use when an X Neighbours data file has an apiVersion older than neighbours.sky/v1, when a new bot version raises the data version, or on the first run after an update: checks every data file's apiVersion and migrates it in place, never touching engagement data. Stub: v1 is the only version so far."
---

# X Neighbours migration

Target data version: **`neighbours.sky/v1`**. This is a stub in the pattern of `family-book-migrate`: the marker, the table and the rules are fixed now; a step is added to the table when a version is released. Today there is nothing to migrate, so this skill only checks and reports.

Format rules are in [yaml-resource-storage](../yaml-resource-storage/SKILL.md). Field lists are in each folder's `schema.md`. Core data is written only by [x-neighbours-core](../../x-neighbours/skills/x-neighbours-core/SKILL.md); a migration of a core file is **performed by the core skill** on this skill's request, and a feature file by that feature's skill.

## Marker

Each file's own `apiVersion` is the marker. There is no other version file.

| `apiVersion` | Meaning |
| --- | --- |
| `neighbours.sky/v1` | Current. Leave the file alone. |
| `neighbours.sky/v1beta1`, `neighbours.sky/v1alpha1` | Not used yet. Reserved for a future experimental step (Kubernetes maturity order: alpha, beta, stable). |
| `neighbours.skybatan.github.io/v1` | An early candidate-request shape from the 4.0 sandbox. Treat it as an X Neighbours file of `neighbours.sky/v1` for reading; rewrite only the `apiVersion` through the candidate skill when the owner agrees. |
| anything else, or missing | Not an X Neighbours file. Do not touch it. Report it. |

## When it runs

1. At the end of every [Orientation](../../features/new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md) run, inside [Upgrade](../../features/new-neighbours-upgrade/skills/x-neighbours-upgrade/SKILL.md), and on the owner's first run after the bot updated.
2. Read every file under `x-neighbours/data/` and each feature's `data/`. Skip `test-data/`.
3. If every file is `neighbours.sky/v1`, say nothing.
4. If a file needs a step, say one line before changing anything ("I'm updating your X Neighbours data to v2. Your posts and neighbours stay as they are."), run the steps in order, then report: files updated, files skipped, anything flagged.

## How a future version migrates

When `v2` is released, add a row here and a section below it. A migration step must:
- change `apiVersion`, `kind` or field names only as the section lists, and keep ids, usernames, times and every list entry;
- write each file to `<file>.tmp` and rename it over the original, one file at a time, so a stopped run can resume;
- be safe to run twice: a file already at the new version is skipped;
- never total, score or rank anything, and never delete a request file or a day file;
- add the new settings fields with their built-in defaults, and leave the owner's values alone;
- update the schema.md files and bump the bot version in [bot.yaml](../../bot.yaml) in the same release.

| From | To | Section | Status |
| --- | --- | --- | --- |
| v3.0 JSON store of the released bot (Good Neighbours list) | `neighbours.sky/v1` (`XNeighbours`) | [Legacy import](#legacy-import-v3-good-neighbours) | Defined (2026-12-12): automatic at initialization when the v4 Good Neighbours list is missing or empty. |
| 4.0 drafts before 2026-12-11: `CandidateFollowBackRequest` files and the candidate parent's `candidateFollowBackRequests` list | `neighbours.sky/v1` without them | Retired follow-back | Leave the files as they are and stop reading them; remove the parent list through the candidate skill. Follow-backs are tracked in the core `XFollowers` data (first followers sync). Settings: `tour.postCount` becomes `orientation.postCount`; the newsletter's `source` and `manualOrder` are dropped. |
| 4.0 drafts before 2026-12-12: the Good Neighbours Newsletter (`XNeighboursNewsletter`, `NewsletterRequest` in `features/new-neighbours-newsletter/data/`) | `neighbours.sky/v1` Portal (`XNeighboursPortal`, `PortalRequest`) | Newsletter to Portal | Leave the old newsletter files as they are and stop reading them (Special Badge may still read their `topAccounts` as history). Create the Portal parent on first use. Settings: the `features` entry `newsletter` becomes `portal` (`window: day`, `count` 20 unless the owner set one); ask the core skill (mode D). Orientation step names `main-function-guide`, `background-analysis` and `suggestions-review` count as `home-menu`, `seed-data` and `skill-init` (no rewrite). |
| sandbox kinds `sky.neighbours.x/v1` (`NeighbourCandidateRequest`, `NeighbourFollowBackRequest`, in `tools/yamlres`) | `neighbours.sky/v1` (`CandidateRequest`; old follow-back files are retired, see the row above) | Sandbox import | `TODO`: only if the owner has real files in the old shape. |

## Legacy import (v3 Good Neighbours)

Existing v3 owners keep their hand-picked Good Neighbours list in v3 JSON files on the box. A brand-new v4 bot instance starts with an empty user folder, so **initialization imports that list automatically** for every existing user. It runs in [Orientation](../../features/new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md) (step `import-v3`, behind the Home menu) and in [Update](../../features/new-neighbours-update/skills/x-neighbours-update/SKILL.md) (step 5), is routed by [getting-started](../x-neighbours-getting-started/SKILL.md), and is written by [x-neighbours-core](../../x-neighbours/skills/x-neighbours-core/SKILL.md) mode G (only the core skill writes core data, DATA-01).

**When.** During initialization, when `/workspace/x-neighbours-data/<x-username>/x-neighbours/data/x-neighbours.yaml` (`<x-username>` lowercase) does not exist yet, or exists with an empty `spec.neighbours`, and the Orientation log has no `import-v3` step yet. Never when the list already has people (never overwrite or merge into an owner's v4 list), and never after a manual reset the owner explicitly asked for.

**Where to look, in this order** (read only):

1. `/workspace/good_neighbours_backup_*.json`: the v3 Good Neighbours backups. When there are several, use the newest by the date in the file name (`good_neighbours_backup_20261202.json` is newer than `good_neighbours_backup_20261124.json`), then by modification time.
2. The v3 bot store: `/cursor/stores/user/x-neighbours/good_neighbours.json`, and `/cursor/stores/*/x-neighbours/good_neighbours.json` (the v3 README's `stores/<store-id>/x-neighbours/good_neighbours.json`).
3. Legacy v3 bot folders, if present: `good_neighbours.json` in `/workspace/x-neighbours/data/`, `/workspace/x-neighbours-data/`, `/home/box/x-neighbours/data/` or another legacy x-neighbours folder.

Use the first source that exists and holds at least one person. A missing, unreadable or empty file is skipped and the next source is tried. No X call is made.

**The v3 file shape** (checked on `/workspace/good_neighbours_backup_20261202.json`, 42 people, and on the store copy):

```json
{
  "version": 1,
  "neighbours": [
    { "id": "1457011887653081092", "username": "flightmediic", "name": "FSDMedic", "added": "2026-11-06" }
  ]
}
```

**Mapping to v4.** Write `/workspace/x-neighbours-data/<x-username>/x-neighbours/data/x-neighbours.yaml` as a valid `XNeighbours` resource (only `apiVersion`, `kind`, `metadata`, `spec`; labels as in [x-neighbours/schema.md](../../x-neighbours/schema.md)), keeping the v3 order:

- `id` → `neighbours[].id` (quoted string)
- `username` → `neighbours[].username` (without a leading `@`)
- `name` → `neighbours[].name` (optional display name; leave it out when the v3 entry has none)
- `added` → `neighbours[].addedDate` (quoted `yyyy-mm-dd`; if missing, the import day)
- skip an entry without an `id` or `username`, and a repeated `id` after its first entry
- labels: `neighbours/x-username` and `neighbours/x-user-id` of the connected owner, `neighbours/start-time` and `neighbours/time` = now, `neighbours/timezone: "America_Toronto"`

```yaml
apiVersion: neighbours.sky/v1
kind: XNeighbours
metadata:
  name: x-neighbours
  labels:
    neighbours/x-username: "SkyXFunNext"
    neighbours/x-user-id: "42653859"
    neighbours/start-time: "2026-12-12-23-40-00"
    neighbours/time: "2026-12-12-23-40-00"
    neighbours/timezone: "America_Toronto"
spec:
  # Hand-picked by the owner for special tracking. Imported from the v3 backup.
  neighbours:
    - id: "1457011887653081092"
      username: flightmediic
      name: "FSDMedic"
      addedDate: "2026-11-06"
```

**Afterwards.** The v3 files stay exactly as they are, as a read-only backup: never move, edit or delete them. Record the step `import-v3` (`done`) in the Orientation log, and tell the owner in one short chat line, for example "Imported 42 Good Neighbours from your v3 backup." If no v3 data is found, skip silently and record nothing, so a later start can try again.

## Rules
- Only the owner's bot runs this. It never runs on a file it did not create.
- Take a copy of a folder's `data/` (outside the folder) before the first real migration.
- Read-only on X. A migration makes no X call.
- The legacy import never changes, moves or deletes the v3 files, and never overwrites a v4 list that already has people.
