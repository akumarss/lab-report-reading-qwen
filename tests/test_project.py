"""Fast checks that need no GPU and no model.

python3 -m unittest discover tests
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from analyze import score
from scoring import mistakes, parse

PAGE = {"rows": [["ast", 18, "U/L", None, 35]], "older": {"ast": [38]}, "pending": ["alt"]}


def answer(*rows):
    return json.dumps({"tests": list(rows)})


class Scoring(unittest.TestCase):
    def kinds(self, *rows):
        return [m[0] for m in mistakes(PAGE, answer(*rows))]

    def test_right_answer(self):
        self.assertEqual(self.kinds(["ast", 18, "U/L", None, 35]), [])

    def test_each_mistake_gets_its_name(self):
        self.assertEqual(self.kinds(["ast", 38, "U/L", None, 35]), ["copied an older result"])
        self.assertEqual(self.kinds(["ast", 7, "U/L", None, 35]), ["wrong value"])
        self.assertEqual(self.kinds(["sgot", 18, "U/L", None, 35]), ["wrong test name"])
        self.assertEqual(self.kinds(["ast", 18, "U/L", None, 35], ["alt", 9, "U/L", None, 45]), ["listed a pending test"])
        self.assertEqual(self.kinds(), ["missed test"])

    def test_a_wrong_bracket_does_not_fail_the_page(self):
        rows, clean = parse('{"tests": [["ast", 18, "U/L", null, 35]}')
        self.assertEqual(rows["ast"][0], 18)
        self.assertFalse(clean)

    def test_rows_without_a_range_are_dropped(self):
        # Known limit of the scoring. It is why page 25 counts as nine missed tests
        self.assertEqual(parse('{"tests": [["ast", 18, "U/L"]]}')[0], {})


class PublishedResults(unittest.TestCase):
    def test_saved_answers_give_the_published_score(self):
        _, before, _, (mb, ma) = score()
        self.assertEqual((len(before), sum(not m for m in mb), sum(not m for m in ma)), (76, 41, 66))


if __name__ == "__main__":
    unittest.main()
