---
name: x-neighbours-ghost
description: "Use when the owner opens Ghost Neighbours from the More… card, or asks who they follow that does not follow back, who ghosted their follow, or for accounts that followed them only to get a follow back and then left (follow churn). Runs immediately with no confirmation or Skill Init gate. Reads the owner's live following list (most recently followed first), keeps the accounts that do not follow back, takes the latest 10, and shows them on its own Page in Portal's clean style (no avatars, Display Name (@handle) links) with a one-line context each. Never unfollows anyone: the owner does that on X, and the next run shows the next latest 10. Read-only on X."
---

# Ghost Neighbours (people you follow who don't follow back)

Looks at the **latest 10 accounts the owner follows who do not follow back**, most recently followed first. Some of them are big creators or brands that never follow anyone back, and that is fine. Some are the sneaky ones X calls **follow churn**: an account follows you, you follow back, and then it quietly unfollows. These are the **ghost neighbours**. The Page gives the owner enough context to tell the two apart at a glance. Fields: [schema.md](../../schema.md).

**Run immediately.** When the owner picks Ghost Neighbours, run it right away. Never put a confirmation, approval or settings question in front of it, and never show the Skill Init card first.

**Read-only on X: never post, reply, like, repost, follow, unfollow, mute, block, DM, or sign in to x.com.** Load `x-api-mcp-guide` before the first X call. The bot never unfollows anyone; the owner opens a profile link and unfollows on X if they want to.

**Why the latest 10 every time.** The live following list drops anyone the owner unfollows, so the next run automatically shows the **next** latest 10 who do not follow back. There is no skip list, no "reviewed before" memory and nothing for the owner to manage.

**Page.** Ghost Neighbours shows its result on its own Page (Canvas), in the **same clean style as Portal and Follower Audit** ([features/README.md](../../../README.md#one-page-per-function)):
- **No avatars and no profile pictures.**
- Each person is a clean clickable link `Display Name (@handle) ↗` (for example `FSDMedic (@flightmediic) ↗`) opening `https://x.com/<username>`, or `@handle ↗` when no display name is known. The id is kept in the YAML log only.
- Under each link, one short context line from data the same call already returned (no extra X call): `12.3K followers · follows 480`, then a hint when one applies (see **Context line**), then the bio cut to about 80 characters when there is one.
- Most recently followed first, so the newest follow is on top. No numbers, no scores, no table.
- A short footer: "I never unfollow anyone. Tap a name to open the profile on X and unfollow there if you like; run Ghost Neighbours again and the next latest 10 appear."
- The Page stays clean, with no back-link or navigation hint.
- When nothing is found: a warm one-line Page, "Everyone you follow follows you back — no ghosts on the block!"

**After the function.** When it finishes, send the 1–2 line summary in chat with the Page link **right at the start** of the line (for example `"Open [Ghost Neighbours](<url>) — the latest 10 accounts you follow who don't follow back; unfollow any on X and I'll show the next 10 next time"`), without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu ([features/README.md](../../../README.md#after-every-function)).

## Context line

Built from `public_metrics` and `description` in the same response (built-in thresholds, not settings; a hint is a nudge, never a verdict, and no insults):
- **Big account** (followers at least 10,000 and more followers than following): "Big account, so not following back is normal."
- **Possible follow churn** (followers under 5,000 and following more than 3 times its followers): "Follows far more people than follow it, a common follow churn pattern."
- Otherwise: counts only, no hint.
- Verified accounts say "Verified" before the counts. Protected accounts say "Protected" (they may not have been able to follow back).

## Flow

How the latest 10 are found and why the next run shows new ones.

```mermaid
flowchart TD
    ask([Owner picks Ghost Neighbours<br/>from More…]) --> following[Read the live following list,<br/>newest follow first, with connection status,<br/>100 a page, read-only]
    following --> keep{Does the account<br/>follow the owner back?}
    keep -->|yes| next[Skip it]
    keep -->|no| ghost[Keep it as a ghost neighbour]
    next --> more{10 ghosts found,<br/>or list ended?}
    ghost --> more
    more -->|no| following
    more -->|yes| context[Context line from the same response:<br/>counts, big account or churn hint, short bio]
    context --> page[Page, Portal style, no avatars:<br/>Display Name linked to the profile,<br/>footer: I never unfollow anyone]
    page --> chat["Chat: Open [Ghost Neighbours](url) first,<br/>then 1-2 line summary"]
    page --> log[(Write GhostRequest:<br/>id, username, name)]
    chat --> menu{{Home menu card at the bottom}}
    page --> owner[Owner unfollows on X, or keeps them]
    owner -.->|next run| following
```

## Reads and writes
- **Reads (X, live):** the owner's following list with `get_users_me_following` (`max_results` 100, `user.fields=id,username,name,description,public_metrics,connection_status,protected,verified`). X returns the newest follows first, and `connection_status` tells which accounts follow the owner back (`followed_by`). Nothing is requested for avatars.
- **Reads (files):** only the parent and request files of this folder; the settings and the stored `XFollowers` are not needed. When `connection_status` is missing from the response, the fallback below reads the freshly synced `XFollowers`.
- **Writes:** `data/ghost-request-<time>.yaml` and the parent `data/neighbours-ghost.yaml`. Never core files.
- Format rules: [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md). Core files belong to [x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md).

## Parent and request files
- **Parent** `data/neighbours-ghost.yaml`, kind `XNeighboursGhost`: look it up by `neighbours/x-username`; create it if missing with labels `neighbours/x-username`, `neighbours/start-time` and an empty `spec.ghostRequests`.
- **Request** `data/ghost-request-<yyyy-mm-dd-hh-mm-ss>.yaml`, kind `GhostRequest`. Labels: `neighbours/count`, `neighbours/time`.
- **Order of writes:** the request first, then its name in the parent. Never overwrite a request file.

## Steps
1. **Start right away.** No confirmation, no Skill Init card and no settings question before the run.
2. **Parent.** Look up or create it.
3. **Page the following list.** `get_users_me_following` with `max_results` 100 and the `user.fields` above, newest follow first. Keep each account that is **not** `followed_by`. Stop as soon as 10 are kept; otherwise follow `next_token` and read the next page, up to about 1,000 accounts scanned (about 10 reads) so a run stays cheap. If the cap ends the run first, show what was found and say the rest were not checked.
4. **Fallback.** If the accounts come back with no `connection_status` at all, ask the core skill for a followers sync (mode E), then keep following-list accounts (in the live newest-first order) whose id is not in `followers` without a `leftDate`. Say nothing about this to the owner unless it changes the result.
5. **Context.** Build each account's context line from the same response (see above). No extra X call.
6. **Page.** Build the Page as described above: the kept accounts, newest follow first, each as `Display Name (@handle) ↗` with its context line, then the footer.
7. **Chat.** The Page link first, then one or two lines (`"Open [Ghost Neighbours](<url>) — the latest 10 accounts you follow who don't follow back"`) and a reminder that unfollowing is up to the owner and the next run shows the next 10. Then right away the menu card at the bottom (step 9). While the list is read, any status line is one short plain sentence, for example "Looking through who you follow…" (GB-07).
8. **Write** the request with the accounts shown: `spec.accounts` with each `id`, `username` and the optional `name`; `neighbours/count` is how many. Append the name to `spec.ghostRequests`. Nothing found: write nothing.
9. **Menu at the bottom.** When the function is done and its chat summary and Page link are sent, without ending the turn, immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu.

## Rules
- Run immediately when picked: no pre-run confirmation and no Skill Init gate.
- Strictly read-only on X. Never unfollow, follow, mute or block anyone; the owner does it on X.
- Always the latest 10 by most recent follow; never keep a skip list or hide an account shown before.
- Match on ids; usernames are display only.
- No avatars or profile pictures on the Page.
- Save only `id`, `username` and the optional `name`; never counts, bios, hints or post text.
- Never write core files; a followers sync is asked of the core skill.
- Review and refine ([rules/best-practices.md](../../../../rules/best-practices.md)): the bot suggests, the owner decides. The hint is a nudge with a plain reason, never a bare verdict.
- The bot **always** ends every function run and every reply by showing the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat. Never finish a turn without the function menu card.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).

