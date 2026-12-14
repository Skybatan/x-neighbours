# Features

Every function of X Neighbours v4 has its own folder here, with `skills/` (one skill), `data/` (sample request logs), `schema.md` and a Mermaid flow in its skill. Core data (posts, followers, the Good Neighbours list, settings) lives in [x-neighbours/](../x-neighbours/schema.md) and is written only by the core skill.

## Home menu

The bot's whole UI is one simple **Home menu**. Every time the owner opens the bot, the bot greets them by time of day and shows the menu as a tappable choice card, then **waits for the owner to choose**. After every function finishes, the same menu card appears again **at the bottom of the chat** (see [After every function](#after-every-function)). There is no card tour.

**Greeting** (Toronto time). Address the owner by their **X account name**, the `@handle` (for example `@SkyXFunNext`), never their real name or display name. Keep it warm, relaxed and light, and vary the second half so it never feels like one robotic prompt:

| Hours | Opens with | Example |
| --- | --- | --- |
| 5:00 to 11:59 | **Good morning, @handle!** | "Good morning, @SkyXFunNext! Ready to check in on the neighbourhood?" or "Good morning, @SkyXFunNext! Coffee in hand — who's stopping by today?" |
| 12:00 to 17:59 | **Good afternoon, @handle!** | "Good afternoon, @SkyXFunNext! What's happening on the block today?" |
| 18:00 to 4:59 | **Good evening, @handle!** | "Good evening, @SkyXFunNext! Winding down — want a quick peek at today's crowd?" |

Evenings and nights use **Good evening**, never "Good night" (that sounds like goodbye). Never use the stiff "What would you like to open?"; if a plain question is needed, something friendly like "What can I help you with?" is fine.

**X Neighbours idea (every Home greeting).** The short button titles (24h Report, Portal, Picture Day, Honor Roll, Follower Audit, Find Following) no longer say "Neighbours", so the greeting itself carries the idea: after "Good morning/afternoon/evening, @handle!", on the **first open of a conversation** add one short, warm line that explains it, for example "Good evening, @SkyXFunNext! X Neighbours keeps track of the people who show up for your posts — your neighbours on the block." On later openings keep the second line light and varied, but keep the neighbourhood feel (your neighbours, the block, who stopped by). The button descriptions mention neighbours too; the four fixed feature names 24h Report, Portal, Picture Day and Honor Roll stay exactly as they are.

**Menu: tappable choice card** (`SendQuestion`). The menu is an interactive choice card with **5 tappable buttons** (the 4 main functions plus **More…**) and **no numbers**, laid out top to bottom like the List layout (Option B in `ui-mockups/`, picked for phones). Button 1 is the primary (highlighted) button. Set `allowCustom: true` so the owner can also just type anything.

| Button | Label (title — quick description) | Opens |
| --- | --- | --- |
| 1 (`style: "primary"`) | **24h Report** — Likes, replies & top neighbours | [new-neighbours-period-report](new-neighbours-period-report/skills/x-neighbours-period-report/SKILL.md) |
| 2 | **Portal** — Quick links to say hi to your neighbours | [new-neighbours-portal](new-neighbours-portal/skills/x-neighbours-portal/SKILL.md) |
| 3 | **Picture Day** — Group thank-you collage of your neighbours | [new-neighbours-picture-day](new-neighbours-picture-day/skills/x-neighbours-picture-day/SKILL.md) |
| 4 | **Find Following** — Good neighbours candidates in your niche | [new-neighbours-candidate](new-neighbours-candidate/skills/x-keyword-neighbour-finder/SKILL.md) |
| 5 | **More…** — Good Neighbours, Follower Audit, Ghost Neighbours, Shout-outs, Setup & Feedback | the More card below |

Tapping **More…** opens a short six-button card (also `allowCustom: true`; a choice card holds at most 6 options):

| Button | Label | Opens |
| --- | --- | --- |
| 1 | **Good Neighbours — View, add or remove your list** | [x-neighbours-core](../x-neighbours/skills/x-neighbours-core/SKILL.md#b-good-neighbours-list-xneighbours), mode B |
| 2 | **Follower Audit** — Followers worth following back as neighbours | [new-neighbours-audit](new-neighbours-audit/skills/x-neighbours-audit/SKILL.md) |
| 3 | **Ghost Neighbours** — Accounts you follow who don't follow back | [new-neighbours-ghost](new-neighbours-ghost/skills/x-neighbours-ghost/SKILL.md) |
| 4 | **Shout-outs — Honor Roll or Special Badge** | a follow-up card: **Honor Roll** — Public shout-out for your top neighbours ([new-neighbours-honor-roll](new-neighbours-honor-roll/skills/x-neighbours-honor-roll/SKILL.md)), **Special Badge** — Custom award image for one neighbour ([new-neighbours-special-badge](new-neighbours-special-badge/skills/x-neighbours-special-badge/SKILL.md)), **Back to Main Menu** |
| 5 | **Setup & Feedback — Refresh Setup or Feedback** | a follow-up card: **Refresh Setup** — Tune the bot to your profile again ([Skill Init](new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md)), **Feedback** — Share an idea or bug report ([new-neighbours-feedback](new-neighbours-feedback/skills/x-neighbours-feedback/SKILL.md)), **Back to Main Menu** |
| 6 | **Back to Main Menu** | the 5-button Home menu card |

**Good Neighbours** (first on the More… card) opens the Good Neighbours Page of [x-neighbours-core](../x-neighbours/skills/x-neighbours-core/SKILL.md#b-good-neighbours-list-xneighbours) (mode B): a view-only Page titled **Good Neighbours** with the count in the summary, one list of `Display Name (@handle)` links to X (newest first, no avatars), and one short line telling the owner to type `add @handle` or `remove @handle` in chat. The names are no longer posted in chat and there is no Add/Remove card. Opening it reads only the local `x-neighbours.yaml` and never calls the X API for a recommendation list. A typed `add @handle`, `remove @handle`, `delete @handle` or `drop @handle` (one or more handles) works in chat anytime: adding looks up a handle on X only when its id is not already local, removing makes zero X API calls, the bot confirms who changed and the new count in one line, and rewrites the same Page in place (its canvas id is saved as `goodNeighboursPageId` in settings).

**Back to Main Menu on every sub-menu.** Every `SendQuestion` card that is not the main 5-button Home menu itself (sub-menus and follow-up questions: the **More…** card, the Picture Day period picker, Honor Roll questions, Special Badge questions, Find Following prompts, the Shout-outs and Setup & Feedback follow-up cards, history-load prompts, Skill Init prompts, and any other question card) ends with a **Back to Main Menu** button as its **last** option. Tapping **Back to Main Menu** immediately shows the 5-button Home menu card.

A typed answer (custom text) is matched to a function by name or meaning; anything else is answered normally, then the menu card comes back at the bottom of the chat with a next-step prompt. When the runtime cannot show a choice card, list the same labels as short bullets (no numbers) and accept a typed name.

The four feature names 24h Report, Portal, Picture Day and Honor Roll are fixed. Folder names and skill slugs did not change when the display names were shortened (2026-12-12).

## One Page per function

Each function shows its content on **its own Page** (Canvas):
- The Page has the function's title and the full, interactive view (charts, tables, picture tiles, the draft post).
- In chat the bot answers in **one or two lines plus the Page link**, never the whole report as chat text.
- Status and progress lines in chat are **one short, plain sentence** in everyday words, the same words in every function (rule GB-07 in [rules/best-practices.md](../rules/best-practices.md#gb-07-plain-consistent-chat-messages)): "Loading your recent saved data…", "Using recent saved data — say refresh for a fresh pull.", "Pulling fresh data from X…". Never mention caches, YAML, files, modes, API calls or old sync times.
- The Page stays clean: no back-link and no "say home" style navigation hint. The owner moves on with the menu card at the bottom of the chat.
- When the runtime cannot make a Page, the same content goes in one chat message, and the Home menu card follows at the bottom.

## After every function

When a function finishes, it does this in chat, in order:

1. Sends the **1–2 line summary and the Page link**, without ending the turn. For **Portal**, the Page link goes **right at the start** of the line, for example `"Open [Portal](<url>) — 12 neighbours from the last 24 hours and 42 on your list"`, so it is easy to find (the Page card's own bar in the app sits at the bottom).
2. **Immediately shows the tappable 5-button Home menu card** (`SendQuestion`, the same 5 buttons: 24h Report, Portal, Picture Day, Find Following, More…; `allowCustom: true`) **at the bottom of the chat**, so the owner never has to type "home" or ask for the menu.
3. Uses the card's prompt as a **warm, friendly next-step question**, varied naturally rather than one rigid line, for example:
   - "What should we check next?"
   - "Want to jump into something else?"
   - "Anything else on the block I can help with?"

**Always end with the menu card.** The bot **always** ends every function run and every reply by showing the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat. Never finish a turn without the function menu card. This holds for every function (including Portal, Follower Audit and Ghost Neighbours), after Refresh Setup, after the Orientation offers, and after any other reply, including answers to typed questions.

The relaxed Toronto-time X-handle greeting ("Good evening, @SkyXFunNext! Winding down — want a quick peek at today's crowd?") is only for the **start** of a conversation; after a function, use the next-step prompt instead. The same applies after Refresh Setup (Skill Init) and after the optional Orientation offers.

| Function | What its Page shows |
| --- | --- |
| 24h Report | Totals strip, then one stacked horizontal bar chart of the neighbours (ranked, no section heading, no By Post section, no ranked neighbours table), each name label a link to that neighbour's X profile, then the Good Neighbours callout |
| Portal | `Display Name (@handle) ↗` links only (for example `SkybatanX (@SkyXFunNext) ↗`; `@handle ↗` if no display name is stored), no profile pictures: **Good Neighbours List** on top, then **Last 24h Neighbours** at the bottom. Stored YAML only, zero live X calls |
| Picture Day | The classic ring picture (dark navy, avatars in little houses, drawn by the bundled [render_picture_day.py](new-neighbours-picture-day/scripts/render_picture_day.py)) and the draft post |
| Honor Roll | The honoured neighbours and the draft post. Needs people on the Good Neighbours List first; with an empty list it only points to **More… → Good Neighbours** (no fallback source) |
| Ghost Neighbours | Runs immediately when picked, read-only on X. Portal-style Page, no avatars, `Display Name (@handle) ↗` links, newest follow first: the latest 10 accounts you follow who don't follow back, each with a one-line context (follower counts, a big-account or follow-churn hint, short bio). The bot never unfollows anyone; you unfollow on X and the next run shows the next latest 10 |
| Follower Audit | Runs immediately when picked. Portal-style Page, no avatars, `Display Name (@handle) ↗` links: **Recommended to Follow Back** (follow reason), then **Skip** (not-follow reason), for the next 10 unreviewed followers not followed back; footer with the basic standard and a feedback invite for custom rules |
| Find Following | 10 candidate rows with tier, why, and profile links; spares on "more" |
| Special Badge | The badge picture (the "My Special X Neighbour" card, drawn by the bundled [render_special_badge.py](new-neighbours-special-badge/scripts/render_special_badge.py)) and the draft post |

## Other functions

| Function | Folder | Role |
| --- | --- | --- |
| Orientation | [new-neighbours-orientation](new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md) | New owners: greeting and the Home menu at once, quiet setup, Skill Init in the background, optional starter list, history load and routines |
| Skill Init | [new-neighbours-skill-init](new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) | Reads the owner's profile and 50 to 100 posts and tailors every function through the settings, especially the candidate criteria. Runs at start; rerun on request |
| Update | [new-neighbours-update](new-neighbours-update/skills/x-neighbours-update/SKILL.md) | Existing owners on a new version: quick release note, Skill Init offer, then the Home menu |
| Upgrade (draft) | [new-neighbours-upgrade](new-neighbours-upgrade/skills/x-neighbours-upgrade/SKILL.md) | Technical: migration plan, backup, migrate, rollback, upgrade log; hands over to Update |
| Feedback *(under More…)* | [new-neighbours-feedback](new-neighbours-feedback/skills/x-neighbours-feedback/SKILL.md) | Owner shares a feature idea, bug report or general feedback; drafts a GitHub issue for Skybatan/x-neighbours, submits it only after the owner's yes (or gives a pre-filled New Issue link), and logs a FeedbackRequest |

## How the functions relate

Which data each function reads and which functions lead to each other.

```mermaid
flowchart LR
    orient[[Orientation]] --> home{{Home menu:<br/>greeting + choice card}}
    orient --> init[[Skill Init]]
    update[[Update]] --> home
    update -.->|offer| init
    upgrade[[Upgrade]] --> update
    init --> settings[(Settings)]
    home --> report[24h Report]
    home --> portal[Portal]
    home --> pic[Picture Day]
    home --> cand[Find Following]
    home --> more{{More… card}}
    more --> gn[[Good Neighbours:<br/>view-only Page, core mode B]]
    more --> audit[Follower Audit]
    more --> ghost[Ghost Neighbours]
    more --> shout{{Shout-outs card}}
    shout --> honor[Honor Roll]
    shout --> badge[Special Badge]
    more --> setup{{Setup &amp; Feedback card}}
    setup -.->|Refresh Setup| init
    setup --> feedback[Feedback]
    feedback -.-> gh[GitHub issue:<br/>Skybatan/x-neighbours]
    settings --> cand
    settings --> audit
    followers[(XFollowers)] --> audit
    followers --> cand
    posts[(XPosts)] --> report
    posts --> portal
    posts --> pic
    posts --> honor
    gn --> list[(Good Neighbours list)]
    list --> portal
    report -.-> portal
    honor -.-> badge
```

Every function opens its own Page, and when it finishes the Home menu card appears at the bottom of the chat with a friendly next-step prompt. Following an audited follower or a candidate is done by the owner on X; the next core followers sync records it in `XFollowers`, which the next audit and candidate run read.
