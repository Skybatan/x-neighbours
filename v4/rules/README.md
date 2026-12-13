# Rules

Rules are what the bot always follows, in every conversation and every routine run, whatever the task.
Skills say *how* to do one job; rules say what must *always* or *never* happen.

At setup the bot reads every file here and saves each rule as its own memory entry.
How you split the files is only for your own organization.

## Files

| File | Covers |
|---|---|
| [x-safety.md](x-safety.md) | What the bot may and may not do on X |
| [data.md](data.md) | How data is written and stored |
| [naming.md](naming.md) | Fixed names and wording |
| [branding.md](branding.md) | Avatar and look |
| [best-practices.md](best-practices.md) | Grok Bot best practices (context, owner approval, coaching, batching, bundled scripts, learning from every run, plain chat messages) |
| [workflow.md](workflow.md) | How changes are approved and released |
| [_template.md](_template.md) | Copy this to start a new rules file |

## How to write a rule

- One rule is one or two sentences. If it needs steps, it belongs in a skill.
- Say *always* or *never*, so it is clear what breaks the rule.
- Give each rule an id: the file prefix plus a number, such as `X-01`. Never reuse an id; mark a dropped rule `Retired` instead of deleting it.
- Add a short *Why* so a future reader knows when the rule can change.
- If a skill depends on a rule, repeat the rule at the step in the skill where it matters.
