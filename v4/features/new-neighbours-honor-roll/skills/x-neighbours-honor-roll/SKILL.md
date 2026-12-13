---
name: x-neighbours-honor-roll
description: "Use when the owner wants a Honor Roll: a public thank-you to the most loyal or most engaged neighbours over a period, from the stored XPosts summary or from the Good Neighbours list. Encourages the owner to share it and drafts the X post for them to publish. Writes a HonorRollRequest."
---

# Honor Roll

Builds the **Honor Roll**: the neighbours who deserve public recognition for a period (a month by default). Its purpose is to **encourage the owner to share their good neighbours** on X, so the bot always offers a ready-to-post draft. The request file records who was honoured. Fields: [schema.md](../../schema.md).

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** The bot drafts the post and the owner publishes it. Load `x-api-mcp-guide` before the first X call.

**Page.** Opened from the **More…** card, this function shows its result on its own Page (the honoured neighbours with profile links, and the draft post) ([features/README.md](../../../README.md#one-page-per-function)). The Page stays clean, with no back-link or navigation hint.

**After the function.** When it finishes, send the 1–2 line summary and the Page link in chat without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu ([features/README.md](../../../README.md#after-every-function)).

## Flow

How the honourees are picked from stored data and turned into a post the owner can share.

```mermaid
flowchart TD
    ask([Owner asks, or the monthly<br/>routine runs]) --> gate{Good Neighbours<br/>List empty?}
    gate -->|yes| build[Ask the owner to build the list:<br/>More… → Good Neighbours, or add @handle]
    build --> menu{{Home menu card}}
    gate -->|no| source{neighbours/source}
    source -->|summary| summary[[Core mode C over the period]]
    source -->|manual| list[(Good Neighbours list)]
    summary --> previous[(Earlier HonorRollRequests:<br/>returning or new)]
    list --> previous
    previous --> draft[Draft the Honor Roll<br/>and an X post]
    draft --> share{Share it on X?}
    share -->|yes| card[Post draft card:<br/>the owner copies and posts]
    share -->|later| keep[Keep the draft in chat]
    card --> log[(Write HonorRollRequest)]
    keep --> log
    log -.-> badge[[Special Badge for one honouree]]
```

## Reads and writes
- **Reads:** core data through the source choice; no X call for the ranking. Live X only to confirm a handle.
- **Defaults:** `features[honor-roll]` in the settings (built-in `month`, 5 honourees, `summary`).
- **Writes:** `data/honor-roll-request-<time>.yaml` and the parent `data/neighbours-honor-roll.yaml`.
- Format rules: [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md). Core files belong to [x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md).

## Parent and request files
- **Parent** `data/neighbours-honor-roll.yaml`, kind `XNeighboursHonorRoll`: look it up by `neighbours/x-username`; create it if missing with labels `neighbours/x-username`, `neighbours/start-time` and an empty `spec.honorRollRequests`.
- **Request** `data/honor-roll-request-<yyyy-mm-dd-hh-mm-ss>.yaml`, kind `HonorRollRequest`. Labels: `neighbours/source`, `neighbours/count`, `neighbours/time`.
- **Order of writes:** the request first, then its name in the parent. Never overwrite a request file.

## Choosing the people: `neighbours/source`
- **`summary`**: the core summary step (mode C) for the period and `count`, from stored YAML only. For "most loyal", count the number of distinct posts an account engaged with before the raw totals.
- **`manual`**: the Good Neighbours list, ordered by engagement in the period (the summary step with `restrictTo`) or by `addedDate`; default `features[honor-roll].manualOrder`.
- Never invent people. If fewer come back, honour fewer and set `count` to the real number.

## Steps
1. **Parent.** Look up or create it.
   **Good Neighbours List check.** Read the owner's Good Neighbours List (`x-neighbours/data/x-neighbours.yaml`, kind `XNeighbours`). If it is **missing or empty**, stop here: **do not offer any other or fallback source** (not the 24h engagers, the summary, recent posts, or anything else). Warmly tell the owner that Honor Roll needs people on their Good Neighbours List first, so they should build their list first, and point them to the exact place to do it: **More… → Good Neighbours**, or typing `add @handle` in chat (for example "Honor Roll celebrates the people on your Good Neighbours List, and yours is empty right now. Let's build your list first: open **More… → Good Neighbours**, or just type `add @handle` here in chat, and then we'll make your Honor Roll."). Do not write a `HonorRollRequest`. Then, without ending the turn, immediately show the tappable 5-button Home menu card at the bottom of the chat (step 9).
2. **Period and count.** Default `features[honor-roll].window` and `.count`. **1-hour cache (rule [DATA-08](../../../../rules/data.md#data-08-1-hour-local-yaml-cache-for-24-hour-data)):** read `posts.lastSyncTime` in `x-sync.yaml`; if it is less than 60 minutes old and the owner did not explicitly ask to force-refresh, make no posts sync at all (0 X API calls for posts and engagement) and rank from the stored YAML. Only when it is missing or 60 minutes old or older may one mode A catch-up run first. When recent saved data was used inside the hour, the chat summary may add a subtle note, "Using recent saved data — say refresh for a fresh pull."; if a fresh pull from X runs first, any status line is only "Pulling fresh data from X…" (GB-07). If the period reaches before the stored days (`posts.storedFrom` in `x-sync.yaml`), say so and offer a history load (DATA-05) or a shorter period.
3. **Pick the people** by the source above.
4. **Previous rolls.** Read earlier `HonorRollRequest` files and mark who is returning and who is new.
5. **Encourage sharing.** Say in one line why sharing helps: a public thank-you makes neighbours feel seen and introduces them to each other.
6. **Draft the post** as a card: a title (Honor Roll and the period), the honourees in rank order with @handles and one factual line each, and a thank-you. Keep it inside one post (or a short thread when the owner wants more). No scores or like counts unless the owner asks. Offer a picture made with Picture Day, or a Special Badge for one honouree.
7. **The owner posts it.** The bot never posts. If the owner wants changes, redraft.
8. **Write** the request: `spec.accounts` in rank order, each `id` and `username`, plus `name` when the stored list or the sync already has it (no extra X call). Append the name to `spec.honorRollRequests`.
9. **Menu at the bottom.** When the function is done and its chat summary and Page link are sent, without ending the turn, immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu.

## Rules

- Only people from core data or the owner's list are honoured.
- If the Good Neighbours List is missing or empty, Honor Roll does not run and offers no fallback: it asks the owner to build their list first (pointing to **More… → Good Neighbours** or typing `add @handle` in chat) and shows the Home menu.
- Scores, counts, post text and drafts are not stored.
- The bot drafts; the owner posts. The name of the feature is **Honor Roll**.
- Never edit core data from here.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)). This includes period, count, sharing ("Share it on X?") and history-load question cards.
