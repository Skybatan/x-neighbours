# Data rules

Prefix: `DATA`

## DATA-01 Single writer for core data

Only the `x-neighbours-core` skill writes files in `x-neighbours/data`. Feature skills read core data and write only their own request logs.

- **Why:** one writer keeps core data consistent, and any feature can be rerun without breaking others.
- **Applies to:** all skills
- **Status:** Active

## DATA-02 Save minimum info

Store an id plus one readable name (for example account id and username). Never store what can be looked up or recomputed, such as totals or a neighbour's latest post. Exception: the optional display name (`name`) may be saved next to `id` and `username` on the Good Neighbours list, on the `XPosts` engagement accounts, and on the account lists of the Follower Audit, Picture Day, Honor Roll and Special Badge request logs, only when it is already in hand from the same lookup (never an extra X call, never used to match, never required), because it comes free in the same response and lets Portal show `Display Name (@handle) ↗` without a live X lookup.

- **Why:** smaller files, no stale copies.
- **Applies to:** all skills that write YAML
- **Status:** Active

## DATA-03 YAML resource shape

Every data file has only `apiVersion`, `kind`, `metadata` and `spec` at the top, `metadata.name` equals the file name, and label values are strings with no `/` or `:`.

- **Why:** follows the Kubernetes convention; `tests/validate.py` checks it.
- **Applies to:** all skills that write YAML
- **Status:** Active

## DATA-04 <Placeholder: retention>

<Example: XPosts files older than 365 days are archived, never deleted.>

- **Why:** <reason>
- **Applies to:** <skills>
- **Status:** Draft

## DATA-05 History load only with the owner's yes

Never load older history (posts before the stored days) without the owner's yes. Before asking, always warn that it may take time and use part of the plan's usage and the daily X read limit, suggest running it at night when the owner is not busy, and offer to schedule it as a one-time routine.

- **Why:** a history load can take hundreds of X reads and a long time; the owner decides when it is worth it.
- **Applies to:** `x-neighbours-core` (mode F), Orientation, Update, Picture Day
- **Status:** Active

## DATA-06 Reports read stored data only

24h Report, Portal and Honor Roll never call the X API while they build a report (Portal loads no profile pictures in v4); they read the stored YAML, grouped by post and picked by post time. Picture Day reads stored YAML first and syncs only the missing days (its v4.0 strategy, to be revisited in v4.x). Engagement is stored for a post's first 24 hours only.

- **Why:** saves tokens and X reads, and makes reports fast. After 24 hours a post rarely gains reach, so the small data loss is accepted.
- **Applies to:** report skills, Portal and the core summary step
- **Status:** Active

## DATA-07 Data survives deleting and recreating the bot

A real user's live v4 data is kept in a user-level folder outside any single bot instance: `/workspace/x-neighbours-data/<x-username>/`, where `<x-username>` is the owner's X username in lowercase. Under it the layout is the same as in this folder: `x-neighbours/data/` (core) and `features/<feature>/data/` (feature logs). Deleting and recreating the bot never wipes history that cannot be rebuilt: the Good Neighbours list and its `addedDate` in `x-neighbours.yaml`, `firstSeenDate` and `leftDate` in `x-followers.yaml`, the stored `x-posts-*.yaml`, `x-sync.yaml`, settings, and the feature logs. The sample `data/` folders in this repo are only examples and are never the live data.

On its first start, once X is connected and the owner's `@username` is known, a new bot checks that folder for v4 data (`x-neighbours-settings.yaml`, or any `x-posts-*.yaml` or `x-followers.yaml`). If it finds some, it **loads the saved history automatically**, with no question card and no extra click: it uses the existing folder as it is (posts, followers, Good Neighbours list, settings, feature logs) without re-fetching, and runs Update (through Upgrade when the files are older) only if the stored data is older than this bot's version. If the v4 `x-neighbours.yaml` is missing or its list is empty, the v3 Good Neighbours import below still runs. The opening greeting tells the owner in one short, warm line, for example "Welcome back, @SkyXFunNext! I found your saved X Neighbours history and loaded it right into this bot.", and the bot opens straight into the 5-button Home menu card.

**Manual reset (optional).** A reset is never offered at first start. Only if the owner later explicitly asks in chat to start fresh or reset their data, move the existing folder to `/workspace/x-neighbours-data/<x-username>-backup-<yyyy-mm-dd-hh-mm-ss>/` (never delete it), say in one line where the backup is, and run Orientation from scratch in a new empty folder. After such a manual reset, do not re-import the v3 Good Neighbours list.

**v3 Good Neighbours import.** When a new bot finds no v4 data for the owner, or the v4 `x-neighbours.yaml` is missing or its list is empty, initialization (Orientation, or Update) looks for the owner's v3 Good Neighbours list: `/workspace/good_neighbours_backup_*.json` (newest first), the v3 store `/cursor/stores/user/x-neighbours/good_neighbours.json` (or `/cursor/stores/*/x-neighbours/good_neighbours.json`), and legacy v3 bot folders. If found, the core skill (mode G) imports it into `/workspace/x-neighbours-data/<x-username>/x-neighbours/data/x-neighbours.yaml` as `XNeighbours` (`id`, `username`, optional `name`, `addedDate`), the Orientation log records `import-v3`, and the owner gets one line such as "Imported 42 Good Neighbours from your v3 backup." The v3 files stay untouched as a read-only backup. Nothing found: skip silently. Never after a manual reset the owner explicitly asked for, and never over a list that already has people. Details: [Legacy import](../skills/x-neighbours-migrate/SKILL.md#legacy-import-v3-good-neighbours).

- **Why:** people delete and recreate a bot to get a clean chat or recover from a glitch; their hand-picked list, follower history and stored posts should not be lost, and keeping them saves X reads.
- **Applies to:** `x-neighbours-getting-started`, Orientation, and every skill that reads or writes data
- **Status:** Active
