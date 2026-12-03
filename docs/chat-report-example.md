# Chat report example

The Period Report chat message is a visual menu, not a paragraph. It has three layers, top to bottom:

1. **Report card.** The period and the headline numbers.
2. **Four big tiles.** Period Report, Good Neighbours Newsletter, Neighbours Picture Day, Community Honor Roll. Each opens its own Page.
3. **Quick row.** Four small icons: Replies, Top fans, Edit list, Post it.

![The chat report as it looks in a chat](chat-report-mock.png)

A chat picture is not tappable. So the same three layers repeat under the picture as short links, in the same order. The numbers sit in one plain line for anyone who cannot see the picture.

## The message text

These are the sample numbers (a 7-day report). The links are placeholders.

```markdown
**Period Report · Nov 25 – Dec 2**
432 posts · 327 replies back · 950 likes · 24 reposts · 437 people (213 new) · 41/42 good neighbours · 72 replies need an answer

📊 [Period Report](https://x.ai/page/period-report) · 💌 [Good Neighbours Newsletter](https://x.ai/page/newsletter)
📸 [Neighbours Picture Day](https://x.ai/page/picture-day) · 🏅 [Community Honor Roll](https://x.ai/page/honor-roll)

💬 [Replies](https://x.ai/page/period-report) · 🌟 [Top fans](https://x.ai/page/period-report) · ✏️ [Edit list](https://x.ai/page/newsletter) · 📮 [Post it](https://x.com/intent/post?text=Thank%20you%2C%20neighbours)
Nothing was posted. This is just for you.
```

The picture (`report_week_card.png`, 1080 px wide) goes in the same message. Its numbers: 432 posts (53 posts and quotes, 379 replies), 327 replies back, 950 likes, 24 reposts, 437 people (213 new faces), 41 of 42 good neighbours active, 72 replies need an answer.

## Where each tile goes

| Tile | Opens |
| --- | --- |
| Period Report | The Period Report Page (`report_<window>.canvas.tsx`) |
| Good Neighbours Newsletter | The Newsletter Page (`good_neighbours.canvas.tsx`) |
| Neighbours Picture Day | The Picture Day Page (`picture_day_<window>.canvas.tsx`): the picture and the thank-you link |
| Community Honor Roll | The Honor Roll Page (`community_page.py`), community mode only |

| Quick icon | Opens |
| --- | --- |
| Replies | The Period Report Page (its Replies section) |
| Top fans | The Period Report Page (its Flowers section) |
| Edit list | The Newsletter Page (your list). The ⭐ Add card stays in the chat |
| Post it | The thank-you link. It opens the X composer with the words. It does not attach the picture |

A Page has no anchors, so Replies and Top fans open the top of the Period Report.

## When a tile has no Page

The tile is dimmed and says why, and the text line has no link:

- **Good Neighbours Newsletter**: the list is empty. “Say who to add to start.”
- **Community Honor Roll**: community mode is off. “Opt in to unlock.”
- **Neighbours Picture Day**: no picture was drawn (`--no-picture`). “Ask me to make one.”

## How it is made

```bash
python3 x_neighbours.py --now <T> --windows week --good-neighbours <path> --state <state path>
# write the Pages, keep each url, then:
python3 chat_hub.py --hub report_week_hub.json --out <dir> \
  --period-url <url> --newsletter-url <url> --picture-url <url> --honor-url <url>
```

`x_neighbours.py` writes `report_<window>_hub.json` (the numbers) and the Picture Day Page. `chat_hub.py` draws the card with Pillow in about a second and prints `text` and `images`. The icons are in `assets/brand/icons/`. `assets/brand/source/icons.py` draws them. `assets/brand/source/chat_report_mock.py` redraws the mock above.

The welcome tour keeps its short line and the Page link. It does not use this message.
