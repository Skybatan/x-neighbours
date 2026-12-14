---
name: x-neighbours-core
description: "Use when the owner's X posts, their engagement or the owner's followers must be synced into the X Neighbours core data (x-posts day files, x-followers), for the daily sync and the catch-up when a conversation starts, for a history load the owner agreed to, when the owner adds or removes someone on the hand-picked Good Neighbours list, when the owner's settings are created or changed, or when any feature needs the summary step (top N accounts by engagement in a window). This skill is the only writer of x-neighbours/data."
---

# X Neighbours core

Core data is the state every feature depends on. The feature folders only keep logs of their own runs. Format rules (four top-level keys, labels, naming, quoting, minimum info) are in [yaml-resource-storage](../../../skills/yaml-resource-storage/SKILL.md); this skill does not repeat them. Field lists are in [schema.md](../../schema.md); the flows are in [data-flow.md](../../workflow/data-flow.md).

Load `x-api-mcp-guide` before the first X call. **X is read-only here**: never post, reply, like, repost, follow, DM, or sign in to x.com. Test runs are read-only too.

## Files

| Path | Kind | Access |
| --- | --- | --- |
| `data/x-posts-<yyyy-mm-dd>.yaml` | `XPosts` | read and write, this skill only (modes A and F) |
| `data/x-followers.yaml` | `XFollowers` | read and write, this skill only (mode E) |
| `data/x-sync.yaml` | `XSync` | read and write, this skill only (modes A, E, F) |
| `data/x-neighbours.yaml` | `XNeighbours` | read and write, this skill only; entries added or removed only on the owner's request (mode B) |
| `data/x-neighbours-settings.yaml` | `XNeighboursSettings` | read and write, this skill only (mode D); changed only on the owner's request |

Every feature and the bot-level skills may **read** these files, and ask this skill to write them. Features read their defaults from the settings file, never from their own text. Features call the summary step (mode C) rather than re-implementing it. No totals, scores or ranks are ever stored in core files.

**1-hour YAML cache (rule [DATA-08](../../../rules/data.md#data-08-1-hour-local-yaml-cache-for-24-hour-data)).** Before any X call that loads or refreshes 24-hour posts or engagement, read `posts.lastSyncTime` in `x-sync.yaml` first. If it is less than 60 minutes old and the owner did not explicitly ask to force-refresh, make **0 X API calls** and read the stored local YAML. Only the first call when it is missing or 60 minutes old or older runs mode A, which stamps `posts.lastSyncTime` = now. Plain chat wording (rule GB-07): any status line in chat is **one short, plain sentence**. Using recent saved data (under 60 minutes): opening "Loading your recent saved data…", and/or the subtle note "Using recent saved data — say refresh for a fresh pull." Pulling fresh data from X (missing or 60 minutes old or older, or an explicit refresh): "Pulling fresh data from X…". Never mention "sync cache", "60-minute cache", "YAML", `x-sync`, "mode A", "API calls", or the exact time of an older sync in chat.

**Reports never call X.** 24h Report, the Portal ranking, Picture Day and Honor Roll read stored YAML only. Portal as a whole makes no X call either: v4 skips profile pictures, and its display names come from the stored optional `name`. X is read by this skill's syncs, by Skill Init (the owner's profile and posts), and by the features that look at other people's profiles and posts (Audit, Candidates, Special Badge).

## When syncs run (sync habit)
- **One daily sync** at `sync.hour` (built-in 6:00 Toronto), as the `daily-sync` routine once the owner accepts it: mode E (when `sync.followers`), then mode A.
- **A catch-up when a conversation starts** (`sync.catchUpOnOpen`), under the 1-hour cache (DATA-08): read `posts.lastSyncTime` in `x-sync.yaml` first. If it is **less than 60 minutes old** and the owner did not explicitly ask to force-refresh, **skip mode A completely (0 X API calls)** and use the stored YAML. Only if it is missing or 60 minutes old or older, run mode A; if `followers.lastSyncTime` is older than 24 hours, run mode E. A routine run is a conversation, so the morning and night 24h Report runs catch up first.
- **Never hourly polling.** A history load (mode F) runs only after the owner says yes.

## Modes

### A. XPosts sync (posts and their first 24 hours)
1. **1-hour cache guard (DATA-08).** Before any X call, read `posts.lastSyncTime` in `x-sync.yaml`. **If `posts.lastSyncTime` is less than 60 minutes old and the owner did not explicitly ask to force-refresh (`"refresh"`, `"force sync"`, `"pull fresh from X"`), return immediately with 0 X API calls** and leave the stored YAML as it is. Continue only when `posts.lastSyncTime` is missing or 60 minutes old or older, or the owner explicitly asked to force-refresh. This guard applies to every caller of mode A: the conversation-start catch-up, 24h Report, Portal, Picture Day, Honor Roll, Orientation and getting-started.
2. Read the owner's id and username from the settings labels. No settings file: run mode D first. When the signed-in X account differs from the settings, stop and tell the owner. Only touch day files with the owner's `neighbours/x-username`.
3. **New posts.** Pull the owner's original posts since the newest stored post (or `sync.days` back, 7, when nothing is stored): `search_posts_all "from:<owner> -is:reply -is:retweet"`, `tweet.fields=created_at`. Page until `next_token` is absent.
4. Convert each `created_at` to America/Toronto. Open or create `data/x-posts-<yyyy-mm-dd>.yaml` for its Toronto day, with labels `neighbours/x-username` and `neighbours/date`. Add a post not yet listed (match on `id`) with `id`, `time` and `name` (the first 80 characters, trailing spaces trimmed, in double quotes; no rewriting).
5. **Which posts get engagement pulls (the 24-hour rule).** Every post younger than `sync.engagementHours` (24), plus every post that turned 24 hours old since `posts.lastSyncTime` (its one final pull). Older posts are not pulled again.
6. For each of those posts, pull with `expansions=author_id` and `user.fields=username,name` (the display name comes in the same response, no extra X call):
   - replies: `conversation_id:<id> is:reply -from:<owner>`, first-level replies only, with the reply's own `created_at` as `time`;
   - quotes: the `get_posts_quoted_posts` tool (paged with `pagination_token`); `quoted_post_id:` in search returns a 400 and is not used. Fallback: `url:"x.com/<owner>/status/<id>"`. Each quote's `created_at` is its `time`;
   - liking users: the X plugin's liking-users tool, paged with `next_token`;
   - reposted-by: `get_posts_reposted_by`.
7. Merge into `repliedAccounts`, `quotedAccounts`, `likedAccounts`, `repostedAccounts`. The key is **postId + account id**: an account already in that list for that post is skipped. Only `id`, `username`, the optional `name` (display name, when X returned it) and `time` for replied and quoted are saved. When an account already listed is seen again with a different `name`, refresh it. Leave out an empty list. An account that un-liked stays listed.
8. Set `neighbours/time` on every day file **touched**. Set `posts.lastSyncTime` to **now** in `x-sync.yaml`, right away when the sync finishes, so every 24-hour function in the next 60 minutes reads local YAML with 0 X API calls (create the file if missing, with `history.status: not-asked` and `posts.storedFrom` = the oldest day this sync covered).
9. Stay inside the X read limits (1,000 a day, 30 a minute, 25 results per search call). Stop and report partial progress past about 150 reads. Say how many posts and accounts were added.

### B. Good Neighbours list (XNeighbours)
1. **Add** only when the owner asks ("add @x to my list"), accepts people suggested by Orientation or Update, or taps **Add all to Good Neighbours** after a Picture Day. Resolve each handle from local YAML first: if the id and username (and optional `name`) are already known in the owner's local files (saved `XPosts` engagement accounts, `XFollowers`, an earlier Picture Day or other request log, or the list itself), use those and make **no X call**. Only when a handle's id is not known locally, look up that **specific** handle with `get_users_by_usernames`. Show id and username, then append `{id, username, name, addedDate: today}`, with `name` (the display name) when it is known. An id already listed is left alone (its original `addedDate` stays). Keep the `# Hand-picked by the owner` comment. Never fetch a recommendation feed to add people.
2. **Remove** only when the owner asks (`remove @handle`, `delete @handle`, `drop @handle`, a display name, typed in chat). Match the person **directly against `x-neighbours.yaml`** by username (case-insensitive, with or without `@`), by display name `name` (case-insensitive), or by id, and delete the matching entry by id. Removing makes **zero X API calls**. If nothing matches, say so and change nothing; if a display name matches more than one entry, ask which one.
3. Set `neighbours/time` after any change. If the file is missing, create it with labels `neighbours/x-username`, `neighbours/x-user-id`, `neighbours/start-time`, `neighbours/time`, `neighbours/timezone: "America_Toronto"` and an empty `spec.neighbours`.
4. Never add people automatically, and never store counts or ranks on the list.
5. **Import from v3 (mode G).** Only when asked by Orientation, Update or getting-started during initialization, and only when `x-neighbours.yaml` is missing or its `spec.neighbours` is empty: write the found v3 list here, one entry per person with `id`, `username`, `name` (when the v3 file has it) and `addedDate` (the v3 `added` date). Where to look, the order, and the mapping are in the [Legacy import](../../../skills/x-neighbours-migrate/SKILL.md#legacy-import-v3-good-neighbours) section of the migrate skill. Never overwrite a list that already has people, never change the v3 files, and make no X call.
6. **Good Neighbours Page (More… → Good Neighbours).** When the owner taps **Good Neighbours — View, add or remove your list** on the More… card, or asks to see their list:
   **Never call the X API to build a recommendation list** when opening or managing Good Neighbours. Opening it reads **only** the local `x-neighbours.yaml` (0 X API calls), and no recommendation list is offered. People the owner saw in a 24h Report are added by typing `add @handle`; people in a Picture Day collage are added with Picture Day's **Add all to Good Neighbours** button.
   1. **Read the list.** Read `x-neighbours/data/x-neighbours.yaml` in the owner's data folder (rule DATA-07). Do **not** post the names in chat: there is no wall of names and no Add/Remove question card any more. The list is shown on a Page.
   2. **Write the Page.** Before writing, load the Cursor-managed `canvas` skill and follow it. The Page is view only: no buttons, no input, no routine and no connector call. Use `WriteCanvas` with the Page title **Good Neighbours** and a short summary with the count, for example "42 good neighbours. Newest first." One section with one list, one row per person: `Display Name (@handle)` linking to `https://x.com/<username>` (or `@handle` when no `name` is stored), newest `addedDate` first (people added on the same day: the one added last in the file first), no avatars or profile pictures (same clean style as Portal). Under the list, one short line: "To add or remove someone, type `add @handle` or `remove @handle` in chat (one or more handles)." When the list is empty, the summary says "Your Good Neighbours List is empty right now." and the Page shows only that short line.
   3. **Remember the Page.** Save the Page's canvas id (the id the `WriteCanvas` result reports, not the URL) as `goodNeighboursPageId` in the settings file `x-neighbours/data/x-neighbours-settings.yaml` (mode D; only this one id, nothing else). If the id is already saved, rewrite that same Page in place with `WriteCanvas` and that `canvas_id`, so the link stays the same.
   4. **Chat.** One short plain line plus the Page link the `WriteCanvas` result returned, for example "Here are your Good Neighbours — open the Good Neighbours Page (its link). To add or remove someone, just type `add @handle` or `remove @handle`." (plain words only, rule GB-07), then immediately the tappable 5-button Home menu card at the bottom of the chat, as after every function.
7. **Typed add or remove.** When the owner types `add @handle`, `remove @handle`, `delete @handle` or `drop @handle` (one or more handles, or a display name), apply steps 1 to 3 above: adding looks up a specific handle on X only when its id is not already in local YAML; removing matches directly against `x-neighbours.yaml` with zero X API calls. Confirm in one line who changed (after a removal: who was removed) and the new count. If `goodNeighboursPageId` is saved in settings, rewrite that same Page in place (step 6.2) so it shows the new list, and add the Page link to the confirmation line. Always end with the tappable 5-button Home menu card at the bottom of the chat. Nothing is added or removed without the owner's request.
8. **Picture Day add all.** When the owner taps Picture Day's **Add all to Good Neighbours**, add every pictured neighbour whose id is not already in `x-neighbours.yaml`, using the `id`, `username` and optional `name` Picture Day already gathered (no X call), with `addedDate: today` on the new entries, keeping every existing entry and its original `addedDate`. Write the file with the `XNeighbours` schema (`apiVersion`, `kind`, `metadata`, `spec` only), set `neighbours/time`, and report how many were added, how many were already on the list, and the new total. If `goodNeighboursPageId` is saved in settings, rewrite that Page in place too.

### C. Summary step (called by features)
Input: window start and end (Toronto time), `count` N, optional `weights`, optional `restrictTo` (account ids). Output (returned to the caller, **not stored**): accounts in rank order, each with `id`, `username` and the four tallies.

1. Read the `x-posts-<day>` files whose posts were made in the window. The window is by **post time**: a post made in the window brings all its stored engagement (replies, quotes, likes, reposts). Because of the 24-hour rule, that engagement is the post's first day.
2. Tally per account id, skipping the owner's own id: `replies`, `quotes`, `likes`, `reposts`.
3. Score with the caller's `weights` if given, otherwise `spec.weights` from settings.
4. Sort by score (high first), then replies plus quotes, then account id ascending.
5. Apply `restrictTo` if given, then take the top N. Ranks are the 1-based positions.
6. Never call X here. A caller that wants fresher data first applies the 1-hour cache (DATA-08): when `posts.lastSyncTime` is less than 60 minutes old, it never asks for a mode A sync and uses what is stored. If the stored data does not cover the window, return what is stored and say which days are missing (`posts.storedFrom` in `x-sync.yaml`); the caller decides whether to offer a sync or a history load.

### D. Settings
1. **Create** when the file is missing, with the values the owner accepted in Skill Init (or the built-in defaults as placeholders until then). Labels: `neighbours/x-username` and `neighbours/x-user-id` from the signed-in X account, `neighbours/start-time` and `neighbours/time` (now), `neighbours/timezone: "America_Toronto"`.
2. **Change** only when the owner asks ("use keyword fsd", "show 30 on the portal", "report at 7 and 22"), or accepts [Skill Init](../../../features/new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) suggestions. Change that field, set `neighbours/time`, say what changed. Reject a value outside the schema.
3. **Add new fields** after an upgrade, when the [Update](../../../features/new-neighbours-update/skills/x-neighbours-update/SKILL.md) skill asks: only fields that are missing, with the value the owner accepted or the built-in default. Never change a value the owner set.
4. **Never** change settings because a feature run used something else: a one-off choice stays on that request's labels. Settings never hold counts, ranks, scores or lists of people.

### E. Followers sync (XFollowers)
1. Page the complete live followers and following lists with `get_users_me_followers` and `get_users_me_following` (`max_results` 1000, `user.fields=id,username`) until `next_token` is absent. A big page is truncated in the tool result: follow the full-text pointer and parse the whole page. About 1 read per 1,000 accounts per list.
2. For each list, match on id: a new id is appended with `id`, `username`, `firstSeenDate` (today, Toronto). A stored id missing from the live list gets `leftDate` (today) if it has none. A stored id with `leftDate` that is back loses its `leftDate`. Refresh a changed username. Never delete an entry.
3. Create the file on the first run with labels `neighbours/x-username`, `neighbours/x-user-id`, `neighbours/start-time`, `neighbours/time`. Set `neighbours/time` when something changed, and `followers.lastSyncTime` in `x-sync.yaml` always.
4. Say in one line how many new followers, unfollows, and new follow-backs (an id now in both lists with no `leftDate`). Follow-backs of earlier candidates show up here; there is no separate follow-back check.

### F. History load (only with the owner's yes)
Loads the owner's older posts (and their engagement) that the daily sync never saw. It can take many reads, so it follows rule DATA-05 in [rules/data.md](../../../rules/data.md).

1. **Ask first.** Say how far back (`history.days`, built-in 90 days, before `posts.storedFrom`), a rough read estimate (about 4 to 6 reads per post, plus the post search pages), that it **may take a while and use part of the plan's usage and the daily X read limit**, and that **night is best** (`history.hour`, built-in 2:00 Toronto), when the owner is not using X or the bot. Offer: **schedule it tonight** (a one-time `history-load` routine through the `routines` skill, suggested in [routines.yaml](../../../routines.yaml)), **run now**, or **not now**.
2. Record the answer in `x-sync.yaml`: `history.status` `scheduled`, `running` or `declined`; `history.days` and `history.approvedTime` on a yes. Never start without a yes, and never ask again in the same conversation after a no.
3. **Run:** walk back day by day from `posts.storedFrom`. Add each post as in mode A steps 4 and 7, with **one** engagement pull per post (replies, quotes, the first likers page, reposts). Update `history.loadedFrom` and `posts.storedFrom` after each finished day, so a stopped run resumes where it stopped.
4. Stop at about 400 reads per run, or at a read limit, with `history.status: partial`; the next scheduled run continues. At the end set `done` and report posts and accounts added.

## Rules
- Match on ids only; a username is display only and may be refreshed when seen again.
- Dedupe on postId + account id; the rule decides every merge.
- Day files use the post's Toronto day.
- Settings are read by everyone and written only here (mode D).
- Never edit a feature folder's files. Never delete day files or follower entries.
- Dates and times are America/Toronto; the label value for the zone is `America_Toronto`.
