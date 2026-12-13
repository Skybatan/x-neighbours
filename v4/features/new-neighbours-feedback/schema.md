# new-neighbours-feedback schema

Format conventions are in [yaml-resource-storage](../../skills/yaml-resource-storage/SKILL.md). `apiVersion: neighbours.sky/v1`. Times are `yyyy-mm-dd-hh-mm-ss`, America/Toronto. Written by the [x-neighbours-feedback](skills/x-neighbours-feedback/SKILL.md) skill (display name: **Feedback**).

Feedback lets the owner share a feature idea, a bug report or general feedback about X Neighbours. The bot drafts a GitHub issue for [Skybatan/x-neighbours](https://github.com/Skybatan/x-neighbours), shows it for confirmation, and after the owner's yes submits it (or gives a pre-filled New Issue link when GitHub is not connected). This folder keeps only a log of each feedback run: the type, the status, and the issue link. The issue text itself lives on GitHub, not here.

The live files are in the owner's data folder, `/workspace/x-neighbours-data/<x-username>/features/new-neighbours-feedback/data/` (rule DATA-07 in [rules/data.md](../../rules/data.md)). The `data/` folder next to this page is sample data.

## XNeighboursFeedback (parent)

- **File name:** `neighbours-feedback.yaml` (`metadata.name: neighbours-feedback`). **Cardinality:** one per X user, created on the first run.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/x-username` | string | X username of the owner |
| `neighbours/start-time` | time | when the parent was created |

| spec field | Type | Meaning |
| --- | --- | --- |
| `feedbackRequests` | list of strings | names of every `FeedbackRequest` |

## FeedbackRequest

- **File name:** `feedback-request-<yyyy-mm-dd-hh-mm-ss>.yaml`; `metadata.name` equals the file name without `.yaml`. **Cardinality:** many; one per feedback run that the owner confirmed.

| Label | Format | Meaning |
| --- | --- | --- |
| `neighbours/type` | string | `feature-idea`, `bug-report` or `general` |
| `neighbours/status` | string | `submitted` (the issue was created on GitHub) or `draft-link` (GitHub was not connected; the owner got a pre-filled New Issue link) |
| `neighbours/time` | time | when the run finished; equals the time in the name |

| spec field | Type | Meaning |
| --- | --- | --- |
| `title` | string | the issue title, as confirmed by the owner |
| `issueUrl` | string | the live GitHub issue link, when `status` is `submitted` |
| `draftIssueUrl` | string | the pre-filled GitHub New Issue link, when `status` is `draft-link` |

Not stored: the issue body, private data, tokens, and other people's private details. A run the owner cancels or leaves with **Back to Main Menu** writes nothing.

## Open questions

- Whether a `draft-link` run should later be checked for a real issue number.
