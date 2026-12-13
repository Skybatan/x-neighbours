# X Neighbours core data flow

Core data lives in `x-neighbours/data/` and is written only by the [x-neighbours-core](../skills/x-neighbours-core/SKILL.md) skill:

- `x-posts-<yyyy-mm-dd>.yaml` (kind `XPosts`): one file per day of the owner's posts, with who replied, quoted, liked and reposted each post in its first 24 hours.
- `x-followers.yaml` (kind `XFollowers`): who follows the owner and whom the owner follows, with the day a sync first saw each relationship (and when it ended).
- `x-sync.yaml` (kind `XSync`): when each sync last ran, how far back posts are stored, and the owner's answer about a history load.
- `x-neighbours.yaml` (kind `XNeighbours`): the owner's hand-picked Good Neighbours list (id, username, optional display name `name`, addedDate).
- `x-neighbours-settings.yaml` (kind `XNeighboursSettings`): the owner's defaults. Read by every skill, written only by the core skill (mode D).

Feature folders only keep request logs. How the features relate to each other is in [features/README.md](../../features/README.md).

## 0. First run (new owner) and update (existing owner)

The [getting-started](../../skills/x-neighbours-getting-started/SKILL.md) skill sends a new owner to [Orientation](../../features/new-neighbours-orientation/skills/x-neighbours-orientation/SKILL.md) and an existing owner on a newer version to [Update](../../features/new-neighbours-update/skills/x-neighbours-update/SKILL.md). Every start ends on the **Home menu**: a time-of-day greeting and the List of the seven functions, waiting for the owner to choose; each function opens its own Page. For a new owner, [Skill Init](../../features/new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) reads the profile and posts behind the menu and tailors the settings.

```mermaid
flowchart TD
    startNode([Owner opens the bot]) --> known{Settings or setup<br/>state already stored?}
    known -->|no| orient[[Orientation]]
    known -->|yes| newer{Newer version than<br/>the last release note seen?}
    newer -->|yes| update[[Update:<br/>quick release note]]
    newer -->|no| catchUp[Quiet catch-up sync only if<br/>posts.lastSyncTime missing or 60 min or older]
    orient --> home{{Home menu:<br/>greeting + List, wait}}
    orient --> seed[Core modes A and E:<br/>seed posts and followers]
    seed --> init[[Skill Init: profile + 50-100 posts]]
    init --> modeD[Core mode D:<br/>accepted settings]
    update -.->|offer if never ran| init
    update --> history{History load?}
    history -->|schedule or now| modeF[[Core mode F, at night]]
    history -->|not now| home
    modeF --> home
    catchUp --> home
    home --> page[[Chosen function<br/>on its own Page]]
    page --> home
```


## 1. Daily sync and catch-up (posts and followers)

One daily sync (the `daily-sync` routine at `sync.hour`) plus a catch-up when a conversation starts, **only if `posts.lastSyncTime` is missing or 60 minutes old or older**. Never hourly polling. **1-hour YAML cache (rule [DATA-08](../../rules/data.md#data-08-1-hour-local-yaml-cache-for-24-hour-data)):** before any X call that loads or refreshes 24-hour posts or engagement, read `posts.lastSyncTime` first. If it is less than 60 minutes old and the owner did not explicitly ask to force-refresh, skip mode A completely (0 X API calls) and every 24-hour loader (24h Report, Portal, Picture Day, Honor Roll, Orientation) reads the stored local YAML. Only the first call when it is missing or 60 minutes old or older runs mode A and stamps `posts.lastSyncTime` = now, so later functions within the hour run from YAML. Engagement is pulled only for posts younger than 24 hours, plus one final pull when a post turns 24 hours old (the 24-hour rule).

```mermaid
flowchart TD
    trigger([Daily routine or<br/>conversation start]) --> stale{posts.lastSyncTime missing or<br/>60 min or older, or explicit refresh?}
    stale -->|no| done([Use stored data])
    stale -->|yes| followersSync[Mode E: page followers<br/>and following]
    followersSync --> diff[Add new ids with firstSeenDate,<br/>mark leftDate on unfollows]
    diff --> postsSync[Mode A: pull new original posts]
    postsSync --> young{Post younger than 24 h,<br/>or just turned 24 h?}
    young -->|yes| pull[Pull replies, quotes,<br/>likers, reposters]
    young -->|no| skipOld[Not pulled again]
    pull --> merge{postId + account id<br/>already listed?}
    merge -->|no| add[(Add to the day file)]
    merge -->|yes| skipDup[Skip duplicate]
    add --> stamp[(Set lastSyncTime in x-sync)]
    skipDup --> stamp
    skipOld --> stamp
```

## 2. History load (only with the owner's yes)

Older posts are loaded only after the owner agrees. The bot warns that it may take time and use part of the plan's usage and the daily X read limit, and suggests running it at night as a one-time routine.

```mermaid
flowchart TD
    offer([Orientation, Update, or a report<br/>that needs older days]) --> warn[Warn: time, usage, X read limit;<br/>suggest night, history.hour]
    warn --> answer{Owner's answer}
    answer -->|schedule tonight| routine[[One-time history-load routine]]
    answer -->|run now| run[Mode F: walk back day by day]
    answer -->|not now| declined[(x-sync: history.status declined)]
    routine --> run
    run --> limit{Read limit or<br/>400 reads reached?}
    limit -->|yes| partial[(x-sync: partial,<br/>resume next run)]
    limit -->|no| finished[(x-sync: done,<br/>storedFrom moved back)]
```

## 3. Reports read stored YAML only

Reports never call X. They pick posts by **post time** and read each post's stored engagement. Within 60 minutes of `posts.lastSyncTime` they (and any catch-up they might ask for) use the cached YAML with 0 X API calls (DATA-08). The 24h Report builds its neighbours chart straight from the day files; Portal reads stored YAML only too: v4 shows `Display Name (@handle) ↗` from the stored optional `name` and loads no profile pictures.

```mermaid
flowchart LR
    posts[(XPosts day files)] --> summary[[Core mode C: summary step]]
    neighbours[(XNeighbours list)] --> summary
    posts --> periodReport[24h Report<br/>24 h Page: neighbours chart]
    summary --> portal[Portal<br/>Last 24h Neighbours]
    neighbours --> portal
    summary --> pictureDay[Picture Day]
    summary --> honorRoll[Honor Roll]
    followersFile[(XFollowers)] --> audit[Follower Audit]
    followersFile --> candidates[Find Following]
    liveFollowing[Live following list<br/>with connection status] -.-> ghost[Ghost Neighbours]
```

## 4. Pick neighbours for a feature: summary or manual list

Picture Day and Honor Roll let the owner choose where the people come from (`features[<name>].source`, saved on the request as `neighbours/source`). Portal always has both: the Good Neighbours list (section 1, on top) and the 24-hour summary (section 2, Last 24h Neighbours, at the bottom), shown as `Display Name (@handle) ↗` links only.

```mermaid
flowchart TD
    ask[Feature asks for neighbours] --> source{neighbours/source}
    source -->|summary| window[Pick the window by post time]
    window --> read[Read the day files<br/>of posts made in the window]
    read --> tally[Tally likes, reposts,<br/>replies, quotes per account id]
    tally --> score[Score with the settings weights,<br/>sort, take top N]
    source -->|manual| list[Read x-neighbours.yaml]
    list --> order[Order by engagement<br/>or by addedDate]
    score --> build[Build the feature output]
    order --> build
    build --> log[(Write the feature request log)]
```

## Notes

- Likes and reposts have no time from the X API; replies and quotes do. Windows are by post time, so a post made in the window brings all its stored engagement.
- Nothing is totalled in the core files. Counts and ranks are worked out when a feature runs.
- Follow-backs are worked out from `XFollowers` (an id in both lists), never stored, and never checked by a separate feature.
