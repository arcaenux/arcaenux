import os
import sys
import unittest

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
        out = build.render([("2026-01-02T00:00:00Z", "dace", "<img src=x> [a](http://b) @someone", "https://ok")])
        for bad in ("<img", "[a]", "@someone"):
            self.assertNotIn(bad, out)

    def test_insert_only_touches_the_list(self):
        page = "a\n<!-- log:start -->\nold\n<!-- log:end -->\nb\n"
        self.assertEqual(build.insert(page, "new"), page.replace("old", "new"))
        with self.assertRaises(SystemExit):
            build.insert("no markers", "new")


if __name__ == "__main__":
    unittest.main()
