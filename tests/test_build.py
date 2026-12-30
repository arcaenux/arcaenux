import os
import sys
import unittest
import xml.dom.minidom

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build


class BuildTest(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(build.parse("feat(library): add panel"), ("feat", "add panel"))
        self.assertEqual(build.parse("Feat/stage 7b semantic links"), ("feat", "semantic links"))
        self.assertEqual(build.parse("Fixes the door"), (None, "Fixes the door"))

    def test_pick_is_newest_first_and_shares_space(self):
        rows = [(f"2026-01-{d:02d}", repo, "x y", "u") for repo, d in (("a", 1), ("a", 9), ("a", 8), ("b", 2))]
        self.assertEqual([(r[1], r[0][-2:]) for r in build.pick(rows)], [("a", "09"), ("a", "08"), ("b", "02")])

    def test_titles_cannot_inject_markup(self):
        row = ("2026-01-02T00:00:00Z", "dace", '"><img src=x> <script>&', 'https://ok/"><b>')
        for out in (build.card(row), build.render([row]).replace("<img src=\"./assets", "")):
            for bad in ("<img src=x", "<script", "<b>"):
                self.assertNotIn(bad, out)
        xml.dom.minidom.parseString(build.card(row))

    def test_long_titles_stay_inside_the_card(self):
        out = build.card(("2026-01-02T00:00:00Z", "dace", "word " * 60, "u"))
        self.assertEqual(out.count('font-size="21"'), 2)
        self.assertIn("...", out)

    def test_streaks(self):
        days = lambda *n: [(f"2026-01-{i:02d}", c) for i, c in enumerate(n, 1)]
        got = lambda *n: (build.summarise(days(*n))["streak"], build.summarise(days(*n))["longest"])
        self.assertEqual(got(1, 1, 1, 0, 2, 3), (2, 3))
        self.assertEqual(got(1, 0, 2, 3, 0), (2, 2))  # today is still open
        self.assertEqual(got(1, 2, 0, 0), (0, 2))
        self.assertEqual(got(0), (0, 0))

    def test_panel_is_valid_with_any_numbers(self):
        for n in (0, 1, 400):
            days = [(f"2026-{m:02d}-{d:02d}", n) for m in (1, 2, 3) for d in range(1, 29)]
            for wide in (True, False):
                xml.dom.minidom.parseString(build.panel(days, wide))

    def test_insert_only_touches_the_list(self):
        page = "a\n<!-- log:start -->\nold\n<!-- log:end -->\nb\n"
        self.assertEqual(build.insert(page, "new"), page.replace("old", "new"))
        with self.assertRaises(SystemExit):
            build.insert("no markers", "new")


if __name__ == "__main__":
    unittest.main()
