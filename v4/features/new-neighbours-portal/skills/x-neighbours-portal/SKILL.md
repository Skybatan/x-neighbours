---
name: x-neighbours-portal
description: "Use when the owner opens Portal from the Home menu, or asks for quick links to say hello to their neighbours: a Page of clickable 'Display Name (@handle) ↗' links only (no profile pictures, no live X calls) in two sections, (1) the Good Neighbours List on top and (2) Last 24h Neighbours at the bottom (people who engaged with the owner's posts of the last 24 hours, from stored YAML). Writes a PortalRequest with the Last 24h Neighbours accounts."
---

# Portal

The **Portal** is the fastest way for the owner to go and greet the people who show up for them. It is a Page of **clickable `Display Name (@handle) ↗` links, nothing else**: no profile pictures, no post summaries, no newsletter text, no scores. **v4 skips profile/avatar pictures**: loading them cost extra X API calls, slow image downloads and uploads, and some pictures still rendered as broken images. So Portal reads stored YAML only and makes **zero live X API calls at runtime**, the same pure-YAML rule as the 24h Report and Honor Roll. The owner taps a name, lands on that profile on X, and says hello there. It replaces the Good Neighbours Newsletter of the earlier 4.0 drafts. Fields: [schema.md](../../schema.md).

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** The owner does the greeting on X. Portal makes no X call, so no X guide is needed here.

## The Page

Title **Portal**, subtitle "Tap a name to open their profile on X and say hello.", and two stacked sections (the Page stays clean, with no back-link or navigation hint):

1. **Good Neighbours List** (on top). Everyone on the owner's hand-picked list (`x-neighbours.yaml`), in list order, same links. Someone in both sections appears in both. Under this section's heading, **both when the list is empty and when it has people**, show one short callout: "Add or edit anytime via **More… → Good Neighbours**, or just type `add @handle` / `remove @handle` in chat."

2. **Last 24h Neighbours.** Everyone who liked, replied to, reposted or quoted the owner's posts made in the last 24 hours, most engaged first, up to `features[portal].count` (built-in 20). One line per person: a clean clickable link `Display Name (@handle) ↗` (for example `SkybatanX (@SkyXFunNext) ↗`) linking to `https://x.com/<username>`, or `@handle ↗` alone when no display name is stored yet. The 24h Report already shows these neighbours with clickable links, so this section sits at the bottom.

An empty section says so in one line: Good Neighbours List "Your Good Neighbours List is empty", Last 24h Neighbours "No one engaged in the last 24 hours yet", followed by the same callout "Add or edit anytime via **More… → Good Neighbours**, or just type `add @handle` / `remove @handle` in chat." In chat, reply with one or two lines that put the Page link **right at the start** of the line, for example `"Open [Portal](<url>) — 42 on your Good Neighbours List and 12 neighbours from the last 24 hours"`, then right away the menu card at the bottom (step 9).

## Flow

How the two sections are built and which data they use.

```mermaid
flowchart TD
    open([Owner picks Portal<br/>on the Home menu]) --> top[[Core mode C: people who engaged<br/>with posts of the last 24 h]]
    open --> list[(Read XNeighbours:<br/>Good Neighbours List)]
    list --> ids2[Section 1 ids: Good Neighbours List]
    top --> ids[Section 2 ids: Last 24h Neighbours, top N]
    ids --> page[Page: Portal<br/>Display Name - @handle link per person<br/>stored YAML only, no live X call]
    ids2 --> page
    page --> chat["Chat: Open [Portal](url) first,<br/>then 1-2 line summary"]
    page --> log[(Write PortalRequest:<br/>Last 24h Neighbours accounts)]
    page --> greet([Owner taps a name<br/>and greets them on X])
```

## Reads and writes
- **Reads:** core `XPosts` through the summary step, `../../x-neighbours/data/x-neighbours.yaml`, the settings (`features[portal]`: `count`, built-in 20). The display name is the stored optional `name` of each account (saved by the daily sync or the v3 import). **Live X:** none. Zero X API calls at runtime; no profile picture or avatar is loaded.
- **Writes:** `data/portal-request-<time>.yaml` and the parent `data/neighbours-portal.yaml`.
- Format rules are in [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md). Core files belong to [x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md).

## Parent and request files
- **Parent** `data/neighbours-portal.yaml`, kind `XNeighboursPortal`: look it up by `neighbours/x-username`; create it if missing with labels `neighbours/x-username`, `neighbours/start-time` and an empty `spec.portalRequests`.
- **Request** `data/portal-request-<yyyy-mm-dd-hh-mm-ss>.yaml`, kind `PortalRequest`. Labels: `neighbours/window` (`"day"`), `neighbours/period-start`, `neighbours/period-end`, `neighbours/count`, `neighbours/time`.
- **Order of writes:** the request first, then its name in the parent. Never overwrite a request file.

## Steps
1. **Parent.** Look up or create it. **1-hour cache (DATA-08):** read `posts.lastSyncTime` in `x-sync.yaml`. If it is **less than 60 minutes old**, Portal makes **0 X API calls** and reads the stored YAML only. Only if it is missing or 60 minutes old or older (or the owner explicitly asks to force-refresh, for example `refresh`), ask the core skill for **one** mode A catch-up sync first (it stamps `posts.lastSyncTime` = now). Portal itself never calls X.
2. **Window.** The 24 hours before now (`period-start`, `period-end`), by post time.
3. **Last 24h Neighbours (section 2, bottom).** Call the core summary step for the window with `count` = `features[portal].count` (built-in 20). Stored YAML only; never invent people.
4. **Good Neighbours List (section 1, top).** Read the Good Neighbours list.
5. **Names (stored only).** Take each person's display name from the stored optional `name`: the Good Neighbours List from `x-neighbours.yaml`; Last 24h Neighbours from the stored `name` on the `XPosts` engagement accounts (or from the Good Neighbours list entry with the same id, if that has one). No display name stored: show `@handle ↗`. Never call X for a name or a picture.
6. **Page.** Build the Page as above, with the Good Neighbours List first (on top) and Last 24h Neighbours second (at the bottom), including the Good Neighbours List callout under its heading (empty or populated). Links are `https://x.com/<username>` and open in a new tab. One link per person, nothing else.
7. **Chat.** The Page link first, then one or two lines (`"Open [Portal](<url>) — 42 on your Good Neighbours List and 12 neighbours from the last 24 hours"`), plus a subtle note when the data came from recent saved data inside the 1-hour window ("Using recent saved data — say refresh for a fresh pull."); if a fresh pull from X runs first, any status line is only "Pulling fresh data from X…" (GB-07), then right away the menu card at the bottom (step 9).
8. **Write** the request with `spec.accounts` (`id`, `username`), the Last 24h Neighbours in Page order, and `neighbours/count` = their number; append its name to `spec.portalRequests`. Write nothing when Last 24h Neighbours is empty.
9. **Menu at the bottom.** After the chat summary, without ending the turn, immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu ([features/README.md](../../../README.md#after-every-function)).

## Rules
- Page order: **Good Neighbours List on top, Last 24h Neighbours at the bottom** (the 24h Report already shows the last 24h neighbours with clickable links).
- Links only, one `Display Name (@handle) ↗` per person (or `@handle ↗`). No profile pictures, post text, summaries, scores or counts on the Page.
- Zero live X API calls at runtime (DATA-06). The 1-hour cache (DATA-08) applies: when `posts.lastSyncTime` is less than 60 minutes old, never trigger a sync.
- No profile picture URL, display name copy, latest post or score is stored in the Portal files.
- Never add anyone to the Good Neighbours list from here; the owner asks the core skill (mode B).
- Do not post, like, follow or DM. The name of the feature is **Portal**.
- The bot **always** ends every function run and every reply by showing the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat. Never finish a turn without the function menu card.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
