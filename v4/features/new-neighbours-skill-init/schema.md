# new-neighbours-skill-init schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-skill-init](skills/x-neighbours-skill-init/SKILL.md) skill (display name: **Skill Init**).

Skill Init reads the owner's X profile and recent original posts when the bot starts (inside [Orientation](../new-neighbours-orientation/schema.md), offered by [Update](../new-neighbours-update/schema.md), or when the owner asks to refresh) and tailors every function to the owner by suggesting settings, especially the Find Following criteria. The accepted values are written to the core settings file by [x-neighbours-core](../../x-neighbours/skills/x-neighbours-core/SKILL.md) (mode D). This folder keeps only a log of each run: **which settings fields changed**, never the analysis (topics, tone, ratios, scores) and never the values themselves (they live in settings).

## XNeighboursSkillInit (parent)

- **File name:** `neighbours-skill-init.yaml` (`metadata.name: neighbours-skill-init`). **Cardinality:** one per X user, created on the first run.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created |

| spec field | Type | Meaning |
| --- | --- | --- |
| `skillInitRequests` | list of strings | names of every `SkillInitRequest` |

## SkillInitRequest

- **File name:** `skill-init-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many; one per run (first start, and each refresh).

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/trigger` | string | `orientation` (first start), `update` (offered to an existing owner) or `owner` (the owner asked to refresh) |
| `neighbours/post-count` | string number | how many of the owner's original posts were read |
| `neighbours/result` | string | `accepted` (all suggestions saved), `edited` (saved after the owner changed some) or `declined` (nothing saved) |
| `neighbours/time` | time | when the run finished; equals the time in the name |

| spec field | Type | Meaning |
| --- | --- | --- |
| `fields` | list of strings | the settings fields this run changed, as paths (for example `candidate.keyword`, `features[portal].count`); empty when declined |

Not stored: the profile, the posts, topics, tone, audience, ratios, posting times, scores and the suggested values (the saved values are in the settings file).

## Open questions

- Whether a refresh should run on its own when the owner's bio changes (today only on request).
- Which fields count as "tailored by Skill Init" may grow as more functions read settings.
