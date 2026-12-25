# Data

| Source | Training pages | Test pages | In this repo |
|---|---:|---:|---|
| Made-up reports, drawn by `src/draw_reports.py` | 340 | 46 | The 46 test pages |
| [NidaanKosha-100k](https://huggingface.co/datasets/ekacare/NidaanKosha-100k-V1.0), real Indian readings | 250 | 24 | Right answers only, inside `runs/full/*.jsonl` |
| [MedExtract](https://huggingface.co/datasets/AdrianPerez3/medextract-synthetic-lab-reports-starter), synthetic Spanish reports | 30 | 6 | Right answers only, inside `runs/full/*.jsonl` |

`test_pages/answers.jsonl` has one line per picture: the right rows, the older results on the page and the pending tests.

## How the pages are made

- **Made-up pages:** names, values and labs are invented. Test pages use fonts, column orders, headings and test spellings kept out of training.
- **Indian pages:** the test name, value, unit and range are real. The layout, and which older result sits beside which current one, are made up. Rows on one page can come from different reports, so no page shows one person's results.
- **Spanish pages:** cropped to the header and the first 6 to 10 rows.

The notebook downloads both public datasets and rebuilds the pages.

## Licences

- **NidaanKosha:** CC BY-SA 4.0. Credit Eka Care and share anything made from it under the same licence.
- **MedExtract:** CC BY 4.0. Credit Adrian Perez. LOINC codes keep their own terms.

**Never add real patient reports to this repo.**
