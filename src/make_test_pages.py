"""Redraw the 46 made-up test pages of round 2 with their right answers.

python3 src/make_test_pages.py
"""
import json
from pathlib import Path

from draw_reports import TEST, draw_set

TEST_MIX = dict(previous=10, dates=10, change=8, pending=8, names=10)  # as in the notebook
OUT = Path(__file__).resolve().parent.parent / "data/test_pages"


def test_pages():
    return draw_set(TEST_MIX, TEST, seed=12)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "answers.jsonl").open("w") as f:
        for i, p in enumerate(test_pages()):
            name = f"{i:02d}_{p['trap']}.jpg"
            p["image"].convert("RGB").save(OUT / name, quality=88)
            f.write(json.dumps({"page": i, "image": name, "trap": p["trap"], "tests": p["rows"],
                                "older_results": p["older"], "pending": p["pending"]}) + "\n")
    print("Wrote 46 pages to", OUT)
