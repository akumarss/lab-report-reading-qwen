# Model card: lab report reading adapter

| | |
|---|---|
| Type | LoRA adapter, 32,464,896 numbers, 65 MB |
| Base model | `unsloth/Qwen3.5-4B` (Qwen3.5-4B, Apache 2.0) |
| Location | [`runs/full/adapter/`](../runs/full/adapter) |
| Runs with | Unsloth or PEFT. Tested through `notebooks/round2_kaggle.ipynb` only |
| Input | One lab report picture and the exact prompt in `src/scoring.py` |

## The file here is a smaller copy

The original adapter is 130 MB, which is over GitHub's 100 MB file limit. The copy here stores the same numbers in 16-bit instead of 32-bit. The rounding changes the weights by about 0.02% overall.

**The published scores come from the original file.** We have not scored the smaller copy. To check it, attach `runs/full` without `after.jsonl` and run the notebook.

SHA-256 of the original: `039cfc58657349725c293a92fc333e5059b9b3b13ffa349ae5819ed6b5d105bf`

## Use it for

Learning how fine-tuning changes a vision model, and trying ideas for reading documents.

## Do not use it for

- Real patient reports, diagnosis or any medical decision.
- Any result that a person will not check against the page.

## Known problems

- Swaps AST and ALT on pages that print "S.G.O.T." and "S.G.P.T." beside older results.
- Can leave out reference ranges, or add one that is not printed.
- Knows only 38 test codes.
- Never tested on photos of real reports.

## Trained on

340 made-up pages, 250 pages with real Indian readings (NidaanKosha, CC BY-SA 4.0) and 30 Spanish pages (MedExtract, CC BY 4.0). See [data](../data/README.md).
