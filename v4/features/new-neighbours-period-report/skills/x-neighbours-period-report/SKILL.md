---
name: x-neighbours-period-report
description: "Use when the owner opens 24h Report from the Home menu, asks for a 24h Report, or the morning or night 24h Report routine runs: a 24-hour report on a Page with charts, showing a totals strip, then one stacked horizontal bar chart of the neighbours who engaged (one row per person, ranked across those posts), whose name labels link to each neighbour's X profile. No By Post section and no neighbours table. Reads stored YAML only, never the X API. Writes a PeriodReportRequest with the post ids."
---

# 24h Report

The **24h Report** shows how the owner's posts did in their first 24 hours, on a **Page with charts**: a totals strip, then one stacked horizontal bar chart of the neighbours who engaged, ranked across all those posts (one follower may like or reply to several). 24 hours is the window that matters on X: after a day a post rarely gains reach. Keeping it to 24 hours and to stored data saves tokens and makes the Page load fast; some late engagement may be missed, and that is accepted. Fields: [schema.md](../../schema.md).

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** This skill makes no X call at all.

## What changed in v4
- Only 24 hours (`neighbours/window: "day"`), by **post time**. No week or month 24h Report; for longer periods use Picture Day or Honor Roll.
- Shown on a **Page with charts** with one view only: the neighbours stacked horizontal bar chart. There is **no By Post section** (no per-post chart, post table or per-post accordions) and **no neighbours table**.
- **Removed:** the reminder about replies the owner has not answered.
- **1-hour YAML cache (rule [DATA-08](../../../../rules/data.md#data-08-1-hour-local-yaml-cache-for-24-hour-data)).** Before anything else, read `posts.lastSyncTime` in `x-sync.yaml`. If it is **less than 60 minutes old**, the report makes **0 X API calls** (no mode A catch-up, even if the conversation-start catch-up did not run) and reads the stored YAML. Only if `posts.lastSyncTime` is missing or 60 minutes old or older, or the owner explicitly asks to force-refresh (`"refresh"`, `"force sync"`, `"pull fresh from X"`), ask the core skill for **one** mode A catch-up sync first; it stamps `posts.lastSyncTime` = now, so every later 24-hour function within the hour reads local YAML. The report itself never calls X. Plain chat wording (rule GB-07): any status line in chat is **one short, plain sentence**. Using recent saved data (under 60 minutes): opening "Loading your recent saved data…", and/or the subtle note "Using recent saved data — say refresh for a fresh pull." Pulling fresh data from X (missing or 60 minutes old or older, or an explicit refresh): "Pulling fresh data from X…". Never mention "sync cache", "60-minute cache", "YAML", `x-sync`, "mode A", "API calls", or the exact time of an older sync in chat.
- Suggested twice a day: **morning** and **night** (`features[period-report].hours`, built-in 8:00 and 21:00 Toronto).

## The Page

Title **24h Report**, subtitle "Last 24 hours" with the window in Toronto time and "numbers as of <time>" when the data is stale. The Page stays clean, with no back-link or navigation hint.

**Totals strip.** Four chips: Likes, Replies, Reposts, Quotes, summed over the 24-hour posts.

**Neighbours chart** (right after the totals strip, with **no section heading**: do not write "By People", "By Post", "Section 1" or "Section 2" anywhere on the Page).
- Everyone who engaged with any of the 24-hour posts, **one row per person** across all posts, so a follower who liked three posts and replied to one counts once with "likes 3, replies 1".
- **Ranked** by total actions (likes + replies + reposts + quotes); ties by the settings weights score, then by number of posts engaged, then account id.
- **Rows:** the top `features[period-report].count` (built-in 20) neighbours, one stacked horizontal bar each, split into likes, replies, reposts and quotes. Longer lists fold after the top N.
- **Rendering:** draw the chart as clean interactive **HTML/CSS rows** (or inline SVG with `<a>` elements). **Never** use an unclickable `<canvas>` chart or a static image, because then the names cannot be clicked.
- **Legend** at the top of the chart: Likes, Replies, Reposts, Quotes, in the same four colours as the totals chips.
- **Name labels (left of each bar)** are clickable links straight to that neighbour's X profile: `<a href="https://x.com/<username>" target="_blank" rel="noopener noreferrer">Display Name (@handle)</a>` (for example `SkybatanX (@SkyXFunNext)`), or `@handle` when no display name is stored, just like Portal. The display name is the stored optional `name` of the account on the `XPosts` engagement entries (or on the Good Neighbours list entry with the same id); never call X for it.
- **Bars:** proportional coloured segments for the four types, and the neighbour's **total count at the right end** of the bar.
- **No table:** do not add the `# | Neighbour | Likes | Replies | Reposts | Quotes | Total` table (or any ranked table) under the chart; the chart already shows those counts.
- **Good Neighbours callout:** right below the chart, one short line: "Add or edit anytime via **More… → Good Neighbours**, or type `add @handle` / `remove @handle` in chat."
- **Optional details:** below the callout, a short list of expandable per-neighbour details may show which of the 24-hour posts each neighbour liked, replied to, reposted or quoted (post names link to `https://x.com/<owner>/status/<postId>`). Keep it folded and never turn it back into a table or a By Post section.

**In chat:** the Page link first, then one or two lines ("3 posts in the last 24 hours: 214 likes, 41 replies, 18 reposts, 6 quotes; top neighbour @maya_draw"). Then, right away, the menu card at the bottom (see After the report below).

## Flow

How one 24h Report is built from stored data, and where its data comes from.

```mermaid
flowchart TD
    trigger([Owner picks 24h Report on the<br/>Home menu, or the morning/night routine]) --> fresh{posts.lastSyncTime<br/>less than 60 min old?}
    fresh -->|yes, no explicit refresh| stored[(Use stored YAML:<br/>0 X API calls)]
    fresh -->|missing or 60 min or older| catchUp[[Core mode A:<br/>one catch-up sync, stamp now]]
    stored --> windowStep[Window: the 24 hours before now]
    catchUp --> windowStep
    windowStep --> read[(Read XPosts day files<br/>of posts made in the window)]
    read --> any{Any posts?}
    any -->|no| noPosts[Say: no posts in the last 24 hours]
    any -->|yes| neighbours[Neighbours: one row per account<br/>across all posts, ranked]
    neighbours --> page[Page: totals strip,<br/>neighbours stacked bar chart<br/>with linked name labels]
    page --> chat[Chat: 1-2 line summary + Page link]
    page --> log[(Write PeriodReportRequest:<br/>post ids only)]
    chat --> next[Offer: Portal<br/>to greet the people behind the numbers]
```

## Reads and writes
- **Reads:** core `../../x-neighbours/data/x-posts-<day>.yaml` (the day of `period-start` and the day of `period-end`), the settings in `../../x-neighbours/data/x-neighbours-settings.yaml` (`features[period-report]`: `hours`, `count`; `weights` for ties), and `x-sync.yaml` to know whether the saved data is recent (say it in chat only in the plain words of GB-07, never with a sync time).
- **Writes:** `data/period-report-request-<time>.yaml` and the parent `data/neighbours-period-report.yaml`.
- Core files are written only by [x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md). Format rules are in [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md).

## Parent and request files
- **Parent** `data/neighbours-period-report.yaml`, kind `XNeighboursPeriodReport`: look it up by `neighbours/x-username`. If it is missing, create it with labels `neighbours/x-username` and `neighbours/start-time` (now) and an empty `spec.periodReportRequests`.
- **Request** `data/period-report-request-<yyyy-mm-dd-hh-mm-ss>.yaml`, kind `PeriodReportRequest`. Labels: `neighbours/window` (`"day"`), `neighbours/slot`, `neighbours/period-start`, `neighbours/period-end`, `neighbours/count`, `neighbours/time`.
- **Order of writes:** the request first, then its name in the parent. Never overwrite a request file; a second run in the same second takes the next free second.

## Steps
1. **Parent.** Look up or create it.
2. **Window.** `period-end` = now; `period-start` = 24 hours earlier. `slot` = `morning` before noon at a suggested hour, `night` after 18:00, otherwise `other`.
3. **Freshness (1-hour cache, DATA-08).** Read `posts.lastSyncTime` from `x-sync.yaml` **before** any X call.
   - **Less than 60 minutes old** (and no explicit force-refresh from the owner): **do not call the X API and do not ask for a mode A catch-up sync**. Read the stored `XPosts` YAML directly, and add the subtle saved-data note to the chat summary (step 8).
   - **Missing, or 60 minutes old or older** (or the owner explicitly asked to `refresh`, `force sync` or `pull fresh from X`): ask the core skill for **one** mode A catch-up sync, which stamps `posts.lastSyncTime` = now, then continue from the stored YAML. If a status line is sent while it runs, say only "Pulling fresh data from X…". If that sync fails or hits a read limit, build the report from what is stored and say "numbers as of <time>" on the Page.
   - The report building itself never calls X.
4. **Posts.** Take every post whose `time` is inside the window, newest first. No post: say so in one line, write nothing, and name the menu functions that do not need new posts (Follower Audit, Find Following, Portal's Good Neighbours List).
5. **Totals.** Sum `likedAccounts`, `repliedAccounts`, `repostedAccounts` and `quotedAccounts` over the window's posts for the totals strip. Not stored.
6. **Neighbours.** Merge the four lists of every post by account id (skip the owner's id): per person, posts engaged and the four counts; total = their sum. Rank as above. Not stored.
7. **Page.** Build the Page: totals strip, then the neighbours stacked horizontal bar chart (HTML/CSS rows or SVG, legend on top, each name label a link to `https://x.com/<username>`, total at the right end of each bar), then the Good Neighbours callout right below the chart, then optional folded per-neighbour details. No By Post section, no "By People" heading, no neighbours table.
8. **Chat.** The Page link first, then one or two lines. When the data came from the cached YAML inside the 1-hour window (DATA-08), add a subtle note, "Using recent saved data — say refresh for a fresh pull." Keep every status line to one short, plain sentence (GB-07).
9. **Write** the request with `spec.posts[].postId` and `neighbours/count` = the number of posts, then append its name to `spec.periodReportRequests`.
10. **Suggest times** the first time the owner asks outside a routine: "Want this every morning at 8 and night at 21?" Create the routines only on a yes, through the `routines` skill.
11. **Menu at the bottom.** After the chat summary (and the time suggestion, when shown), without ending the turn, immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu ([features/README.md](../../../README.md#after-every-function)).

## Rules
- 24 hours only, by post time. One view: the neighbours stacked bar chart, with no section heading. Never show a By Post section, a "By People" title, or the `# | Neighbour` table.
- The chart is interactive HTML/CSS or SVG, never a `<canvas>` or image; every neighbour name label links to their X profile.
- Never remind the owner about unanswered replies.
- Never call X while building the report and never write core files. Never trigger a mode A sync when `posts.lastSyncTime` is less than 60 minutes old, unless the owner explicitly asks to force-refresh (DATA-08). Nothing is totalled or ranked in a file.
- The name of the feature is **24h Report**.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
