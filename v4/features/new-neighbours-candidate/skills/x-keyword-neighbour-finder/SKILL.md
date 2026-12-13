---
name: x-keyword-neighbour-finder
description: "Use when the owner wants new active X accounts to follow (a candidate request, e.g. 'give me 10 tesla candidates' or 'more'): 10 at a time, grounded in the owner's profile and posts (keyword, related terms, topic figure, stance from the settings), with whole-window sampling, related terms, the fan/critic filter, tiered ranking and spares. Strictly read-only on X. Writes CandidateRequest files and the XNeighboursCandidate parent. Follow-backs are tracked by the core XFollowers data, not here."
---

# X keyword neighbour finder

Finds **new** active X accounts that really post about the owner's topic and look like good peers, **10 at a time** for speed, and saves each suggested list as a `CandidateRequest`. The topic comes from the owner's profile and posts (through the settings Skill Init suggested). Paths below are relative to the X Neighbours v4 bot folder. Flow diagrams: [data-flow.md](../../workflow/data-flow.md). Fields: [schema.md](../../schema.md).

**Strictly read-only on X: never follow, like, repost, post, reply or DM, and never sign in to x.com.** The owner follows people themselves. Load `x-api-mcp-guide` before the first X call.

**Page.** Opened from the Home menu, this function shows its result on its own Page (the 10 candidates with tier, the reason and a profile link each; spares on "more") ([features/README.md](../../../README.md#one-page-per-function)). The Page stays clean, with no back-link or navigation hint.

**After the function.** When it finishes, send the 1–2 line summary and the Page link in chat without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu ([features/README.md](../../../README.md#after-every-function)).

## What changed in v3 (X Neighbours v4, Dec 11 2026)
- **10 candidates a run** (`candidate.count`, built-in 10) for speed. For more, the owner says "more": spares from this conversation come first, then a new run.
- **Grounded in the owner's profile and posts.** The keyword, related terms, topic figure and stance come from the settings that Skill Init suggested from the owner's profile and recent posts. Step 1 also reads the owner's bio and last 7 days of posts, and when the settings have no keyword (or the owner asks "based on my profile"), it works out the keyword and 2 to 4 related terms from them and says which it used.
- **No follow-back check any more.** The Follow-back check mode, the `CandidateFollowBackRequest` kind and the parent's `candidateFollowBackRequests` list are removed. When the owner follows a candidate, the core followers sync (`XFollowers`, mode E of [x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md)) tracks it, and a follow-back shows up there.
- Step 1 reads the connection lists from `XFollowers` when it was synced in the last 24 hours, instead of paging them live; the live double-check in step 6 stays.

## Flow

One Find run, from the owner's topic to the saved request, and how a follow is tracked afterwards.

```mermaid
flowchart TD
    ask([Owner asks for candidates]) --> topic[Topic from settings, or from<br/>the owner's bio and posts]
    topic --> skip[(Skip-list: earlier CandidateRequests)]
    skip --> pool[Pool: keyword and related terms<br/>sampled over the whole window]
    pool --> drops[Hard drops: connections,<br/>bots, lopsided ratios]
    drops --> evidence[Keyword hits and daily activity]
    evidence --> tiers[Tiers A, B, C]
    tiers --> stance{Fan, neutral or critic?}
    stance -->|critic| dropC[Drop, refill from spares]
    stance -->|fan or neutral| check[Live double-check]
    check --> show[Show 10 in chat]
    show --> log[(Write CandidateRequest)]
    show -.->|owner follows| track[(XFollowers via core sync)]
```

## What changed in v2 (more candidates, Dec 7 2026)
- The pool is widened: several related search terms, one full-range search per term that is paged with `next_token`, and people who engaged with the owner's own posts.
- Soft signals are no longer hard cut-offs. Only a few rules still drop an account (step 3). The ratio, daily replies and keyword focus now feed a tier (A, B or C), so weaker accounts are ranked lower instead of thrown away.
- The run has a target count and a stop rule, and it reports a funnel (how many accounts were left after each step) so the owner can see what limited the list.
- Storage is unchanged: same kinds, same files, same minimum info.

## What changed in v2.1 (fixes from the Dec 7 alpha test)
- The pool now samples the **whole** window. Each term's first page shows how much time one page covers. High-volume terms are then sampled at a few time anchors per day; low-volume terms are paged straight through.
- The activity check no longer stops at the 25 cap. Heavy posters get their own search, and a batch is paged until the window start or until every account in it is seen on every day.
- Quotes come from the `get_posts_quoted_posts` tool. `quoted_post_id:` returns a 400 and is not used.
- Likers are paged with `next_token`.
- The targeted keyword check covers all promising accounts under 3 hits, in priority order, within the budget.
- Clarified: funnel counts, the test-run skip-list (it reads both `data/` and `test-data/`), the data root, and the baseline estimate (about 16 reads for the connection lists).

## What changed in v2.2 (fans, not critics, Dec 7 2026)
- New step 5a: each shortlisted account is classed **fan**, **neutral** or **critic** toward the keyword and the topic figure (Elon for `tesla`), from posts already fetched, plus at most one batched search for accounts with too little text.
- Critics are a hard drop after classification. Neutral accounts are kept but **ranked after fans within the same tier**. The tier itself is not changed, so the tier labels stay true to the keyword, ratio and activity rules.
- Spares are classified before they fill a spot.
- Each shown account gets a short stance reason in chat, for example "fan: praises FSD". Nothing new is stored in YAML.
- A possible future "likely to follow back" signal is noted, not built.

## Mode
- **Find** (the only mode): needs a keyword: the owner's, or `candidate.keyword` from settings when they give none, or one worked out from the owner's profile and posts (step 1); say which one was used. Writes one `CandidateRequest`.

## Parent and request files (shared rules)
Format rules are in [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md); they are not repeated here. Field lists are in [schema.md](../../schema.md).

- **Parent** `features/new-neighbours-candidate/data/neighbours-candidate.yaml`, kind `XNeighboursCandidate`: one per feature per X user, fixed name, no timestamp. Look it up by the label `neighbours/x-username` (the signed-in X account's username). If it is missing (first use or first enable), create it with labels `neighbours/x-username` and `neighbours/start-time` (now, `yyyy-mm-dd-hh-mm-ss`, America/Toronto), and an empty `spec.candidateRequests`.
- **Data root.** All paths under `features/new-neighbours-candidate/` are relative to the X Neighbours v4 bot folder (`bots/x-neighbours/v4/`) **in the owner's working copy** (on the owner's Mac; that local copy is the source of truth). Before the first write, confirm which working copy that is. If it is unclear (for example, more than one copy exists, or the copy is not reachable), ask the owner once and wait. Do not guess and do not write to another copy.
- **Request** `features/new-neighbours-candidate/data/candidate-request-<yyyy-mm-dd-hh-mm-ss>.yaml` (or `features/new-neighbours-candidate/test-data/candidate-request-<yyyy-mm-dd-hh-mm-ss>.yaml` for a test run), kind `CandidateRequest`: `metadata.name` equals the file name without `.yaml`. Labels: `neighbours/keyword`, `neighbours/count`, `neighbours/time`; `neighbours/stage: "alpha"` only on a bad or test run (the default is **no stage label**, meaning a good run).
- **Order of writes:** write the request file first, then append its name to the parent's `spec.candidateRequests`. Never overwrite an existing request file; a second run in the same second gets the next free second.
- Write only `features/new-neighbours-candidate/data/` (or `features/new-neighbours-candidate/test-data/` for a test run) in that working copy. It mainly reads live X; core `XPosts` files may be read for owner engagement (step 2c). Core files belong to [x-neighbours-core](../../../../x-neighbours/skills/x-neighbours-core/SKILL.md).
- Save minimum info: an account is its `id` plus a readable `username`. No scores, tiers, stance (fan, neutral, critic), display names, funnel counts, post text or read counts. Those stay in the chat.
- Test runs are read-only on X: no posting, no follow, no like, no DM.
- Test runs the owner asks for may be written under `test-data/` with their own parent; same file shapes.

**Stage label.** A request marked `neighbours/stage: "alpha"` is a bad or test run. Its accounts still count for the skip-list. Never add the label to a normal run. Set it only when the owner says a run is bad or a test.

**Not stored any more:** per-account statuses, dismiss marks, scores, tiers, reasons, CSV paths and read counts. Those stay in the chat. An account the owner already follows is found from the live lists, not from files.

## Inputs (Find)
Defaults come from the owner's [settings](../../../../x-neighbours/data/x-neighbours-settings.yaml) (`candidate` and `ratioBand`; fields and built-in defaults in the [core schema](../../../../x-neighbours/schema.md)). The finder only reads them.
- **keyword** (a phrase or OR group works; default `candidate.keyword`).
- **related terms**: extra search terms for the pool only (`candidate.relatedTerms`). Built-in for `tesla`: `FSD`, `cybertruck`, `robotaxi`, `Model Y`, `Optimus` (and hashtags such as `#Tesla` if the API treats them as distinct). For another keyword, use 2 to 4 close terms the owner names or that clearly belong to the same topic. The main keyword is always included.
- **target count**: how many accounts to return (default `candidate.count`, built-in **10**, kept small for speed; for more, the owner says "more"). The label `neighbours/count` is the number actually shown, as a string.
- **days** (activity window, default `candidate.activityDays`, built-in 3; may widen to 7 when the pool is thin, see Stop rule).
- **ratio band**: the soft band is `ratioBand.tolerancePercent` (built-in +-50% of the owner's following/follower ratio), or `following >= followers` with ratio at most `ratioBand.maxRatio` (built-in 3). The hard drop is only for very lopsided accounts (built-in: ratio above 5, or below 0.2).
- **verified only** (default off). **recent days** (default `candidate.recentDays`, built-in 14).
- **read budget**: `candidate.readBudget`, built-in 80 reads per Find run; hard stop at 120 unless the owner says otherwise.
- **exclude existing connections**: always on, for accounts the owner follows and accounts that follow the owner, unless the owner clearly asks to keep them.
- **topic figure**: the person most tied to the keyword, whose fans the owner wants as neighbours. Built-in for `tesla`: `Elon` / `Musk` (handle `@elonmusk`). Settings name it in `candidate.topicFigure` (Skill Init suggests it). For another keyword with no figure, skip the figure and judge stance toward the keyword only.
- **owner stance**: assumed **positive** (the owner likes the keyword and the topic figure) unless settings say otherwise (`candidate.ownerStance: critical`). If the owner's stance is critical, swap the fan and critic rules in step 5a.
- **sentiment filter**: on by default. The owner can turn it off for one run ("include critics").

## Find steps
0. **Skip-list from files (no X reads).** Read the parent, then every `CandidateRequest` it lists. Collect their `spec.accounts[].id`.
   - **Test runs read both folders.** A test run's skip-list is the union of the accounts in the `features/new-neighbours-candidate/data/` parent and in the `features/new-neighbours-candidate/test-data/` parent. A normal run reads its own `data/` parent, plus `test-data/` if the owner wants test suggestions skipped too.
   - Also include any `CandidateRequest` files in those folders that a parent does not list yet, and say so.
   - Skip an id suggested within the last **recent days** (by `neighbours/time`). Alpha requests count too: the owner may have seen them.
   - An id suggested longer ago than recent days, and never followed by the owner, may come back, ranked after new ids.
   - Remember **qualified-but-not-shown spares** from earlier runs in this conversation (they are not in files). Offer them first when the owner asks for "more".
   - Say how many ids are skipped and why.

1. **Owner baseline (live).**
   - `get_users_by_usernames` for the owner and `owner_ratio = following / followers`.
   - Owner's original posts from the last 7 days: `search_posts_all "from:<owner> -is:reply -is:retweet"`, or the stored `XPosts` names when the last sync is fresh.
   - **Topic from the owner (profile-grounded).** From the bio and those posts, note the owner's main topics. If the settings have no `candidate.keyword`, or the owner asks for candidates "based on my profile", pick the keyword and 2 to 4 related terms from them, and say which you used. Otherwise use the settings, and mention a strong topic the settings miss as a one-line suggestion (the owner changes settings through the core skill).
   - **Connection lists:** if `x-followers.yaml` in core was synced in the last 24 hours (`followers.lastSyncTime` in `x-sync.yaml`), use its `followers` and `following` (entries without `leftDate`) and skip the live paging below; step 6 still double-checks live.
   - **Always page the complete live following and followers lists** with `get_users_me_following` and `get_users_me_followers` (`max_results` 1000, `user.fields=id,username`) until `next_token` is absent. That is about 4 pages each, **about 16 reads** for both lists (the Dec 7 alpha test: 8 reads plus 8 for the re-pull). A big page is truncated in the tool result: follow the full-text pointer and parse the whole page. Do not call X again just because the inline result is cut; re-pull only if the full-text file is missing. Never stop early because a page overlaps a saved list. Note the fetch time and both counts.

2. **Candidate pool (wider).** Always request `expansions=author_id` and `user.fields=public_metrics,verified,description,created_at,protected`. Collect unique authors, and keep each author's posts from these searches for step 4 (free evidence).
   - **2a. Keyword searches, sampled across the whole window.** Search with `search_posts_all`, `sort_order=recency`, `max_results` 25 (at most 25 results per call), and `start_time`/`end_time` for the window. Query: `"<term> -is:retweet lang:en"` (it returns posts and replies). Results come newest first, so with `end_time` set to a past moment, a page shows the posts just before that moment.
     - **Probe.** Take one page per term with `end_time` = now. The **page span** is the time from its oldest to its newest post. On the Dec 7 alpha test, 3 pages of `tesla` covered about 3 minutes (about 1 minute per page), and 3 pages of `Model Y` covered about 1 hour.
     - **Classify.** Estimate posts per day = 25 ÷ page span. **High-volume**: 3 pages would cover less than about a third of the window (on a 3-day window, under about 1 day; roughly more than 75 posts a day). Otherwise **low-volume**.
     - **Low-volume term:** keep paging with `next_token` until `next_token` is absent or the window start is reached, at most 3 pages.
     - **High-volume term:** do not page straight back from now. Place **time anchors** at 2 moments per Toronto day in the window (for example 10:00 and 20:00 Toronto time), spread over every day. At each anchor, search the same query with `end_time` = the anchor and take 1 page (2 if that page spans under 10 minutes). This samples every day instead of only the last few minutes.
     - **Budget split for the pool:** about 18 reads in total. The main keyword gets about 6 (its probe plus anchors), and each related term gets 1 to 3. Related terms each added many new authors on Dec 7 (47 to 63 new per term), so keep all of them, with fewer anchors each.
     - Record for each term: pages read, and the time range those pages covered. Put it in the funnel note, so a thin sample is visible.
   - **2b. Topic threads.** Optional, at most 3 reads: replies to the latest keyword post of 1 to 3 large topic accounts the owner names (for example big Tesla creators) via `conversation_id:<post id>`. Their repliers are active topic people.
   - **2c. People who engaged with the owner.** Replies to the owner's recent posts (`search_posts_all` with `conversation_id:<id> -from:<owner>`). **Quotes:** use the `get_posts_quoted_posts` tool (the public `x` namespace) with `id` = the owner's post id and `expansions=author_id`, paged with `pagination_token`. Do **not** use `quoted_post_id:` in search; it returns a 400. If `get_posts_quoted_posts` is unavailable, fall back to `search_posts_all` with `url:"x.com/<owner>/status/<id>"`, which finds posts that link to the owner's post. Reposters: `get_posts_reposted_by`. Likers: the X plugin's `get_posts_liking_users` tool, with `max_results` 100. **Page the likers with `next_token`** (pass it as `pagination_token`) until it is absent, up to 3 pages per post; on Dec 7 one likers page returned 69 users and still had a `next_token`. Likers come without timestamps. Core `XPosts` day files up to 2 days old may be read instead of new X reads. These people already know the owner, so mark them `engaged_me`. Liking-users only works on the owner's own posts.
   - Drop the owner, protected accounts and obvious bots (for example a handle with long digit runs and a default bio, or the same text posted many times).
   - Drop anyone in the live following or followers sets, and every step 0 skip id (match on id only), before spending more reads.
   - Fetch missing bios with `get_users_by_usernames` (up to 100 a call).

3. **Hard drops only.** Drop an account only if:
   - it is the owner, protected, or an obvious bot;
   - it is in the live following or followers sets, or on the step 0 skip-list;
   - it has fewer than 20 followers;
   - its ratio is above 5 (follows far more than follow it) or below 0.2 (far more followers than following).
   Everything else stays in the pool and is ranked by tier in step 5.

4. **Evidence (cheap first).**
   - **Keyword focus, from posts already fetched:** count each author's own posts or replies from step 2 whose own text contains the keyword or a related term, after stripping @mentions and URLs; near-duplicate texts count once; a keyword in the bio counts as 1.
   - **Keyword focus, targeted check:** for **all** promising accounts with fewer than 3 such hits, not only those with exactly 2. Promising = in the soft ratio band, or `engaged_me`. On the Dec 7 alpha test, of the 205 accounts in `cands.json`, 118 were such accounts (12 with 2 hits, 96 with 1, 10 with 0). `prom.json` listed 141. Priority order: (1) `engaged_me`; (2) 2 hits; (3) 1 hit and in the soft ratio band; (4) 0 hits and in the soft ratio band. Work down the list until the targeted-check share of the budget is used (about 8 reads), then stop and mark the unchecked accounts "keyword not checked". Batch 3 to 5 accounts per search: `"(from:a OR from:b ...) (<keyword> OR <related terms>)"`, and page once with `next_token` if the batch is at the 25 cap. Batches of 10 hit the 25 cap and let busy posters crowd out quiet ones (seen on Dec 4).
   - **Daily activity:** for each batch of 3 to 5 accounts, run `"(from:a OR from:b ...) -is:retweet"` over the whole window (`start_time`/`end_time`), with `sort_order=recency` and `tweet.fields=author_id,created_at`. Put each post on its Toronto day and count how many days of the window the account posted or replied. Free evidence first: posts from step 2 and the keyword checks count toward active days too.
     - **Robust paging.** If the page is at the 25 cap and its oldest post is after the window start, page on with `next_token`. Stop when the oldest post reaches the window start, or when every account in the batch has been seen on every day of the window, or after 3 pages per batch.
     - **Heavy posters alone.** If one or two accounts take most of a capped page (on Dec 7, 10 of 12 activity pages were at the cap, and most covered only Dec 7), move them to their own search, one account per read: `"from:<a> -is:retweet"` over the window, paged the same way.
     - **Per-day fallback.** If after that an account is still unknown for a day, run one search for that account on that Toronto day (`start_time`/`end_time` = that day), if the budget allows. An account whose days are still unknown is **not** counted as inactive; keep it in its tier by the days that are known, and say "activity partly checked".
     - Budget for activity: about 12 reads.

5. **Tiers (rank, don't discard).**
   - **Tier A:** at least 3 keyword or related-term hits, AND active on every day of the window, AND in the soft ratio band.
   - **Tier B:** at least 2 hits, AND active on at least `days - 1` days, AND ratio between 0.2 and 5.
   - **Tier C:** at least 1 hit in the account's **own post or reply text** (a bio mention alone does not count; the owner rejected accounts with no real keyword posts on Dec 4), AND active on at least 1 day, AND ratio between 0.2 and 5.
   - Within a tier, score:
     - +3 `shared_me` (reposted or quoted the owner); +2 `liked_me` or replied to the owner (+1 more for 3 or more, capped).
     - +2 when the ratio is within +-20% of the owner's; +1 when in the soft band.
     - +2 for 10 or more keyword hits, +1 for 5 to 9.
     - +1 keyword in the bio; +1 for 3 or more replies a day.
     - An account found only through a related term (FSD, Cybertruck and so on) gets no penalty. Say which term found it in the reason.
     - -1 for an id suggested before (older than recent days).
   - Sort by tier (A, then B, then C), then score, then keyword hits, then followers. Step 5a then puts fans before neutral accounts within each tier.

5a. **Sentiment: fans, not critics (Find only).**
   - **Who:** the shortlist for step 6 (about 1.5 times the target count) **and** the spares behind it, so a spare is classified before it fills a spot.
   - **Text used (free first):** the account's own posts and replies already fetched in steps 2 and 4 that mention the keyword or a related term, plus its posts that mention the topic figure (for tesla: `Elon`, `Musk`, `@elonmusk`), plus the bio.
   - **One cheap extra search (at most 1 read per run):** if some shortlisted or spare accounts have fewer than 2 such posts, run **one** batched search `"(from:a OR from:b ...) (Elon OR Musk)"` (use the topic figure's terms) over the window, with `sort_order=recency`, batches of 3 to 5 handles inside the 1,024-character query limit. Skip it if the budget is tight.
   - **Fan:** mostly positive toward the keyword or the topic figure: praise, excitement, ownership pride, defending them, recommending products or features. Example reason: "fan: praises FSD".
   - **Critic:** mostly negative: insults, "boneheaded", "failed", "scam", calls for lawsuits, telling others to sell, mocking the figure or the product. Example: on the Dec 7 test run, @TesObs was shown but is a critic ("why is @elonmusk so fuking boneheaded?", "Time to gather 3% of retailers to sue Elon and Tesla"). The spare @GilesAloha leaned critical ("purposely let them build xAI outside of Tesla to appease Elon?").
   - **Neutral:** mixed, informational or unclear, or too little text to tell. A neutral account is **kept**, not dropped.
   - Judge the account's own words after stripping @mentions and URLs. Anger at a third party, or one mild complaint next to several positive posts, does not make a critic. If unsure, choose neutral.
   - **Drop critics** (hard drop after classification), unless the sentiment filter is off. Refill the open spots from the next spares, which must already be classified; if not, classify them first with the same rules.
   - **Ranking:** within each tier, fans come before neutral accounts. Tiers are not changed. Order: tier (A, B, C), then stance (fan, then neutral), then score, then keyword hits, then followers.
   - The stance and its short reason stay in the chat only. They are not written to YAML.

6. **Live double-check (required).** Take about 1.5 times the target count, so there are spares. Use the complete live sets from step 1 if they were fully paged in this run; otherwise (or if time has passed) page both lists to the end again. Drop any id in either set. `get_users_by_usernames` and the public `x` tools refuse `connection_status`; for up to 10 leftovers the X plugin's `search_users` with `query` `@handle`, `max_results` 3, `user.fields=connection_status,username` works. Match on id. Fill gaps from spares and check them the same way. Say the check was live, with the time and list counts.

7. **Stop rule.**
   - Stop looking when the checked list, after critics are dropped, has at least the target count, or the read budget is used.
   - If there are fewer than the target count after the first pass, widen once, in this order: (1) add time anchors for high-volume terms, or one more page for low-volume terms; (2) add one or two related terms; (3) widen `days` to 7; (4) include Tier C. (Tier C already counts as qualified; this step only allows showing Tier C accounts to fill the target.)
   - If still short, show what was found. Say how many and which step limited it (from the funnel). Do not lower the hard drops in step 3.

## Output and write
- Reply in chat first: numbered links `[Name (@handle)](https://x.com/handle)`, the tier, the stance with a short reason (for example "fan: praises FSD", "neutral: mostly news"), keyword hit count and a sample post link; mark repeats; mark `engaged_me`. Do not list dropped critics unless the owner asks. While searching, and in the result lines, keep chat plain and short (GB-07), for example "Looking for new neighbours on X…"; no internal tool, mode or file names.
- **Funnel**, one line: pool authors from searches / after connections and skip-list / after hard drops / Tier A / Tier B / Tier C / shown. Also reads used.
  - **Qualified** = Tier A + Tier B + Tier C. Tier C counts as qualified; say how many qualified.
  - **Shown** = the accounts actually sent to the owner in this reply (the number in `neighbours/count`). Qualified minus shown = spares.
  - Add the pool sampling note: per term, pages read and the time range covered.
  - **Sentiment line**, for example: "sentiment: fans N, neutral N, critics dropped N". If some accounts could not be classified for lack of text, count them as neutral and say how many.
- If more accounts qualified than were shown, say how many spares there are and offer them.
- Then write `candidate-request-<time>.yaml` (`time` = now): labels `neighbours/keyword` (the main keyword as written, lowercase), `neighbours/count` (number shown), `neighbours/time`; `spec.accounts` in rank order, each `id` and `username`, **exactly** the accounts shown (not the spares). Add its name to `spec.candidateRequests`. Nothing found: write nothing.

**Menu at the bottom.** When the list is shown (chat summary and Page link sent), without ending the turn, immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat, with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?"), so the owner never has to type "home" or ask for the menu.

## Notes
- X read limits: 1,000 a day, 30 a minute, 25 results per call. Budget: 80 reads per Find run, hard stop at 120. Planned split: connection lists about 16 (owner profile and posts 1 to 2), pool sampling about 18, engagement about 6, targeted keyword about 8, activity about 12, sentiment 0 to 1, the live re-pull in step 6 about 16 if the step 1 lists are stale, otherwise 0. If the re-pull is needed, trim the pool and activity shares first. The Dec 7 alpha test used 62 reads.
- X does not show mutual followers, so "shared connections" is approximated by replies, reposts, quotes and likes on the owner's posts.
- Real account ids belong in the owner's private data, not a public repo.
- **Follow-backs** are not checked here. They show up in the core `XFollowers` data after the owner follows a candidate; an earlier "likely to follow back" idea can be built later from that data.
- Any `SendQuestion` card this skill shows (questions, pickers, offers, confirmations) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
