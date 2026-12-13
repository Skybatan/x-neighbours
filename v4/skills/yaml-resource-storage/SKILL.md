---
name: yaml-resource-storage
description: "Use when a bot needs to store, read or update its own data (people, activity, settings, sync state) as human-readable files: the Kubernetes-style YAML resource convention (apiVersion, kind, metadata, spec only), following Kubernetes naming and metadata rules, saving only minimum info."
---

# YAML resource storage for bots

Bot data is stored as plain YAML files anyone can open in an editor; git-friendly and cloud-syncable. Each file is one *resource* shaped and named like a Kubernetes object, so anyone who knows Kubernetes can read it. Reports (Excel/CSV/pictures) are generated FROM these files and are never the source of truth.

## 1. The four-key rule (our only deviation from Kubernetes)
Every resource has exactly these top-level keys, nothing else:

```yaml
apiVersion: <group>/<version>
kind: <Kind>
metadata:
  ...
spec:
  ...   # ALL data lives here
```

- No `status`, `data`, `items` or any other top-level key. Kubernetes would put observed state in `status`; we put it in `spec` too, and document which spec fields the bot owns.
- `metadata` holds identity and lookup only. Business data always goes in `spec`.

## 2. Kubernetes rules we follow

### apiVersion
- Form `<group>/<version>`, e.g. `sky.neighbours.x/v1`. Group is a lowercase DNS-style domain we own.
- Versions follow Kubernetes maturity: `v1alpha1` (experimental, may break) -> `v1beta1` (mostly stable) -> `v1` (stable). Breaking changes need a new version plus a migration.

### kind
- PascalCase, singular noun: `User`, `Neighbour`, `ActivityLog`, `SyncState`.
- Folder for a kind is its lowercase plural: `neighbours/`, `activitylogs/` (or a documented short name like `activity/`).

### metadata.name
- Unique within its kind (and namespace, if used).
- DNS-1123 subdomain style: lowercase `a-z`, `0-9`, `-` and `.`; starts and ends with a letter or digit; max 253 chars (keep under 63 for readability). No spaces, no uppercase, no underscores: `Alice Chen-1` becomes `alice-chen-1`, `Sandra49z` becomes `sandra49z`, `zlatko_69` becomes `zlatko-69`.
- The file name is `<metadata.name>.yaml`.
- `name` is a human slug; the stable machine id (e.g. an X user id) lives in `spec` and in a label, and matching always uses the stable id.

### metadata.namespace (optional)
- Use when one data root holds several tenants or owners, e.g. `namespace: skyxfunnext`. Same naming rules as `name`, max 63. Folder layout then becomes `<namespace>/<kind-plural>/<name>.yaml`.

### metadata.labels
- For selecting and grouping. Keys are `[prefix/]name`: prefix is an optional DNS subdomain (<=253) such as `neighbours.sky.x/`; name is <=63 chars, `[a-zA-Z0-9]` at both ends with `-`, `_`, `.` allowed inside.
- Values are strings, <=63 chars, same character rules, may be empty. Always quote values that look like booleans or numbers: `"true"`, `"2026"`.
- Recommended common labels (Kubernetes style): `app.kubernetes.io/name`-like keys become ours, e.g. `neighbours.sky.x/tier: top-fan`, `neighbours.sky.x/good-neighbour: "true"`, `neighbours.sky.x/user-id: "1234567890"`.

### metadata.annotations
- For non-identifying notes that tools or people read but never select on: free text, long strings, links, `description`. Keys follow the label key rules; values are any string.
- Our `metadata.description` is allowed as a shortcut for an annotation; prefer `annotations` for anything longer than one line.

### Other optional metadata (system-set, never hand-edited)
- `uid`: a generated unique id (UUID).
- `creationTimestamp`: RFC 3339 UTC, e.g. `"2026-12-04T21:00:00Z"`.
- `generation`: integer bumped each time `spec` changes.
- `ownerReferences`: list of `{apiVersion, kind, name, uid}` when a resource belongs to another (e.g. an ActivityLog owned by a Profile). Deleting the owner means its owned resources can be cleaned up.

### spec fields
- camelCase keys (`displayName`, `lastActiveAt`), like the Kubernetes API.
- Timestamps: RFC 3339 strings, quoted. Use UTC `Z` for stored times; convert to local only in reports.
- Durations as strings like `"30d"`, `"15m"`; quantities as numbers.
- Enums: PascalCase string values (`status: Active`, `action: Like`).
- Outside-system IDs are quoted strings, never numbers.
- Lists of objects carry a `name` (or other unique key) so each entry can be found: `roles: [{kind: Role, name: admin-1}]`.
- References to other resources: `{kind: <Kind>, name: <name>}` (add `namespace` / `apiVersion` if needed), like Kubernetes object references.
- Optional fields are simply omitted, not written as `null`.
- Mark ownership in the kind's doc: **user-owned** fields (human edits; bot never overwrites) vs **bot-owned** fields (rewritten each sync).

## 3. YAML style
- 2-space indentation, never tabs. UTF-8, LF line endings, file ends with a newline.
- Key order: `apiVersion`, `kind`, `metadata`, `spec`; inside metadata: `name`, `namespace`, `labels`, `annotations`, then system fields.
- Quote strings that YAML could misread: `"yes"`, `"no"`, `"on"`, `"true"`, `"08"`, `"1e3"`, IDs, timestamps, versions like `"1.10"`.
- Block style for readability; flow style `{...}` only for short one-line entries such as log events.
- `---` separates documents only in multi-resource seed files; prefer one resource per file.
- Comments (`#`) are welcome for humans; code must not depend on them.

## Minimum info

Save only what a later run needs to do its job. A field that can be looked up again, recomputed, or that only mattered for a one-off chat reply does not belong in the YAML history. This is a standing rule ("Always save minimum info"), dated 5 December 2026, America/Toronto.

- Prefer a stable identifier (`userId` or `accounts[].id`) over a display value that can change. Keep the stable id plus **one** human-readable name (for example `username` as it was when the file was written) so a person can read the YAML. Drop display names, scores, metrics snapshots and any other field that can be looked up or derived again. Never match or name a file on the display value.
- Omit a field when it equals the default, equals another stored field, or is a zero or empty value that adds no information.
- List order can carry meaning (rank), so you do not need a separate `rank` field.
- A generated CSV or spreadsheet is an optional export for the chat or a person, not a record. The YAML should not point at it.
- Do not repeat what `metadata` already says. A date is `metadata.creationTimestamp`. A keyword, a status or a category is a label, not a `spec` field.
- When many records share one fact, store **one list** with the fact in labels, not one file per record. Example: `NeighbourCandidateRequest` has `spec.accounts` (id plus username), with `neighbours/keyword` and `neighbours/status` as labels. A related check is a separate kind (`NeighbourFollowBackRequest`). A label cannot hold a list, so one check that covers many candidate requests uses one label per reference (`candidate-request.neighbours/<name>: "true"`), which stays selectable with `-l`.
- Record a change of state as a **new dated resource** rather than a growing history inside the old one. The current state is the latest one. This needs no `history` field.
- Do not store commentary behind a change (why, source, a score). Keep the fact of it.
- If something truly has to be kept, put it in an annotation and write down why. Do not reach for `spec`.

When you add or change a kind, start from the fields a later skip-list, check or report actually reads, and drop the rest. Do not keep a display handle in `metadata.name` if a stable id or a date can be the name. DNS-1123 names must start with a letter, so use a scheme such as `<keyword>-<yyyymmdd>-<hhmmss>`. One request is one file; a retry of the exact same name is a no-op or is refused, and is never merged.

## 4. Layout on disk
```
<data-root>/
  README.md                  # kinds, field ownership, version
  <kind-plural>/<name>.yaml  # one file per entity resource
  activity/<yyyy-mm>.yaml    # high-volume events: ONE ActivityLog per period, events under spec.events
  state/<name>.yaml          # SyncState checkpoints
  reports/                   # generated outputs (xlsx/csv/png); safe to delete and rebuild
  raw/<yyyy-mm-dd>/          # optional raw API responses for rebuilds
```
- Keep the data root in persistent storage, not throwaway folders (avoid names like build, dist, out, .cache).
- Never one file per high-volume event: group events by period.

## 5. Writing safely
1. Read the existing file, merge into `spec`, preserve user-owned fields, bump `generation` if spec changed.
2. Write `<file>.tmp`, then rename over the original (atomic replace).
3. Activity logs are append-only; dedupe on a natural key (e.g. post id + user id + action) before appending.
4. Recompute derived numbers (totals) from logs; never hand-increment.
5. One writer per data root at a time (`.lock` file); the computer is shared.
6. Store the minimum (see Minimum info above). Keep the stable id plus one human-readable name. Do not write default params, derived zeros, extra display fields, or a path to an optional export.
7. Validate after writing: exactly four top-level keys, known apiVersion/kind, name passes DNS-1123 and matches the file name, labels pass label rules.

## 6. Reading and reporting
- Load with a safe YAML loader (Python `yaml.safe_load`). For heavy queries build a throwaway in-memory table (pandas/SQLite/DuckDB) and discard it.
- Select resources by labels, like `kubectl get -l key=value`.
- Generate human reports into `reports/` after each sync.

## 7. Moving to cloud storage later
The data root syncs as-is to Google Drive/OneDrive/a git repo. Keep file access behind one small storage helper (get/list/apply/delete by kind + name, kubectl-like) so switching backends touches only that helper. Cloud copy is backup/share; one writer.

## Example
```yaml
apiVersion: sky.neighbours.x/v1
kind: User
metadata:
  name: alice-chen-1
  labels:
    resource-category: User
    px/id: poc.b2e1d3e401-1
  annotations:
    description: Workspace admin, signs in with Google or Microsoft
  creationTimestamp: "2026-09-01T14:02:11Z"
spec:
  displayName: Alice Chen
  givenName: Alice
  familyName: Chen
  primaryEmail: alice@example.com
  primaryEmailVerified: true
  locale: en-CA
  timeZone: America/Toronto
  status: Active
  roles:
    - kind: Role
      name: admin-1
  createdAt: "2026-09-01T14:02:11Z"
  lastLoginAt: "2026-10-05T13:20:45Z"
```
