---
name: x-neighbours-feedback
description: "Use when the owner picks Feedback (Share an idea or bug report) on the More… card, or wants to send an idea, feature request, bug report or general feedback about X Neighbours: asks what they want to share, drafts a clean GitHub issue for Skybatan/x-neighbours, shows the preview and waits for explicit confirmation, then submits it through the GitHub connector or CLI when connected, or gives a one-click pre-filled New Issue link when not. Logs a FeedbackRequest and always ends with the 5-button Home menu card."
---

# Feedback

**Feedback** lets the owner tell the X Neighbours project what they like, what is broken, or what they wish it did. It turns what the owner says into a clean GitHub issue for [Skybatan/x-neighbours](https://github.com/Skybatan/x-neighbours), and **never submits anything without the owner's explicit yes**. It is opened from the **More…** card (**Feedback** — Share an idea or bug report). Fields: [schema.md](../../schema.md).

**Read-only on X: never post, reply, like, repost, follow, DM, or sign in to x.com.** Feedback makes no X calls.

## Flow

From the owner's words to a confirmed GitHub issue, then the menu.

```mermaid
flowchart TD
    start([More… → Feedback]) --> ask["Ask: what idea, feature request<br/>or bug do you want to share?<br/>(optional type card: Feature idea /<br/>Bug report / General feedback /<br/>Back to Main Menu)"]
    ask --> draft[Draft GitHub issue:<br/>Title, Type/Labels, Body<br/>no private data]
    draft --> preview["Show preview + confirmation card:<br/>Submit / Edit / Back to Main Menu"]
    preview -->|Edit| draft
    preview -->|Back to Main Menu| home
    preview -->|Submit| gh{GitHub connector or CLI<br/>connected?}
    gh -->|yes| submit[[Create issue in<br/>Skybatan/x-neighbours]] --> link[Show live issue link]
    gh -->|no| prefilled[Show one-click pre-filled<br/>New Issue link]
    link --> log[(Write FeedbackRequest,<br/>append to neighbours-feedback.yaml)]
    prefilled --> log
    log --> home{{"Home menu card at the bottom<br/>+ next-step prompt"}}
```

## Reads and writes
- **Reads (files):** earlier `data/feedback-request-*.yaml` in this folder, to avoid drafting the same feedback twice.
- **Writes:** `data/feedback-request-<yyyy-mm-dd-hh-mm-ss>.yaml` and the parent `data/neighbours-feedback.yaml`, in the owner's data folder `/workspace/x-neighbours-data/<x-username>/features/new-neighbours-feedback/data/` (rule DATA-07 in [rules/data.md](../../../../rules/data.md)).
- **Writes (GitHub):** one issue in `Skybatan/x-neighbours`, only after the owner confirms the preview.
- Format rules are in [yaml-resource-storage](../../../../skills/yaml-resource-storage/SKILL.md).

## Steps
1. **Parent.** Look up `data/neighbours-feedback.yaml`, or create it with `neighbours/x-username`, `neighbours/start-time` and an empty `spec.feedbackRequests`.
2. **Ask.** Ask warmly what idea, feature request or bug they want to share, for example "What would you like to share about X Neighbours — an idea, a feature request, or a bug?" If a type picker card is shown first, use **Feature idea**, **Bug report**, **General feedback**, and **Back to Main Menu** as the last option. The owner may also just type; work out the type from their words. Ask one short follow-up only if something needed is missing (for a bug: what happened and what they expected).
3. **Draft the issue.** Write a clean, concise GitHub issue:
   - **Title:** short and specific, for example "Portal: put the Page link at the start of the chat line".
   - **Type/Labels:** `enhancement` for a feature idea, `bug` for a bug report, or none for general feedback.
   - **Body:** for an idea, *What* and *Why*; for a bug, *What happened*, *What I expected* and *Steps to reproduce* when known; plus the bot version from `bot.yaml`.
   - **Privacy:** never include private data, tokens, passwords, email addresses, the owner's data files, or other people's private details. Mention other accounts only by public `@handle` when it is essential to the report.
4. **Preview and confirm.** Show the draft (Title, Type/Labels, Body), on its own Page when the runtime can make one, otherwise in chat. Then ask with a card (`SendQuestion`): **Submit** (`style: "primary"`), **Edit**, and **Back to Main Menu** (last; also cancels). Change the draft and show it again on **Edit**. Submit nothing until the owner explicitly confirms.
5. **Submit.**
   - **GitHub connected** (a GitHub connector or an authenticated `gh` CLI): create the issue in `Skybatan/x-neighbours` with the confirmed title, body and labels, and show the live issue link.
   - **GitHub not connected:** give a one-click pre-filled link so the owner can submit it themselves: `https://github.com/Skybatan/x-neighbours/issues/new?title=<url-encoded title>&body=<url-encoded body>` (add `&labels=<label>` when there is a label). Say in one line that GitHub is not connected here, so one click opens the issue ready to submit.
   - If submitting fails, say so in one line and fall back to the pre-filled link.
6. **Log.** Write `data/feedback-request-<time>.yaml` with `neighbours/type`, `neighbours/status` (`submitted` or `draft-link`), `neighbours/time`, `spec.title`, and `spec.issueUrl` (submitted) or `spec.draftIssueUrl` (draft link). Append its name to `spec.feedbackRequests`. A cancelled run writes nothing.
7. **Menu at the bottom.** Send one line with the issue link or the pre-filled link, without ending the turn, then immediately show the tappable 5-button Home menu card (`SendQuestion`, the same 5 buttons, `allowCustom: true`) at the bottom of the chat with a warm next-step prompt that varies naturally (for example "What should we check next?", "Want to jump into something else?" or "Anything else on the block I can help with?").

## Rules
- Never create a GitHub issue without the owner's explicit confirmation of the preview.
- Never put private data, tokens or other people's private details in an issue.
- Read-only on X, always.
- Store only the type, status, title and link; never the issue body.
- The bot **always** ends every function run and every reply by showing the tappable 5-button Home menu card at the bottom of the chat.
- Any `SendQuestion` card this skill shows (type picker, confirmation) ends with a **Back to Main Menu** button as its last option; tapping it immediately shows the 5-button Home menu card ([features/README.md](../../../README.md#home-menu)).
