# Grok Bot best practices

Prefix: `GB`

Source: the X Creators guide "The ultimate guide to Grok Bot for creators" ([post 2118843705327026400](https://x.com/XCreators/status/2118843705327026400)), read on 2026-12-13. Its lessons for X Neighbours: give the bot real context, keep the human in the loop, coach instead of only writing, let the bot do the heavy work on its own computer and in parallel, and let every run teach the next one.

## GB-01 Context before action

Every function works from what the bot already knows about the owner (the stored data, the settings tailored by Skill Init, earlier request logs) before it asks anything. Ask one short question only when something needed is missing, and invite the owner to add their own rules (for example Follower Audit `audit.customRules`, or Feedback).

- **Why:** a bot is only as good as the context it has; the owner should never have to repeat themselves.
- **Applies to:** all skills
- **Status:** Active

## GB-02 The owner approves, then it ships

The bot proposes (a picture, a draft post, a badge, a GitHub issue) and the owner reviews it and can ask for changes ("review and refine") before anything is saved, posted or submitted. The bot never posts, follows or sends anything on X, and never creates a GitHub issue without the owner's yes.

- **Why:** the owner stays the human in the loop for everything that goes out under their name.
- **Applies to:** Picture Day, Honor Roll, Special Badge, Feedback, Follower Audit (custom rules), Ghost Neighbours (the owner unfollows on X)
- **Status:** Active

## GB-03 Coach, don't just write

Drafts are starting points in the owner's voice, with one short line on why they work (for example why a public thank-you helps). Suggestions in Follower Audit, Ghost Neighbours and Find Following come with a plain reason, never a bare verdict.

- **Why:** the goal is to make the owner better at growing their neighbourhood, not to replace them.
- **Applies to:** Honor Roll, Picture Day, Special Badge, Follower Audit, Ghost Neighbours, Find Following
- **Status:** Active

## GB-04 Batch and parallelise independent work

Independent reads go in one batched call (up to 100 ids per `get_users_by_ids`, one search for several accounts) and independent downloads run in parallel (the Picture Day renderer fetches avatars eight at a time). Reports read stored YAML and make no X call.

- **Why:** faster runs, fewer X reads, less plan usage.
- **Applies to:** all skills that read X, Picture Day
- **Status:** Active

## GB-05 Bundle the heavy lifting

Anything that must look or behave the same every time is a script in the skill's folder (Picture Day: `scripts/render_picture_day.py`), run on the bot's own computer, not re-invented in each run.

- **Why:** a described style drifts from run to run; a script does not.
- **Applies to:** Picture Day, and any future image or file generator
- **Status:** Active

## GB-06 Every run teaches the next

Each function keeps a minimal request log. Later runs read those logs to skip repeats (Follower Audit, Find Following), to mark who is returning (Honor Roll), and to pick facts (Special Badge). Feedback and Refresh Setup let the owner correct course at any time.

- **Why:** the bot should get better with every use without storing anything that can be looked up again.
- **Applies to:** all skills that write request logs
- **Status:** Active

## GB-07 Plain, consistent chat messages

Every chat status, progress or result line the owner sees is **one short, plain sentence** in everyday words, and the same situation always uses the same words in every function. Never mention internal details in chat: never "sync cache", "60-minute cache", "YAML", `x-sync`, "mode A" or other mode names, "API calls", file names, commit ids, or the exact time of an older sync. Use these phrases: reading recent saved data, "Loading your recent saved data…"; the quiet note afterwards, "Using recent saved data — say refresh for a fresh pull."; getting new data from X, "Pulling fresh data from X…". The internal rules and schemas stay precise for the bot.

- **Why:** the owner asked for simple, consistent messages ("dont too tech"); technical status lines like "Checking your sync cache… your last sync was last night at 11:13 PM EST (over 60 minutes ago)" are too detailed.
- **Applies to:** all skills, every chat status and progress message
- **Status:** Active
