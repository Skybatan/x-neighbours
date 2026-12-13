---
name: x-neighbours-picture-day
description: "Use when the owner wants a Picture Day: a picture of their closest neighbours in rings around the owner (the classic dark-navy picture with every avatar in a little house, drawn by the bundled scripts/render_picture_day.py), for a period the owner chooses (it can be longer than 24 hours), from the stored XPosts summary or from the Good Neighbours list. Uses stored YAML when it covers the period, otherwise syncs the missing days first. Writes a PictureDayRequest with ranked accounts."
---

# Picture Day

Builds the **Picture Day** picture: the owner in the middle and their neighbours in rings, the most engaged closest, in the classic circle-and-house style drawn by the bundled script [scripts/render_picture_day.py](../../scripts/render_picture_day.py). The request file records the ranked accounts. Fields: [schema.md](../../schema.md).

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** The bot makes the image and can draft a post for it; the owner posts it. Load `x-api-mcp-guide` before the first X call.

**Page.** Opened from the Home menu, this function shows its result on its own Page (the ring picture and the draft post) ([features/README.md](../../../README.md#one-page-per-function)). The Page stays clean, with no back-link or navigation hint.

**After the function.** When it finishes, send the 1–2 line summary and the Page link in chat without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat (unless the post-collage follow-up card of step 10 is shown first), with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu ([features/README.md](../../../README.md#after-every-function)).

## Flow

How the period is chosen, how missing data is filled, and how the picture is made. The data strategy is v4.0 and will be updated in v4.x.

```mermaid
flowchart TD
    ask([Owner asks for a Picture Day]) --> period[Ask the period:<br/>day, week, month or custom]
    period --> covered{Stored YAML covers<br/>the period? x-sync}
    covered -->|yes| summary[[Core mode C: rank people]]
    covered -->|recent days missing, and last sync<br/>missing or 60 min or older| syncNow[[Core mode A:<br/>catch-up sync]]
    covered -->|last sync less than<br/>60 min old: DATA-08| summary
    covered -->|older days missing| history{Owner agrees to<br/>a history load?}
    history -->|yes| modeF[[Core mode F:<br/>now or tonight]]
    history -->|no| shorter[Use the stored days only,<br/>say which are missing]
    syncNow --> summary
    modeF --> summary
    shorter --> summary
    summary --> picture[[Run scripts/render_picture_day.py:<br/>navy rings, avatars in houses]]
    picture --> log[(Write PictureDayRequest)]
    picture --> post[Draft a post;<br/>the owner posts it]
```

## Reads and writes
- **Reads:** core `XPosts` through the summary step, `x-sync.yaml` (which days are stored), the Good Neighbours list for `manual`, a same-window 24h Report (optional link), and profile pictures live from X (never stored). Runs `scripts/render_picture_day.py` (Python 3 and Pillow) to draw the picture into `<data-root>/reports/`.
- **Defaults:** `features[picture-day]` in the settings (built-in `week`, 10 accounts, 3 rings, `summary`).
- **Writes:** `data/picture-day-request-<time>.yaml` and the parent `data/neighbours-picture-day.yaml`.
- **Asks to write:** the core skill ([x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md)) for a catch-up sync or a history load, and for adding the pictured neighbours to the Good Neighbours list (mode B, step 7) when the owner taps **Add all to Good Neighbours**. Picture Day never writes `x-neighbours.yaml` itself. Format rules: [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md).

## Parent and request files
- **Parent** `data/neighbours-picture-day.yaml`, kind `XNeighboursPictureDay`: look it up by `neighbours/x-username`; create it if missing with labels `neighbours/x-username`, `neighbours/start-time` and an empty `spec.pictureDayRequests`.
- **Request** `data/picture-day-request-<yyyy-mm-dd-hh-mm-ss>.yaml`, kind `PictureDayRequest`. Labels: `neighbours/source`, `neighbours/window`, `neighbours/period-start`, `neighbours/period-end`, `neighbours/data`, `neighbours/rings`, `neighbours/count`, `neighbours/time`.
- **Order of writes:** the request first, then its name in the parent. Never overwrite a request file.

## Steps
1. **Parent.** Look up or create it.
2. **Ask the period.** Unlike the 24h Report, Picture Day can cover more than 24 hours: `day`, `week`, `month` or a custom start and end (default `features[picture-day].window`). `period-end` = now unless the owner gives one. Also confirm the source (`summary` or `manual`), count and rings, only when the owner wants to change the defaults.
   **Period picker card.** If the period (or source, count or rings) is asked with a `SendQuestion` card (for example Day, Week, Month, Custom), that card ends with **Back to Main Menu** as its last option; tapping it immediately shows the 5-button Home menu card. The same applies to a history-load prompt card (DATA-05).
3. **Check the stored data (v4.0 strategy).** Read `posts.storedFrom` and `posts.lastSyncTime` in `x-sync.yaml`.
   - **1-hour cache (rule [DATA-08](../../../../rules/data.md#data-08-1-hour-local-yaml-cache-for-24-hour-data)):** if `posts.lastSyncTime` is **less than 60 minutes old** and the owner did not explicitly ask to force-refresh, do **not** re-sync posts or engagement: skip mode A completely (0 X API calls for posts) and use the stored YAML (`neighbours/data: "stored"`), whatever the period.
   - The period is covered: use it (`neighbours/data: "stored"`).
   - Recent days are missing **and** `posts.lastSyncTime` is missing or 60 minutes old or older (or the owner explicitly asked to `refresh`, `force sync` or `pull fresh from X`): ask the core skill for a catch-up sync (mode A, which stamps `posts.lastSyncTime` = now), then continue (`"synced"`).
   - The one batched `get_users_by_ids` call in step 7 is only for live profile picture URLs when drawing the collage; it is not a posts sync.
   - Older days are missing (`period-start` is before `posts.storedFrom`): offer a history load as rule DATA-05 says: warn about time and usage, suggest tonight, and wait for a yes (`"history"` when it ran). If the owner says no or wants the picture now, use the stored days and say which days are missing.
   - This strategy will be updated in v4.x.
4. **Pick the people.** `summary`: the core summary step for the period. `manual`: the Good Neighbours list ordered by engagement in the period (the summary step with `restrictTo`) or by `addedDate`. Never invent people; if fewer come back, save fewer.
5. **Rings.** The renderer places the closest neighbours on the inner ring and chooses 1 to 3 rings from the number of neighbours (one ring up to 8, two up to 22, three beyond; `features[picture-day].rings` is the most it may use). A ring is not stored per account; it follows from `rank` and `neighbours/rings`.
6. **Optional 24h Report link.** For a `day` window, if a `PeriodReportRequest` with the same `period-start` and `period-end` exists in `../new-neighbours-period-report/data/`, save it as `spec.periodReport`.
7. **Make the picture with the bundled renderer.** Never draw it by hand or re-invent the style: run [scripts/render_picture_day.py](../../scripts/render_picture_day.py), which draws the classic Picture Day picture every time (Python 3 and Pillow; if Pillow is missing, run `python3 -m pip install --user pillow` once). **Never use the official X logo** anywhere.
   - **Look everyone up in one batch.** One `get_users_by_ids` call (up to 100 ids; `user.fields=username,name,profile_image_url`) for the owner and every pictured neighbour. Use the stored optional `name` where it is already known. Profile pictures are fetched live and never stored.
   - **Write the input file** `<data-root>/reports/picture-day-<yyyy-mm-dd-hh-mm-ss>.json` (a generated export, safe to delete, never listed in the YAML): `{"owner": {"username", "name", "avatar"}, "subtitle": "Top neighbours, <period>", "rings": <features[picture-day].rings>, "neighbours": [{"username", "name", "avatar"}, ...]}`, neighbours in rank order (closest first). `avatar` is the `profile_image_url`; `name` may be left out. The subtitle period reads like `last 24 hours`, `last 7 days`, `last 30 days` or `Dec 6 – Dec 13, 2026`.
   - **Run it:** `python3 scripts/render_picture_day.py --input <that json> --output <data-root>/reports/picture-day-<time>.png`. It prints `wrote <png> (rings=N, neighbours=K)`; use that `N` for `neighbours/rings`. Avatars download in parallel, and any avatar that fails to download becomes a clean initials circle, so one broken picture never stops the run. If Python or Pillow cannot run at all, say so in one line and offer to retry; never substitute another style.
   - **Review and refine.** After showing the picture, the owner can type a change ("5 neighbours", "use the month", "leave out @handle"). Apply it to the same input file (reuse the lookup; no extra X calls unless a new person is added) and run the renderer again, then show the new picture. The script writes the picture from scratch every time, so a redo is cheap.

   **Picture style (fixed, drawn by the script).** A **dark deep-navy radial background** (`#0d1438` in the middle fading to `#070a1c` in the corners); **1 to 3 thin concentric rings** in cool periwinkle blue (the script uses fewer rings when there are few neighbours: one ring up to 8, two up to 22, three beyond); the owner's round avatar in the centre and every neighbour's **round avatar tucked inside a peaked-roof house outline** (flat base, vertical walls, peaked roof with small overhanging eaves, no chimney and no door; a slightly thicker outline for the owner), **never a plain circle frame**. At the top, the title `@<owner>'s X Neighbours` in bold white and the subtitle `Top neighbours, <period>` in a muted light grey-blue. Under each neighbour's house: the **display name** (bold white, cleanly shortened with … when long) and the **@handle** (smaller, muted grey-blue); there are **no badges on the avatars**; rank only decides the position (closest first). The bottom-right corner carries a subtle muted creator credit, `X Neighbours · by <owner display name> (@<owner username>)` (`X Neighbours · by @<owner username>` when no display name is known).
8. **Show the result.** Put the picture and a short draft post the owner can use on the Page, and in chat give the 1–2 line summary with the Page link (the ranked names stay on the Page), plus a subtle note when the posts came from recent saved data inside the 1-hour window ("Using recent saved data — say refresh for a fresh pull."); if a fresh pull from X runs first, any status line is only "Pulling fresh data from X…" (GB-07). The owner posts it. The owner can ask for changes (step 7, Review and refine).
9. **Write** the request: `spec.accounts` in rank order, each `rank` (first field), `id`, `username` and, when already known from the step 7 lookup, `name`; `spec.periodReport` first when present. Append the name to `spec.pictureDayRequests`.
10. **Add all to Good Neighbours (post-collage follow-up).** After the collage image and the draft thank-you post are delivered (steps 8 and 9), read the owner's Good Neighbours List (`x-neighbours/data/x-neighbours.yaml`) and count how many of the pictured neighbours (the `spec.accounts` of this request, matched by account `id`) are **not yet** on it. This is a local read, with no X call.
    - **Some pictured neighbours are not on the list yet:** instead of the Home menu, show one post-collage follow-up `SendQuestion` card (`allowCustom: true`) with a single simple option **Add all to Good Neighbours**, for example **Add all to Good Neighbours** — Save everyone in this collage to your list (when none of them is on the list yet) or **Add all to Good Neighbours** — Save the <K> not on your list yet (when some already are), plus any existing Picture Day follow-up choice, and **Back to Main Menu** as the last option. There is no per-person picker and no partial selection: it is all or nothing.
    - **Every pictured neighbour is already on the list:** omit the add-all option. You may add one short line that everyone in the collage is already on the Good Neighbours list, then show the Home menu as in step 11.
    - **When the owner taps Add all to Good Neighbours:** ask the core skill (mode B, step 7) to bulk-add every pictured neighbour not already in `x-neighbours.yaml`: dedupe by account `id`, keep every existing entry and its original `addedDate`, set today's `addedDate` on the new entries, and store the `id`, `username` and optional `name` (display name) already gathered for Picture Day (the profile lookup of step 7, or the stored `name` on `XPosts` engagement accounts or the list), with **zero extra X API calls**. The core skill writes `x-neighbours.yaml` in the exact `XNeighbours` schema (`apiVersion`, `kind`, `metadata`, `spec` only; valid Kubernetes naming and metadata rules). Then confirm in one warm line how many neighbours were added, the new total count, and how many were already on the list if any, and add a short tip, for example "Added 8 neighbours to your Good Neighbours List (50 total, 2 were already on it). You can remove anyone anytime via **More… → Good Neighbours** or `remove @handle`." Then end with the tappable 5-button Home menu card.
11. **Menu at the bottom.** When the function is done and its chat summary and Page link are sent (and the follow-up of step 10 is finished or not offered), without ending the turn, immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu.

## Rules
- Every account in the circle has a `rank`.
- Do not store image paths, ring numbers per account, profile image URLs or scores. The `reports/` picture and its input JSON are generated exports, never listed in the YAML.
- A history load only with the owner's yes (DATA-05).
- Do not post. The name of the feature is **Picture Day**.
- **Add all to Good Neighbours** is one simple all-or-nothing option: no per-person picker. Someone added this way can be removed later in Good Neighbours (**More… → Good Neighbours → Remove someone**, or `remove @handle`).
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations, the post-collage follow-up) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
- Always draw the picture with `scripts/render_picture_day.py`: dark navy radial background, concentric rings, every avatar inside a house outline (never a plain circle), display name and @handle under each neighbour, no rank badges, and the bottom-right credit `X Neighbours · by <owner display name> (@<owner username>)`. Never the official X logo.
