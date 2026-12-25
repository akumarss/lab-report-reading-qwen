"""Rescore the saved answers and list every page that is still wrong. Needs no GPU and no model.

python3 src/analyze.py
"""
import json
from pathlib import Path

from make_test_pages import test_pages
from scoring import mistakes, parse

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "runs/full"
TRAPS = ("india", "previous", "dates", "change", "pending", "names", "public")


def load(name):
    return [json.loads(line) for line in (RUN / f"{name}.jsonl").read_text().splitlines()]


def pages(answers):
    """The made-up pages know their older and pending results. For the other 30 pages only the right rows were saved."""
    drawn = test_pages()
    for i, p in enumerate(drawn):
        assert json.loads(json.dumps(p["rows"])) == answers[i]["gold"], f"page {i} was drawn differently"
    return drawn + [{"trap": a["trap"], "rows": a["gold"], "older": {}, "pending": []} for a in answers[len(drawn):]]


def score():
    before, after = load("before"), load("after")
    test = pages(before)
    return test, before, after, [[mistakes(p, a["raw"]) for p, a in zip(test, rs)] for rs in (before, after)]


def main():
    test, before, after, (mb, ma) = score()
    traps = {}
    for t in TRAPS:
        ids = [i for i, p in enumerate(test) if p["trap"] == t]
        traps[t] = {"pages": len(ids), "right_before": sum(not mb[i] for i in ids), "right_after": sum(not ma[i] for i in ids)}
    out = {
        "pages": len(test),
        "right_before": sum(not m for m in mb), "right_after": sum(not m for m in ma),
        "fixed": sum(bool(b) and not a for b, a in zip(mb, ma)), "broken": sum(bool(a) and not b for b, a in zip(mb, ma)),
        "clean_json_before": sum(parse(r["raw"])[1] for r in before), "clean_json_after": sum(parse(r["raw"])[1] for r in after),
        "by_trap": traps,
    }
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/summary.json").write_text(json.dumps(out, indent=2) + "\n")

    md = ["# Every page the tuned model still gets wrong", "",
          "Made by `python3 src/analyze.py` from the saved answers in `runs/full/`. Page numbers start at 0.", "",
          "Pages 46 to 69 use Indian readings. Their older and pending results were not saved, so an extra test on them is listed as \"invented\", "
          "although it may have been pending on the page.", ""]
    for i, m in enumerate(ma):
        if not m:
            continue
        md += [f"## Page {i} ({test[i]['trap']})", ""]
        if i < 46:
            md += [f"![Test page {i}](../data/test_pages/{i:02d}_{test[i]['trap']}.jpg)", ""]
        for label, ms in (("Before tuning", mb[i]), ("After tuning", m)):
            md += [f"**{label}**", ""] + ([f"- {k}: `{c}`, {d}" for k, c, d in ms] or ["- all correct"]) + [""]
        md += ["Raw answer after tuning:", "", "```json", after[i]["raw"], "```", ""]
    (ROOT / "results/remaining_mistakes.md").write_text("\n".join(md))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        log = [(h["step"], h["loss"]) for h in json.loads((RUN / "log_history.json").read_text()) if "loss" in h]
        fig, ax = plt.subplots(figsize=(8, 3.5))
        ax.plot(*zip(*log), color="#257de0", lw=2)
        ax.set_ylim(0); ax.set_xlabel("Training step")
        ax.set_title("Round 2 training error (loss): lower is better", loc="left", fontsize=12)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        fig.tight_layout(); fig.savefig(ROOT / "docs/images/loss_curve.png", dpi=150)
    except ImportError:
        print("matplotlib is not installed, so the loss curve was not redrawn")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
