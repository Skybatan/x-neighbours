# new-neighbours-update schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-update](skills/x-neighbours-update/SKILL.md) skill: the quick release note (then the Home menu) for **existing owners** on a newer version. New owners get [Orientation](../new-neighbours-orientation/schema.md). The technical migration is [Upgrade](../new-neighbours-upgrade/schema.md) (draft).

## XNeighboursUpdate

- **File name:** `neighbours-update.yaml` (`metadata.name: neighbours-update`). **Cardinality:** one per owner, created on the first Update run. It records which release notes the owner has seen, so each is shown once.

### Labels

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/x-user-id` | string | X user id of the owner |
| `neighbours/start-time` | time | when the file was created |
| `neighbours/time` | time | when a release note was last recorded |
| `neighbours/timezone` | string | `America_Toronto` |

### spec

| spec field | Type | Meaning |
| --- | --- | --- |
| `releaseNotes` | list | one entry per version whose release note was shown, oldest first |
| `releaseNotes[].version` | string | the bot version, without `v` (`4.0.0`) |
| `releaseNotes[].time` | time | when the note was shown |

Not stored: the note text (it is in the CHANGELOG), and the function the owner picked to try.

## Open questions

- Should a patch release (4.0.1) show a note, or only minor and major versions?
