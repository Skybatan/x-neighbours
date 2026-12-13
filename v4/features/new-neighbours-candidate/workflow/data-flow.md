# Find Following data flow

How the [x-keyword-neighbour-finder](../skills/x-keyword-neighbour-finder/SKILL.md) skill finds 10 candidates, and how a follow is tracked afterwards by the core data. Fields: [schema.md](../schema.md).

## 1. Where the topic comes from

The keyword, related terms, topic figure and stance are settings that [Skill Init](../../new-neighbours-skill-init/skills/x-neighbours-skill-init/SKILL.md) suggested from the owner's profile and posts (at start, or when the owner asks to refresh). When they are missing, the finder works them out from the bio and the last 7 days of posts.

```mermaid
flowchart LR
    profile[Owner bio and posts] --> orient[[Skill Init]]
    orient --> settings[(Settings: candidate keyword,<br/>relatedTerms, topicFigure, ownerStance)]
    settings --> finder[[x-keyword-neighbour-finder]]
    profile -.->|no keyword set| finder
```

## 2. One Find run

```mermaid
flowchart TD
    skip[(Skip-list from earlier<br/>CandidateRequests)] --> baseline[Owner baseline: ratio,<br/>connections from XFollowers or live]
    baseline --> pool[Pool: keyword + related terms,<br/>time anchors over the whole window]
    pool --> engaged[Add people who engaged<br/>with the owner's posts]
    engaged --> drops[Hard drops]
    drops --> evidence[Keyword hits, daily activity]
    evidence --> tiers[Tier A, B, C and score]
    tiers --> stance{Stance}
    stance -->|critic| refill[Drop and refill from spares]
    stance -->|fan first, then neutral| live[Live double-check]
    refill --> live
    live --> show[Show 10, offer spares]
    show --> write[(candidate-request-time.yaml<br/>+ parent list)]
```

## 3. After the owner follows someone

There is no follow-back check in this feature. The core followers sync records follows and follow-backs.

```mermaid
sequenceDiagram
    participant O as Owner
    participant B as Bot
    participant X as X API
    participant C as Core XFollowers
    B-->>O: 10 candidates with links
    O->>X: Follows some of them (on X)
    B->>X: Daily followers sync (core mode E)
    X-->>B: Following and followers lists
    B->>C: Add to following with firstSeenDate
    Note over B,C: A follow-back is an id in both lists
    B-->>O: "2 candidates followed you back"
```

## Notes

- Only the accounts shown are stored, as id plus username, in rank order.
- Test runs write under `test-data/` and read both parents for the skip-list.
