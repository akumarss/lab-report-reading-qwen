# Results

Both models answered the same 76 pages with the same prompt. A page counts as right only if every code, value, unit and range is right. Layout of the JSON is scored separately.

| | Untuned | Tuned |
|---|---:|---:|
| Pages fully right | 41 of 76 | **66 of 76** |
| Answers that were clean JSON | 0 of 76 | **75 of 76** |

Tuning fixed 26 pages and broke 1. One more page, 25, was wrong before and got more mistakes after.

## Mistakes by type

These counts come from the notebook, which knows the older and pending results on every page.

| Mistake | Before | After |
|---|---:|---:|
| Copied an older result | 10 | **0** |
| Listed a pending test | 17 | **1** |
| Wrong test name | 4 | 2 |
| Missed test | 11 | 9 |
| Wrong value | 18 | 8 |
| Wrong unit or range | 9 | 2 |

## The main weakness: AST and ALT

SGOT is an older name for AST, and SGPT for ALT. Six of the ten pages still wrong print one or both with dots.

![A drawn report with S.G.O.T. and S.G.P.T. on neighbouring rows](images/sgot_sgpt_swap.png)

*S.G.O.T. is 18 and S.G.P.T. is 15 in the latest column. The model returned AST 15 and ALT 18, before and after tuning.*

- **Five test pages print both dotted names beside an extra results column.** The tuned model swapped AST and ALT on all five: pages 18, 25, 27, 29 and 35.
- **Two test pages print both names without older results** (39 and 40). The tuned model got both right.
- **On page 33** it answered `sgot`, which is not one of our codes.

**Likely cause:** the drawn training pages printed "SGOT (AST)" and "SGPT (ALT)", with the modern name as a hint. The bare names appeared only in the test. We have not yet trained again to confirm this.

These numbers are valid JSON and look normal, so a schema check cannot catch a swap.

## Why "missed test" barely fell

All 9 remaining missed tests come from page 25. The model did read all nine values, but it left out the reference ranges. Our scorer needs five items per row, so it dropped every row. Two of those values were also the swapped AST and ALT.

## The four Indian pages still wrong

| Page | What happened |
|---|---|
| 46 | An AST result was named ALT |
| 58 | Added a range for HbA1c that was not printed. This is the page tuning broke |
| 67 | Listed a test with no result, instead of leaving it out |
| 68 | Wrote the TSH unit as `ulU/ml` instead of `uIU/ml` |

All raw answers are in [remaining_mistakes.md](../results/remaining_mistakes.md).

## What this does not show

- How the model does on photos of real reports.
- Whether a second training run would score the same. We trained once.
- Whether a larger model or a better prompt would do as well.
