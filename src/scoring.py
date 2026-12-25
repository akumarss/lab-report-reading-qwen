"""The prompt, the test codes and the scoring rules. Same code as section 3 of the notebook."""
import json, re

LOINC = {"6690-2": "wbc", "789-8": "rbc", "718-7": "hemoglobin", "4544-3": "hematocrit", "787-2": "mcv", "785-6": "mch", "786-4": "mchc",
         "788-0": "rdw", "777-3": "platelets", "770-8": "neutrophils", "736-9": "lymphocytes", "5905-5": "monocytes", "713-8": "eosinophils",
         "706-2": "basophils", "2345-7": "glucose", "3094-0": "urea_nitrogen", "2160-0": "creatinine", "2951-2": "sodium", "2823-3": "potassium",
         "2075-0": "chloride", "2028-9": "bicarbonate", "17861-6": "calcium", "1920-8": "ast", "1742-6": "alt", "6768-6": "alp",
         "1975-2": "total_bilirubin", "1751-7": "albumin", "2885-2": "total_protein", "2093-3": "total_cholesterol", "2571-8": "triglycerides",
         "2085-9": "hdl", "2089-1": "ldl"}
CODES = list(LOINC.values()) + ["urea", "uric_acid", "hba1c", "tsh", "direct_bilirubin", "vldl"]

PROMPT = f"""Read this lab report and return one JSON object only, on one line:
{{"tests": [[code, value, unit, low, high], ...]}}
One entry per test, in the order printed.
code: one of {", ".join(CODES)}
value: the patient's current result as a number. Use a dot for decimals and remove thousands separators.
unit: as printed
low, high: the reference range as numbers, or null for a limit that is not printed
If there are several results for a test, use only the current one. If the columns are dated, use the latest date.
Ignore older results and change columns. If the current result is not ready, leave the test out. Never guess."""


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False)


def num(x):
    if x is None or isinstance(x, bool):
        return None
    try:
        return float(str(x).strip())
    except ValueError:
        return None


def norm_unit(u):
    """Treat 10^3/uL, 10*3/uL and 10\u00b3/\u00b5L as the same unit."""
    u = str(u or "").casefold().replace("\u00b5", "u").replace("\u03bc", "u").replace("\u00b3", "3").replace("\u2076", "6")
    return re.sub(r"[\s*^x.]", "", u)


def parse(raw):
    """Return ({code: (value, unit, low, high)}, clean). Lenient, so the untuned model is not failed for extra text."""
    raw = raw.split("</think>")[-1].strip()
    clean, obj = True, None
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        clean, start = False, raw.find("{")
        if start >= 0:
            try:
                obj, _ = json.JSONDecoder().raw_decode(raw[start:])
            except json.JSONDecodeError:
                obj = None
    rows = obj.get("tests") if isinstance(obj, dict) else None
    if not isinstance(rows, list):
        # Read each row by itself, so a wrong closing bracket does not fail the page
        clean, rows = False, []
        for m in re.findall(r'\[\s*"[^\[\]]*\]', raw):
            try:
                rows.append(json.loads(m))
            except json.JSONDecodeError:
                pass
    out = {}
    for r in rows:
        if isinstance(r, dict):  # also accept objects instead of short rows
            r, clean = [r.get(k) for k in ("code", "value", "unit", "low", "high")], False
        if isinstance(r, list) and len(r) == 5:
            out.setdefault(str(r[0]).strip().casefold(), (num(r[1]), str(r[2] or ""), num(r[3]), num(r[4])))
        else:
            clean = False
    return out, clean


def mistakes(page, raw):
    """Compare one answer with the page and name every mistake: [(kind, code, detail)]"""
    gold, _ = parse(dumps({"tests": page["rows"]}))
    pred, _ = parse(raw)
    extra = {c: p for c, p in pred.items() if c not in gold}
    out = []
    for c, (v, u, lo, hi) in gold.items():
        if c not in pred:
            # The same value under another name means the test was read but mislabelled
            twin = next((e for e, p in extra.items() if e not in page["pending"] and p[0] == v and norm_unit(p[1]) == norm_unit(u)), None)
            if twin:
                extra.pop(twin)
                out.append(("wrong test name", c, f"called it {twin}"))
            else:
                out.append(("missed test", c, f"should be {v:g}"))
            continue
        pv, pu, plo, phi = pred[c]
        if pv != v:
            older = pv in [float(x) for x in page["older"].get(c, [])]
            out.append(("copied an older result" if older else "wrong value", c, f"wrote {pv}, should be {v:g}"))
        elif norm_unit(pu) != norm_unit(u) or (plo, phi) != (lo, hi):
            out.append(("wrong unit or range", c, f"wrote {pu} {plo} to {phi}, should be {u} {lo} to {hi}"))
    for c, p in extra.items():
        out.append(("listed a pending test", c, f"wrote {p[0]}") if c in page["pending"] else ("invented a test", c, f"wrote {p[0]}"))
    return out


def summary(pages, answers):
    n_rows = sum(len(p["rows"]) for p in pages)
    all_m = [mistakes(p, a["raw"]) for p, a in zip(pages, answers)]
    bad_rows = sum(k not in ("listed a pending test", "invented a test") for m in all_m for k, _, _ in m)
    return {"pages": len(pages), "pages right": sum(not m for m in all_m) / max(len(pages), 1), "rows right": 1 - bad_rows / max(n_rows, 1)}
