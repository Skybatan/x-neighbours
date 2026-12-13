---
name: x-neighbours-audit
description: "Use when the owner opens Follower Audit from the More… card, asks who follows them that they do not follow back, whether those followers are worth following, or for an audit of followers. Runs immediately with no confirmation or Skill Init gate. Takes the next 10 unreviewed followers the owner does not follow back from the stored XFollowers data (skipping anyone in earlier AuditRequest logs), and shows them on its own Page in Portal's clean style (no avatars, Display Name (@handle) links) in two sections, Recommended to Follow Back and Skip, each with a short reason, using a basic quality standard (real, active human or creator; not scam, spam, bot or NSFW) plus any custom rules the owner saved. Invites feedback on extra rules, and saves all reviewed accounts in an AuditRequest. Suggest only, read-only on X."
---

# Follower Audit (followers you don't follow back)

Looks at people who **follow the owner but whom the owner does not follow**, a fresh batch of **10** per run, and gives each a simple **Follow back** or **Skip** suggestion with a short plain reason. It only suggests; the owner follows people themselves. Once the owner follows someone, the core followers sync tracks it. Fields: [schema.md](../../schema.md).

**Run immediately.** When the owner picks Follower Audit, run it right away. Never put a confirmation, approval or settings question in front of it, and never show the Skill Init card or ask "Save these tuned settings before running Follower Audit?" first. If Skill Init has not finished, the audit uses the built-in defaults and the basic standard.

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** Load `x-api-mcp-guide` before the first X call.

**Page.** Follower Audit shows its result on its own Page (Canvas), in the **same clean style as Portal** ([features/README.md](../../../README.md#one-page-per-function)):
- **No avatars and no profile pictures.**
- Each person is a clean clickable link `Display Name (@handle) ↗` (for example `FSDMedic (@flightmediic) ↗`) opening `https://x.com/<username>`, or `@handle ↗` when no display name is known. The id is kept in the YAML log only.
- Two stacked sections in Portal's layout:
  1. **Recommended to Follow Back**: each person with their short **follow reason**.
  2. **Skip**: each person with their short **not-follow reason**.
- A brief footer note stating the basic standard, for example "Standard used: real, active people and creators; scam, spam, bot and NSFW accounts are skipped." plus any custom rules applied, and one line inviting feedback: "Want me to add any rules of your own for next time? Just tell me."
- The Page stays clean, with no back-link or navigation hint.

**After the function.** When it finishes, send the 1–2 line summary in chat with the Page link **right at the start** of the line (for example `"Open [Follower Audit](<url>) — 10 followers checked: 6 to follow back, 4 to skip"`), without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu ([features/README.md](../../../README.md#after-every-function)).

## The batch: next 10 unreviewed followers

Each run picks the next **10** followers (`features[audit].count`, built-in 10) from `XFollowers` who:
- still follow the owner (no `leftDate` in `followers`),
- are **not followed back** by the owner (not in `following`, or there with a `leftDate`),
- and **have not appeared in any earlier `AuditRequest`** (in `followBackAccounts` or `notFollowBackAccounts`), so every run shows a fresh batch.

Newest `firstSeenDate` first. When fewer than 10 are left, review those and say how many were left.

## The default standard

A simple, basic X quality check, not a set of rigid checks:
- **Follow back** when the account looks like a **real, active human or creator**: a genuine person or creator who posts or replies now and then.
- **Skip** when it looks like a **scam, spam, bot or NSFW account**, or is clearly inactive, suspended or protected and cannot be judged.

Then apply any **custom rules** the owner saved in `audit.customRules` in the settings (for example "skip accounts with no profile picture" or "prefer accounts that post about EVs"). When it is unclear, suggest **Skip** and say why in plain words.

The Page footer explains the standard in one short line and invites feedback on extra rules. Rules the owner gives are saved to `audit.customRules` by the core skill (mode D), only on the owner's request, and apply from the next run.

## Flow

Where the followers come from, the basic standard, and how a follow ends up tracked by the core data.

```mermaid
flowchart TD
    ask([Owner picks Follower Audit,<br/>or the weekly audit routine runs]) --> fresh{XFollowers synced<br/>in the last 24 h?}
    fresh -->|no| modeE[[Core mode E: followers sync]]
    fresh -->|yes| pick
    modeE --> pick[Next 10 followers not followed back<br/>and not in earlier AuditRequests]
    pick --> profiles[Read profiles and recent posts,<br/>batched, read-only]
    profiles --> checks{Basic standard: real, active<br/>human or creator? Plus custom rules}
    checks -->|yes| yes[Follow back + follow reason]
    checks -->|no| no[Skip + not-follow reason]
    yes --> page[Page, Portal style, no avatars:<br/>Recommended to Follow Back, Skip,<br/>standard note + feedback invite]
    no --> page
    page --> chat["Chat: Open [Follower Audit](url) first,<br/>then 1-2 line summary"]
    page --> log[(Write AuditRequest:<br/>all 10 reviewed accounts)]
    chat --> menu{{Home menu card at the bottom}}
    page --> owner[Owner follows on X]
    owner -.-> track[(Next sync: in XFollowers following)]
```

## Reads and writes
- **Reads (files):** `../../x-neighbours/data/x-followers.yaml` (followers and following), the settings (`features[audit].count`, `audit.customRules`), earlier `AuditRequest` files (who was reviewed before), the Good Neighbours list and core `XPosts` for a stored display `name`, and core `XPosts` for engagement with the owner (a plus in the reason).
- **Reads (X, live):** profiles (including the display `name`) and recent posts of the followers being audited. No profile pictures.
- **Writes:** `data/audit-request-<time>.yaml` and the parent `data/neighbours-audit.yaml`. Custom rules are written only by the core skill (mode D), when the owner asks.
- Format rules: [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md). Core files belong to [x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md).

## Parent and request files
- **Parent** `data/neighbours-audit.yaml`, kind `XNeighboursAudit`: look it up by `neighbours/x-username`; create it if missing with labels `neighbours/x-username`, `neighbours/start-time` and an empty `spec.auditRequests`.
- **Request** `data/audit-request-<yyyy-mm-dd-hh-mm-ss>.yaml`, kind `AuditRequest`. Labels: `neighbours/count`, `neighbours/time`.
- **Order of writes:** the request first, then its name in the parent. Never overwrite a request file.

## Steps
1. **Start right away.** No confirmation, no Skill Init card and no settings approval before the run.
2. **Parent.** Look up or create it; collect the ids already in earlier `AuditRequest` files.
3. **Batch.** If `followers.lastSyncTime` in `x-sync.yaml` is older than 24 hours, ask the core skill for a followers sync (mode E). Then take the next 10 followers not followed back and not reviewed before, newest `firstSeenDate` first (see above). Note how many are still waiting after this batch.
4. **Profiles.** `get_users_by_ids` (up to 100 a call) with `user.fields=name,public_metrics,description,url,created_at,protected,verified`. Do not request or load `profile_image_url`.
5. **Recent posts.** One batched search per 3 to 5 accounts: `(from:a OR from:b ...) -is:retweet`, `tweet.fields=created_at,possibly_sensitive,in_reply_to_user_id`. Page once if the batch hits the 25 cap.
6. **Suggest.** Apply the basic standard and the owner's `audit.customRules`: **Follow back** or **Skip** for each account.
7. **Reason.** One short, plain sentence per account: a follow reason for Follow back (for example "Active creator who replies to people often") or a not-follow reason for Skip (for example "Looks like a spam account posting the same link", "Adult content in bio"). Add engagement with the owner when it helps ("Also liked 3 of your posts"). No insults, no post text copied.
8. **Page.** Build the Page as described above: **Recommended to Follow Back** and **Skip**, each person as `Display Name (@handle) ↗` with the reason, then the footer note with the standard and the feedback invite.
9. **Chat.** The Page link first, then one or two lines (`"Open [Follower Audit](<url>) — 10 followers checked: 6 to follow back, 4 to skip"`), and a reminder that following is up to the owner. Then right away the menu card at the bottom (step 11). If a followers sync runs first, any status line is only "Pulling fresh data from X…" (GB-07).
10. **Write** the request with **all reviewed accounts** (normally 10): `spec.followBackAccounts` and `spec.notFollowBackAccounts` (the Skip suggestions), each `id`, `username`, the optional `name` (from step 4) and `reason`; `neighbours/count` = their total. Append the name to `spec.auditRequests`. Nothing reviewed: write nothing. Saving every reviewed account is what keeps the next batch fresh.
11. **Menu at the bottom.** When the function is done and its chat summary and Page link are sent, without ending the turn, immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu.
12. **Feedback.** When the owner answers with extra rules, ask the core skill (mode D) to save them in `audit.customRules`, and confirm in one line. Later runs apply them.

## Rules
- Run immediately when picked: no pre-run confirmation and no Skill Init gate.
- Match on ids; usernames are display only.
- Never follow, mute or block anyone. Suggest only.
- Each run reviews a fresh batch: never repeat an account from an earlier `AuditRequest`.
- No avatars or profile pictures on the Page.
- No scores, counts or post text in the file; one short reason per account.
- Never write core files; a followers sync and settings changes are asked of the core skill.
- The bot **always** ends every function run and every reply by showing the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat. Never finish a turn without the function menu card.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
