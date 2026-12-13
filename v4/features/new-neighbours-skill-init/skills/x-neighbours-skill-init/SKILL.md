---
name: x-neighbours-skill-init
description: "Use when an owner starts X Neighbours (called by Orientation), when Update offers it to an existing owner, or when the owner asks to refresh the bot for their profile or a new niche: reads the owner's X profile and 50 to 100 recent original posts (read-only), works out their niche, topics, tone and audience, and tailors every function through the settings, especially the Find Following criteria. Shows a short summary and saves only what the owner accepts. Writes a SkillInitRequest listing the changed fields."
---

# Skill Init

**Skill Init** makes the bot fit the owner from the first minute. It reads the owner's X profile and recent posts, works out what they post about and who they talk to, and tailors every function to them, **especially the Find Following criteria**. It runs when the owner starts the bot (inside [Orientation](../../../new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md), in the background while the Home menu is shown), and again whenever the owner asks ("refresh my setup", "I post about AI now"). Fields: [schema.md](../../schema.md).

**How skills are tailored.** Skills are shared files and are never edited per owner. Every function reads its defaults from the core settings file, so Skill Init tailors the skills by suggesting settings values; the core skill ([x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md), mode D) writes the ones the owner accepts. Skill Init never edits a `SKILL.md`.

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** Load `x-api-mcp-guide` before the first X call. Test runs are read-only too.

## What it tailors

| Function | Settings fields | Worked out from |
| --- | --- | --- |
| **Find Following** (most important) | `candidate.keyword`, `candidate.relatedTerms` (2 to 5), `candidate.topicFigure`, `candidate.ownerStance` (`positive` keeps fans and drops critics; `critical` the reverse), `ratioBand.tolerancePercent` and `ratioBand.maxRatio` (the follower ratio band), `candidate.activityDays` | the words, hashtags and accounts the owner uses most; the person the topic centres on; whether the owner praises or criticises that person; the owner's own following/follower ratio; how busy the topic is |
| **Follower Audit** | none needed: it uses a basic default standard; the owner's own rules go in `audit.customRules` only when the owner gives them as feedback. Skill Init never blocks or delays Follower Audit | none |
| **Ghost Neighbours** | none needed: it always shows the latest 10 accounts the owner follows who do not follow back | none |
| **24h Report** | `features[period-report].hours` (morning and night) | when the owner usually posts |
| **Portal** | `features[portal].count` | how many people engage in a usual day |
| **Picture Day**, **Honor Roll** | `window`, `count`, `source` of each | how often the owner posts and how big the circle is |
| Sync and history | `sync.hour`, `history.days` | posting rhythm; how far back the owner's posts go |

## Flow

From the owner's profile to tailored settings.

```mermaid
flowchart TD
    start([Bot start: Orientation,<br/>Update offer, or owner asks]) --> read[Read profile + latest<br/>50-100 original posts, read-only]
    read --> analyse[Work out niche, topics, figure,<br/>stance, tone, audience, rhythm]
    analyse --> map[Map to settings: candidate criteria<br/>first, then audit, reports, sync]
    map --> current[(Read current settings)]
    current --> summary[Short summary card:<br/>one line per change]
    summary --> answer{Owner's answer}
    answer -->|accept or edit| save[[Core mode D:<br/>write accepted fields]]
    answer -->|not now| keep[Keep current settings]
    save --> log[(Write SkillInitRequest:<br/>changed field names)]
    keep --> log
    log --> home{{"Home menu card at the bottom<br/>+ next-step prompt"}}
```

## Reads and writes
- **Reads (X, read-only):** the owner's profile (bio, location, follower and following counts) with `get_users_me`, and the latest `orientation.postCount` original posts (built-in 100, at least 50 when there are that many): `search_posts_all "from:<owner> -is:reply -is:retweet"` with `tweet.fields=created_at,public_metrics,entities`, or the stored `XPosts` when they already cover it. About 3 to 6 reads.
- **Reads (files):** the core settings and schema ([x-neighbours/schema.md](../../../../x-neighbours/schema.md)), `XPosts`, `XFollowers`, and earlier `SkillInitRequest` files.
- **Writes:** `data/skill-init-request-<time>.yaml` and the parent `data/neighbours-skill-init.yaml`. **Asks to write:** the core skill, mode D, for the accepted settings.
- Format rules are in [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md).

## Steps
1. **Parent.** Look up `data/neighbours-skill-init.yaml` by `neighbours/x-username`, or create it with an empty `spec.skillInitRequests`.
2. **Read.** The profile and the latest posts as above. If X fails or a limit is hit, say so in one line, keep the built-in defaults and stop (write a request with `result: declined` only if the owner saw a summary).
3. **Analyse (kept in the conversation, never stored).**
   - **Niche and topics:** the 1 to 3 main subjects, the keyword that best names the main one, and 2 to 5 related terms (products, hashtags, nicknames) the owner actually uses.
   - **Topic figure and stance:** the person the topic centres on (for example Elon / Musk for Tesla), and whether the owner speaks about them positively, neutrally or critically. Neutral counts as `positive` for the filter; ask when unclear.
   - **Audience and tone:** who replies most (peers, fans, critics) and the owner's tone, used for the candidate fan/critic filter and for draft posts (Honor Roll, Special Badge).
   - **Ratio and rhythm:** the owner's following/follower ratio (for the ratio band) and the hours and days they post.
4. **Map to settings** with the table above. Candidate criteria come first. Never suggest a value outside the [core schema](../../../../x-neighbours/schema.md).
5. **Summary card.** One short card, titled **Skill Init**, one line per suggested change, with the current value next to it ("Candidates keyword: tesla → tesla (kept); related terms: + FSD, robotaxi; stance: fans of Elon, critics dropped"). Values the owner set by hand are shown but never changed unless the owner picks them. Buttons or words: **Save all**, **Edit**, **Not now**.
6. **Save.** Ask the core skill (mode D) to write only the accepted fields.
7. **Log.** Write `data/skill-init-request-<time>.yaml` with `neighbours/trigger`, `neighbours/post-count`, `neighbours/result` and `spec.fields` (the changed field paths), then append its name to `spec.skillInitRequests`.
8. **Menu at the bottom.** Send one line ("Your functions are tuned to <topic>.") without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"). When Skill Init runs in the background during Orientation while the owner is still on the first menu, do not show a second menu.

## Rules
- Read-only on X. Store no analysis: no topics, tone, ratios, posting times or scores.
- Nothing is saved before the owner accepts it; an owner's own value is never overwritten silently.
- Tailor through settings only; never edit a skill file.
- Keep it short: one summary card, then the menu card at the bottom of the chat with a friendly next-step prompt.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
