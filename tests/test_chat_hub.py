#!/usr/bin/env python3
"""The chat report is a visual menu: card, four tiles, quick row."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import chat_hub
import good_neighbours
import picture_day_page
import x_neighbours as xn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SAMPLE = {
    "title": "Nov 25 – Dec 2",
    "stats": {
        "posts": 432, "originals": 53, "my_replies": 379, "replies_back": 327,
        "quotes": 7, "likes": 950, "reposts": 24, "people": 437, "new_faces": 213,
        "good_active": 41, "good_total": 42, "needs_reply": 72,
        "top_fans": ["Mike Kelley"],
    },
    "thank_intent": "https://x.com/intent/post?text=Thanks",
    "footer": chat_hub.FOOTER,
}
SAMPLE["fallback_line"] = chat_hub.fallback_line(SAMPLE["stats"])
URLS = {
    "period": "https://x.ai/p/1", "newsletter": "https://x.ai/p/2",
    "picture": "https://x.ai/p/3", "honor": "https://x.ai/p/4",
}


def run_report(out, windows="week"):
    cmd = [
        sys.executable, os.path.join(ROOT, "x_neighbours.py"),
        "--config", os.path.join(ROOT, "config.example.json"),
        "--handle", "fewcreator", "--user-id", "800001",
        "--data", os.path.join(ROOT, "examples", "few"),
        "--good-neighbours", os.path.join(ROOT, "examples", "few", "good_neighbours.json"),
        "--out", out, "--now", "2026-11-04T18:00:00Z", "--windows", windows,
    ]
    result = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


class TextTest(unittest.TestCase):
    def test_numbers_come_first_then_four_tiles_then_quick_row(self):
        text = chat_hub.build_text(SAMPLE, URLS)
        self.assertTrue(text.startswith("**Period Report · Nov 25 – Dec 2**"))
        positions = [
            text.index("432 posts"),
            text.index("[Period Report]"),
            text.index("[Good Neighbours Newsletter]"),
            text.index("[Neighbours Picture Day]"),
            text.index("[Community Honor Roll]"),
            text.index("[Replies]"),
            text.index("[Post it]"),
        ]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("(https://x.ai/p/4)", text)
        self.assertIn("437 people (213 new)", text)
        self.assertIn("41/42 good neighbours", text)
        self.assertIn("72 replies need an answer", text)
        self.assertTrue(text.rstrip().endswith("Nothing was posted. This is just for you."))

    def test_each_tile_links_to_its_own_page(self):
        text = chat_hub.build_text(SAMPLE, URLS)
        self.assertIn("[Period Report](https://x.ai/p/1)", text)
        self.assertIn("[Good Neighbours Newsletter](https://x.ai/p/2)", text)
        self.assertIn("[Neighbours Picture Day](https://x.ai/p/3)", text)
        self.assertIn("[Community Honor Roll](https://x.ai/p/4)", text)
        self.assertIn("[Edit list](https://x.ai/p/2)", text)
        self.assertIn("[Post it](https://x.com/intent/post?text=Thanks)", text)

    def test_a_missing_page_is_not_linked_and_says_why(self):
        urls = dict(URLS, newsletter=None, honor=None)
        text = chat_hub.build_text(SAMPLE, urls)
        self.assertNotIn("[Good Neighbours Newsletter]", text)
        self.assertNotIn("[Community Honor Roll]", text)
        self.assertNotIn("[Edit list]", text)
        self.assertIn("Good Neighbours Newsletter (say who to add to start)", text)
        self.assertIn("Community Honor Roll (opt in to unlock)", text)

    def test_no_cap_caveat_and_no_wall_of_prose(self):
        text = chat_hub.build_text(SAMPLE, URLS)
        self.assertNotIn("only shows 20", text)
        self.assertNotIn("20 people", text)
        self.assertLessEqual(len(text.splitlines()), 10)
        self.assertLess(len(text), 900)

    def test_fallback_line_for_missing_data(self):
        stats = dict(SAMPLE["stats"], new_faces=None, good_active=None, needs_reply=0)
        line = chat_hub.fallback_line(stats)
        self.assertIn("437 people ·", line)
        self.assertNotIn("new)", line)
        self.assertNotIn("good neighbours", line)
        self.assertTrue(line.endswith("no replies waiting"))

    def test_period_title(self):
        zone = xn.owner_zone("America/Toronto")
        now = datetime(2026, 12, 2, 14, 0, tzinfo=timezone.utc)
        week = datetime(2026, 11, 25, 14, 0, tzinfo=timezone.utc)
        day = datetime(2026, 12, 1, 14, 0, tzinfo=timezone.utc)
        self.assertEqual(chat_hub.period_title("week", week, now, "Last 7 days", zone), "Nov 25 – Dec 2")
        self.assertEqual(chat_hub.period_title("day", day, now, "Last 24 hours", zone), "Last 24 hours")


class CardTest(unittest.TestCase):
    def test_card_is_a_phone_width_png(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            path = chat_hub.render_card(SAMPLE, os.path.join(tmp, "card.png"))
            image = Image.open(path)
            self.assertEqual(image.width, 1080)
            self.assertGreater(image.height, 1500)
            self.assertLess(image.height, 2200)
            locked = chat_hub.render_card(
                SAMPLE, os.path.join(tmp, "locked.png"),
                links={"period": True, "newsletter": False, "picture": True, "honor": False})
            with open(path, "rb") as a, open(locked, "rb") as b:
                self.assertNotEqual(a.read(), b.read())

    def test_icons_exist_for_every_tile(self):
        for _key, icon, _title in chat_hub.TILES:
            self.assertTrue(os.path.isfile(os.path.join(chat_hub.ICON_DIR, icon + ".png")), icon)
        for _key, icon, _label in chat_hub.QUICK:
            self.assertTrue(os.path.isfile(os.path.join(chat_hub.ICON_DIR, icon + ".png")), icon)

    def test_tile_names_are_the_four_functions(self):
        self.assertEqual(
            [title for _k, _i, title in chat_hub.TILES],
            ["Period Report", "Good Neighbours Newsletter",
             "Neighbours Picture Day", "Community Honor Roll"])


class ReportRunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="xn-hub-")
        cls.output = run_report(cls.tmp, "day,week")

    def test_report_writes_the_hub_numbers(self):
        hub = self.output["week"]["hub"]
        with open(hub["model"], encoding="utf-8") as fh:
            model = json.load(fh)
        stats = model["stats"]
        self.assertEqual(stats["replies_back"], self.output["week"]["replies"])
        self.assertEqual(stats["likes"], self.output["week"]["likes"])
        self.assertEqual(stats["good_total"], 3)
        self.assertEqual(stats["good_active"], 3)
        self.assertEqual(stats["needs_reply"], 2)
        self.assertEqual(stats["posts"], stats["originals"] + stats["my_replies"])
        self.assertEqual(model["fallback_line"], hub["fallback_line"])

    def test_picture_day_has_its_own_page(self):
        info = self.output["week"]["picture_day_page"]
        self.assertEqual(info["page_title"], "Neighbours Picture Day")
        with open(info["page_canvas"], encoding="utf-8") as fh:
            canvas = fh.read()
        self.assertIn(info["picture_asset"], canvas)
        self.assertIn("<Image", canvas)
        self.assertIn("Post your thank-you", canvas)
        self.assertNotIn("Flowers", canvas)

    def test_cli_prints_text_and_card(self):
        hub = self.output["week"]["hub"]["model"]
        cmd = [
            sys.executable, os.path.join(ROOT, "chat_hub.py"),
            "--hub", hub, "--out", self.tmp,
            "--period-url", "https://x.ai/p/1", "--picture-url", "https://x.ai/p/3",
        ]
        result = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)
        payload = json.loads(result.stdout)
        self.assertEqual(len(payload["images"]), 1)
        self.assertTrue(os.path.getsize(payload["images"][0]) > 0)
        self.assertIn("[Period Report](https://x.ai/p/1)", payload["text"])
        self.assertIn("Community Honor Roll (opt in to unlock)", payload["text"])

    def test_welcome_tour_has_no_hub(self):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [
                sys.executable, os.path.join(ROOT, "x_neighbours.py"),
                "--config", os.path.join(ROOT, "config.example.json"),
                "--handle", "fewcreator", "--user-id", "800001",
                "--data", os.path.join(ROOT, "examples", "few"),
                "--out", tmp, "--now", "2026-11-04T18:00:00Z", "--first-run",
            ]
            result = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)
            first = json.loads(result.stdout)["first"]
            self.assertNotIn("hub", first)
            self.assertNotIn("picture_day_page", first)

    def test_no_picture_leaves_no_picture_day_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [
                sys.executable, os.path.join(ROOT, "x_neighbours.py"),
                "--config", os.path.join(ROOT, "config.example.json"),
                "--handle", "fewcreator", "--user-id", "800001",
                "--data", os.path.join(ROOT, "examples", "few"),
                "--out", tmp, "--now", "2026-11-04T18:00:00Z", "--windows", "day",
                "--no-picture",
            ]
            result = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)
            day = json.loads(result.stdout)["day"]
            self.assertIn("hub", day)
            self.assertNotIn("picture_day_page", day)

    def test_picture_day_model_needs_a_thanks_block(self):
        self.assertIsNone(picture_day_page.build_model({"blocks": []}))


class GoodNeighboursCapTest(unittest.TestCase):
    def _file(self, count):
        folder = tempfile.mkdtemp(prefix="xn-gn-")
        path = os.path.join(folder, "good_neighbours.json")
        rows = [
            {"id": str(1000 + i), "username": f"user{i}", "name": f"User {i}", "added": "2026-11-01"}
            for i in range(count)
        ]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"version": 1, "neighbours": rows}, fh)
        return path

    def test_forty_two_good_neighbours_all_load(self):
        path = self._file(42)
        self.assertEqual(len(xn.load_good_neighbours(path)), 42)
        self.assertEqual(len(good_neighbours.load(path)), 42)

    def test_the_newsletter_page_lists_everyone(self):
        import good_neighbours_page
        people = xn.load_good_neighbours(self._file(42))
        model = good_neighbours_page.build_model(people, [])
        listed = model["sections"][1]["items"]
        self.assertEqual(len(listed), 42)
        self.assertTrue(model["summary"].startswith("42 people"))

    def test_the_list_holds_a_hundred(self):
        path = self._file(100)
        self.assertEqual(len(xn.load_good_neighbours(path)), 100)
        self.assertEqual(good_neighbours.CAP, 100)
        self.assertEqual(xn.GOOD_NEIGHBOURS_CAP, 100)

    def test_a_hundred_and_first_is_refused(self):
        path = self._file(100)
        code = good_neighbours.cmd_add(path, "newperson", "99999", "New Person")
        self.assertEqual(code, 2)
        self.assertEqual(len(good_neighbours.load(path)), 100)

    def test_the_old_twenty_person_wording_is_gone(self):
        for name in ("README.md", "skills/x-neighbours/SKILL.md", "RULES.md",
                     "good_neighbours.py"):
            with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("at most 20 people", text.lower().replace("\n", " "), name)
            self.assertNotIn("(20)", text, name)


class RunbookTest(unittest.TestCase):
    def test_the_runbook_sends_the_hub(self):
        with open(os.path.join(ROOT, "skills", "x-neighbours", "SKILL.md"), encoding="utf-8") as fh:
            skill = fh.read()
        self.assertIn("chat_hub.py", skill)
        self.assertIn("picture_day_page", skill)
        self.assertIn("--honor-url", skill)
        self.assertIn("report card on top, four big function tiles", skill)
        with open(os.path.join(ROOT, "skills", "x-neighbours-community", "SKILL.md"), encoding="utf-8") as fh:
            community = fh.read()
        self.assertIn("--honor-url", community)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "docs", "chat-report-example.md")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "docs", "chat-report-mock.png")))


if __name__ == "__main__":
    unittest.main()
