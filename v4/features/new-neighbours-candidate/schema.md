# new-neighbours-candidate schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). This page lists the kinds in `data/` (and `test-data/`, same shapes), matching the samples. `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-keyword-neighbour-finder](skills/x-keyword-neighbour-finder/SKILL.md) skill. Flows: [workflow/data-flow.md](workflow/data-flow.md).

In v4 the finder returns 10 candidates a run and has **no follow-back check**: `CandidateFollowBackRequest` and the parent's `candidateFollowBackRequests` list were removed. Whether the owner followed a candidate, and whether it followed back, is tracked in the core [XFollowers](../../x-neighbours/schema.md) data.

## XNeighboursCandidate (parent)

- **File name:** `neighbours-candidate.yaml` (`metadata.name: neighbours-candidate`).
- **Cardinality:** one per X user, created when the feature is enabled or first used.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner this parent belongs to |
| `neighbours/start-time` | time | when the parent was created |

| spec field | Type | Meaning |
| --- | --- | --- |
| `candidateRequests` | list of strings | names of every `CandidateRequest` |

## CandidateRequest

- **File name:** `candidate-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`.
- **Cardinality:** many; one per finder run.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/keyword` | string | main search keyword, as written, lowercase (`tesla`, `fsd`) |
| `neighbours/count` | string number | how many accounts were shown (10 by default) |
| `neighbours/time` | time | when the run was written; equals the time in the name |
| `neighbours/stage` | `"alpha"`, optional | marks a bad or test run. **Absent by default** (a good run) |

| spec field | Type | Meaning |
| --- | --- | --- |
| `accounts` | list | suggested accounts, in rank order (the list order is the rank; there is no `rank` field) |
| `accounts[].id` | string | X user id |
| `accounts[].username` | string | X username |

Tiers, stance (fan, neutral, critic), scores, reasons and funnel counts stay in the chat.

## Open questions

- `neighbours/x-username` is on the parent only; request files carry no owner label.
- The `stage: "alpha"` request in `test-data/` (`candidate-request-2026-12-05-11-13-39`) and the test-data parent's different `start-time` are expected for test data.
- The old follow-back sample (`candidate-follow-back-request-2026-12-07-09-00-00`) was removed with the kind. An owner bot that has real follow-back files keeps them untouched; the [migrate](../../skills/x-neighbours-migrate/SKILL.md) skill lists them as retired.
