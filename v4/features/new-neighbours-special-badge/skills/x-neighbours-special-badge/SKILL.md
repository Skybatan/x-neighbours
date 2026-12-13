---
name: x-neighbours-special-badge
description: "Use when the owner wants a special badge for a neighbour (like the two badges made for Ari): looks up that neighbour's history with the owner in the stored data and the bot's earlier feature runs, makes one badge picture in the 'My Special X Neighbour' style of Lawrence's reference badge, drawn by the bundled scripts/render_special_badge.py (never the official X logo), and drafts an X post the owner can publish if they want. Writes a SpecialBadgeRequest."
---

# Special Badge

Makes **one badge picture** to celebrate a neighbour, on the owner's request: "make a badge for @ari, our first neighbour", "a 100-day badge for @x". It was inspired by the two special badges made by hand for Ari. The picture always uses the same "My Special X Neighbour" card style (see [The badge picture](#the-badge-picture)). The facts behind the badge come from the neighbour's history with the owner (stored data) or the bot's own history (earlier feature runs). Fields: [schema.md](../../schema.md).

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** The bot makes the picture and drafts the post; the owner posts it if they want. Load `x-api-mcp-guide` before the first X call (the handle lookup and the live profile picture).

**Page.** Opened from the **More…** card, this function shows its result on its own Page (the badge picture and the draft post) ([features/README.md](../../../README.md#one-page-per-function)). The Page stays clean, with no back-link or navigation hint.

**After the function.** When it finishes, send the 1–2 line summary and the Page link in chat without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu ([features/README.md](../../../README.md#after-every-function)).

## Flow

Where the badge's facts come from, and how the picture and post are made.

```mermaid
flowchart TD
    ask([Owner asks for a badge<br/>for a neighbour]) --> who[Resolve the @handle to an id]
    who --> history[(Neighbour history: XPosts engagement,<br/>XFollowers firstSeenDate,<br/>Good Neighbours addedDate)]
    who --> botHistory[(Bot history: Honor Roll, Picture Day,<br/>Portal, Candidate, Audit logs)]
    history --> facts[Pick 1 to 3 true facts<br/>and a badge title]
    botHistory --> facts
    facts --> confirm{Owner OK with<br/>title and facts?}
    confirm -->|edit| facts
    confirm -->|yes| picture[Run scripts/render_special_badge.py:<br/>"My Special X Neighbour" card, no X logo]
    picture --> post{Draft an X post?}
    post -->|yes| draft[Post draft card;<br/>the owner posts it]
    post -->|no| keep[Picture only]
    draft --> log[(Write SpecialBadgeRequest)]
    keep --> log
```

## Reads and writes
- **Reads (files):** core `XPosts`, `XFollowers`, the Good Neighbours list, and the request logs of [Honor Roll](../../../new-neighbours-honor-roll/skills/x-neighbours-honor-roll/SKILL.md), [Picture Day](../../../new-neighbours-picture-day/skills/x-neighbours-picture-day/SKILL.md), [Portal](../../../new-neighbours-portal/skills/x-neighbours-portal/SKILL.md), Find Following and Follower Audit.
- **Reads (X, live):** the neighbour's profile picture and display name (not stored).
- **Draws:** [scripts/render_special_badge.py](../../scripts/render_special_badge.py) (Python 3 and Pillow, fonts bundled in `scripts/fonts/`) draws the badge into `<data-root>/reports/` from an input JSON.
- **Writes:** `data/special-badge-request-<time>.yaml` and the parent `data/neighbours-special-badge.yaml`.
- Format rules: [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md). Core files belong to [x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md).

## Parent and request files
- **Parent** `data/neighbours-special-badge.yaml`, kind `XNeighboursSpecialBadge`: look it up by `neighbours/x-username`; create it if missing with labels `neighbours/x-username`, `neighbours/start-time` and an empty `spec.specialBadgeRequests`.
- **Request** `data/special-badge-request-<yyyy-mm-dd-hh-mm-ss>.yaml`, kind `SpecialBadgeRequest`. Labels: `neighbours/count`, `neighbours/time`. Spec: `badge`, `accounts`.
- **Order of writes:** the request first, then its name in the parent. Never overwrite a request file.

## Steps
1. **Parent.** Look up or create it.
2. **Who and why.** Take the neighbour (or a few) and the occasion from the owner's words. Resolve each @handle to an id (`get_users_by_usernames`). If the owner gives no occasion, suggest one from the history below.
3. **Neighbour history (stored).** For that id: the first and latest post they engaged with and how often (from `XPosts`), when they started following (`XFollowers` `firstSeenDate`), when the owner added them to the Good Neighbours list (`addedDate`).
4. **Bot history.** Earlier runs that featured them: honour rolls, picture days (rank), Portal pages, candidate lists (the bot suggested them), audits. Also earlier badges in this folder, so a badge is not repeated.
5. **Title and facts.** Propose a badge title (at most 40 characters) and 1 to 3 short, true facts ("Neighbour since Nov 2026", "First to reply to 12 posts"). Never invent a fact; say when the history is thin. Wait for the owner's OK or edits.
6. **Make one picture with the bundled renderer.** Never draw it by hand, never use `GenerateImage`, and never re-invent the style: run [scripts/render_special_badge.py](../../scripts/render_special_badge.py), which draws the "My Special X Neighbour" card every time (Python 3 and Pillow; if Pillow is missing, run `python3 -m pip install --user pillow` once). **Never use the official X logo.**
   - **Profile picture.** Take the neighbour's live `profile_image_url` from the lookup in step 2 (ask for `user.fields=profile_image_url` there, so no extra X call), or download it to a local file.
   - **Write the input file** `<data-root>/reports/special-badge-<yyyy-mm-dd-hh-mm-ss>.json` (a generated export, safe to delete, never listed in the YAML): `{"owner": {"username": "<owner>"}, "neighbour": {"username": "<handle>", "name": "<display name>", "avatar": "<profile_image_url or path>"}}`. Leave out `title` (the default is "My Special X Neighbour"); set it only if the owner asks for different title words.
   - **Run it:** `python3 scripts/render_special_badge.py --input <that json> --output <data-root>/reports/special-badge-<time>.png`. It prints `wrote <png>`. A missing or failed avatar becomes a clean initials circle; without a display name the @handle becomes the big line. If Python or Pillow cannot run at all, say so in one line and offer to retry; never substitute another style.
   - Show the picture in chat and on the Page, and offer changes (title words, name spelling, one redo). Any status line is one short plain sentence, for example "Drawing your badge…" (GB-07), never a command or file path.

## The badge picture

The style of Lawrence's reference badge ([post 2125417442251817207](https://x.com/SkyXFunNext/status/2125417442251817207/photo/1)), drawn by the renderer so every run matches:

- **Canvas:** square, 1080×1080. Warm parchment background, lighter cream in the centre and deeper tan toward the edges, with a thin soft-tan rounded frame near the edge.
- **Top:** the title **My Special X Neighbour** in dark-brown small caps (a bigger first letter for each word), centred. Under it a gold divider: two thin gold lines with small diamond ends and a small gold heart in the middle.
- **Portrait:** a soft taupe panel behind it. A gold peaked roof with a lighter left slope, a small cream heart on the roof and a brown-capped chimney on the right sits on a brown eave bar. Below the bar, the neighbour's round profile picture sits in a gold medallion ring (gold outer band, pale highlight, cream and beige inner rings).
- **Name:** a soft light name band with a small gold house and a small heart on each side; the neighbour's **display name** in a big bold dark-brown serif, and their **@handle** below in a smaller muted-brown sans.
- **Credit:** `from @<owner username>` centred near the bottom in small muted brown.
- **Not on the picture:** the badge title and the facts (they go in the chat summary and the draft post), numbered badges, the smiling-house bot logo, and never the official X logo. A few small pale sparkles sit around the panel.

7. **Post, if the owner wants.** Draft a short X post (thanks, @handle, the badge) as a card the owner can copy. The bot never posts.
8. **Write** the request once the owner keeps the badge: `badge`, `accounts` (`id`, `username` and the optional `name` already looked up in step 2), `neighbours/count`. Append its name to `spec.specialBadgeRequests`.
9. **Menu at the bottom.** When the function is done and its chat summary and Page link are sent, without ending the turn, immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu.

## Rules
- Facts only from stored data or the bot's own logs.
- **Review and refine.** The owner is the editor: nothing is final until they keep the badge. They can change the title, the facts or ask for one redo of the picture; the bot never posts it.
- One picture per badge; the picture and post text are not stored. The `reports/` picture and its input JSON are generated exports, never listed in the YAML.
- Always draw the picture with `scripts/render_special_badge.py`: the "My Special X Neighbour" parchment card with the gold roof and chimney, the round profile picture in the gold medallion, display name and @handle, and the `from @<owner username>` credit. Never draw a different badge style.
- Never the official X logo. Do not post.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
