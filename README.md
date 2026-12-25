# Lab report reading: fine-tuning Qwen3.5-4B on a free GPU

Fine-tunes a small open vision model to read a lab report picture and return JSON. The goal is to fix real **reading** mistakes, such as reporting last visit's result as today's. It trains on a free Colab or Kaggle T4 GPU.

![Pages read fully right and mistakes by type, before and after tuning](runs/full/before_after.png)

> **This is a learning demo, not a medical device.** The tuned model still made a mistake on 10 of 76 test pages, and it often swaps AST and ALT when a page prints "S.G.O.T." and "S.G.P.T.". Do not use it on real patient reports.

## Results

Both models got the same prompt and the same 76 unseen, computer-drawn pages.

| Test pages | Pages | Right before | Right after |
|---|---:|---:|---:|
| Readings from real Indian reports | 24 | 16 | **20** |
| Older result beside the current one | 10 | 7 | **10** |
| Result columns headed only by dates | 10 | 6 | **9** |
| Extra "change" column | 8 | 3 | **6** |
| Pending tests | 8 | 0 | **5** |
| Look-alike test names | 10 | 3 | **10** |
| Spanish reports, no trap | 6 | 6 | 6 |
| **All** | **76** | **41** | **66** |

**What to know before trusting these numbers**

- **No real report photos were tested.** The Indian readings are real, but every page was drawn by code.
- **AST and ALT still get swapped.** See [the main weakness](docs/RESULTS.md#the-main-weakness-ast-and-alt).
- **Most groups have only 8 to 10 pages,** so one page moves a score by 10 points or more.
- **There was one training run.** The Kaggle run reused its adapter and answers, so it is not a second confirmation.

Full details: [results](docs/RESULTS.md) · [every remaining mistake](results/remaining_mistakes.md) · [training](docs/TRAINING.md) · [data](data/README.md) · [model card](docs/MODEL_CARD.md)

## The task

The model returns one short row per test: `[code, value, unit, low, high]`.

![A test page with three dated result columns](data/test_pages/10_dates.jpg)

The prompt lists every rule: use only the current result, ignore older results and change columns, and leave a test out if its result is not ready. The untuned model still broke those rules.

## Quick start

### Check the results (any computer, no GPU)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover tests
.venv/bin/python src/analyze.py          # rescores the saved answers
.venv/bin/python src/make_test_pages.py  # redraws the 46 made-up test pages
```

### Use the trained adapter on Kaggle

1. Upload the `runs/full` folder to Kaggle as a private dataset.
2. Import `notebooks/round2_kaggle.ipynb` and attach that dataset with **Add Input**.
3. Choose **GPU T4 x2** (not P100) and turn **Internet on**. This needs a phone-verified account.
4. For your own pictures, set `TRY_OWN` and `OWN_DIR` in section 12. Use made-up or public samples only.
5. Click **Run All**. The notebook finds the adapter and skips training. Our run took under 9 minutes.

### Train it yourself

Run the same notebook without attaching `runs/full`. Set `QUICK = True` first for a short trial. The full training took about 27 minutes on a T4, plus about 15 minutes to score each model.

## How it works

```mermaid
flowchart LR
    A[Made-up reports<br/>drawn by code] --> D[620 training pages]
    B[NidaanKosha<br/>real Indian readings] --> D
    C[MedExtract<br/>Spanish reports] --> D
    D --> E[Train LoRA adapter<br/>Unsloth + TRL]
    E --> F[Score tuned model]
    G[76 unseen test pages] --> H[Score untuned model]
    G --> F
    H --> I[Name every mistake]
    F --> I
```

## What is in the repo

```text
notebooks/
  round1_colab.ipynb                first try: mostly fixed the JSON format
  round2_colab_with_outputs.ipynb   the run that trained the adapter
  round2_kaggle.ipynb               clean version to run yourself
  round2_kaggle_with_outputs.ipynb  the finished Kaggle run
runs/full/
  adapter/                          the trained adapter (65 MB) and its settings
  before.jsonl, after.jsonl         every raw answer, untuned and tuned
  log_history.json                  loss at each of the 155 steps
  trainer_state.json                the trainer's own record
  before_after.png                  the chart above
src/                                prompt, scoring, page drawing, analysis
data/test_pages/                    the 46 made-up test pages with answers
results/                            summary and every remaining mistake
docs/                               results, training log, model card, images
tests/                              checks that run without a model
```

**Left out on purpose:** the base model, its tokenizer, optimizer checkpoints, and the pages made from the two public datasets. The notebook rebuilds those pages.

## Next steps

1. Add training pages that print bare "SGOT" and "SGPT" beside older results.
2. Draw new test pages, because these have now been studied.
3. Test on [Eka Care's de-identified Indian reports](https://huggingface.co/datasets/ekacare/medical_records_parsing_validation_set). Access must be approved first, and it is for testing only.
4. Compare with a few examples in the prompt, and with forced JSON output.

## Credits and licences

- **Base model:** [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B), Apache 2.0, loaded from `unsloth/Qwen3.5-4B`.
- **Training:** [Unsloth](https://github.com/unslothai/unsloth) and [TRL](https://github.com/huggingface/trl), using [LoRA](https://arxiv.org/abs/2106.09685) (Hu et al., 2021).
- **Indian readings:** [NidaanKosha-100k](https://huggingface.co/datasets/ekacare/NidaanKosha-100k-V1.0) by Eka Care, CC BY-SA 4.0. We cleaned the readings, mixed them across reports and drew them on new pages. The saved answers and notebook pictures that contain them stay under CC BY-SA 4.0.
- **Spanish reports:** [MedExtract](https://huggingface.co/datasets/AdrianPerez3/medextract-synthetic-lab-reports-starter) by Adrian Perez, CC BY 4.0. We cropped the pages. LOINC codes keep their own terms.
