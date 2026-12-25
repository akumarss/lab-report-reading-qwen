"""Draws the made-up lab reports. Same code as section 4 of the notebook."""
import re

from scoring import CODES

import random
from pathlib import Path
import cv2, matplotlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = Path(matplotlib.get_data_path()) / "fonts/ttf"
TRAIN, TEST = 0, 1

# code: (training names, test names, unit, low, high, decimals). None = limit not printed
TESTS = {
    "hemoglobin": (["Haemoglobin", "Hb", "Hemoglobin (Hb)"], ["HGB", "Haemoglobin, Whole Blood"], "g/dL", 13.0, 17.0, 1),
    "wbc": (["Total WBC Count", "WBC", "Total Leucocyte Count"], ["TLC", "White Cell Count"], "/cumm", 4000, 11000, 0),
    "rbc": (["RBC Count", "Total RBC"], ["Red Blood Cells", "Erythrocyte Count"], "million/cumm", 4.5, 5.5, 2),
    "hematocrit": (["PCV", "Haematocrit"], ["HCT", "Packed Cell Volume"], "%", 40, 50, 1),
    "mcv": (["MCV", "Mean Corpuscular Volume"], ["M.C.V."], "fL", 83, 101, 1),
    "mch": (["MCH", "Mean Corpuscular Hb", "Mean Cell Haemoglobin"], ["M.C.H."], "pg", 27, 32, 1),
    "mchc": (["MCHC", "Mean Corpuscular Hb Conc.", "Mean Cell Hb Concentration"], ["M.C.H.C."], "g/dL", 31.5, 34.5, 1),
    "rdw": (["RDW", "RDW-CV"], ["Red Cell Distribution Width"], "%", 11.6, 14.0, 1),
    "platelets": (["Platelet Count", "Platelets"], ["PLT", "Thrombocyte Count"], "/cumm", 150000, 410000, 0),
    "neutrophils": (["Neutrophils", "Polymorphs"], ["Neut %", "Segmented Neutrophils"], "%", 40, 80, 0),
    "lymphocytes": (["Lymphocytes"], ["Lymph %"], "%", 20, 40, 0),
    "monocytes": (["Monocytes"], ["Mono %"], "%", 2, 10, 0),
    "eosinophils": (["Eosinophils"], ["Eos %"], "%", 1, 6, 0),
    "basophils": (["Basophils"], ["Baso %"], "%", 0, 2, 0),
    "glucose": (["Glucose, Fasting", "Fasting Blood Sugar", "Blood Sugar (F)"], ["FBS", "Plasma Glucose Fasting"], "mg/dL", 70, 100, 0),
    "hba1c": (["HbA1c", "Glycated Haemoglobin"], ["Glycosylated Hb (A1c)"], "%", 4.0, 5.6, 1),
    "urea": (["Blood Urea", "Urea", "Serum Urea"], ["Urea, Plasma"], "mg/dL", 17, 43, 0),
    "urea_nitrogen": (["BUN", "Blood Urea Nitrogen", "Urea Nitrogen (BUN)"], ["Urea Nitrogen, Serum"], "mg/dL", 7, 20, 1),
    "creatinine": (["Serum Creatinine", "Creatinine"], ["S. Creat", "Creatinine, Serum"], "mg/dL", 0.67, 1.17, 2),
    "uric_acid": (["Uric Acid"], ["S. Urate (Uric Acid)"], "mg/dL", 3.5, 7.2, 1),
    "sodium": (["Sodium", "Serum Sodium"], ["Na+"], "mmol/L", 136, 146, 0),
    "potassium": (["Potassium", "Serum Potassium"], ["K+"], "mmol/L", 3.5, 5.1, 1),
    "chloride": (["Chloride", "Serum Chloride"], ["Cl-"], "mmol/L", 101, 109, 0),
    "bicarbonate": (["Bicarbonate"], ["HCO3-"], "mmol/L", 22, 29, 0),
    "calcium": (["Calcium, Total", "Serum Calcium"], ["Total Ca"], "mg/dL", 8.8, 10.6, 1),
    "ast": (["SGOT (AST)", "AST", "Aspartate Aminotransferase", "Aspartate Transaminase (AST)"], ["Aspartate Transaminase", "S.G.O.T."], "U/L", None, 35, 0),
    "alt": (["SGPT (ALT)", "ALT", "Alanine Aminotransferase", "Alanine Transaminase (ALT)"], ["Alanine Transaminase", "S.G.P.T."], "U/L", None, 45, 0),
    "alp": (["Alkaline Phosphatase", "ALP"], ["Alk. Phos."], "U/L", 30, 120, 0),
    "total_bilirubin": (["Bilirubin Total", "Total Bilirubin", "S. Bilirubin (Total)"], ["T. Bili"], "mg/dL", 0.3, 1.2, 2),
    "albumin": (["Albumin", "Serum Albumin"], ["Alb"], "g/dL", 3.5, 5.2, 1),
    "total_protein": (["Total Protein", "Protein, Total"], ["T. Protein"], "g/dL", 6.6, 8.3, 1),
    "total_cholesterol": (["Total Cholesterol", "Cholesterol, Total"], ["Serum Cholesterol"], "mg/dL", None, 200, 0),
    "triglycerides": (["Triglycerides", "Serum Triglycerides"], ["TG"], "mg/dL", None, 150, 0),
    "hdl": (["HDL Cholesterol", "HDL", "Cholesterol - HDL"], ["HDL-C"], "mg/dL", 40, None, 0),
    "ldl": (["LDL Cholesterol", "LDL Cholesterol (Calc.)", "LDL"], ["LDL-C"], "mg/dL", None, 100, 0),
    "vldl": (["VLDL Cholesterol", "VLDL"], ["VLDL-C"], "mg/dL", None, 30, 0),
    "direct_bilirubin": (["Bilirubin Direct", "Direct Bilirubin", "S. Bilirubin (Direct)"], ["D. Bili"], "mg/dL", None, 0.3, 2),
    "tsh": (["TSH", "TSH (Ultrasensitive)"], ["Thyroid Stimulating Hormone"], "\u00b5IU/mL", 0.55, 4.78, 2),
}
assert set(TESTS) == set(CODES)
GROUPS = [("COMPLETE BLOOD COUNT", CODES[:14]), ("KIDNEY FUNCTION TEST", ["urea", "urea_nitrogen", "creatinine", "uric_acid", "sodium", "potassium", "chloride", "bicarbonate", "calcium"]),
          ("LIVER FUNCTION TEST", ["total_bilirubin", "direct_bilirubin", "ast", "alt", "alp", "total_protein", "albumin"]), ("LIPID PROFILE", ["total_cholesterol", "triglycerides", "hdl", "ldl", "vldl"]),
          ("DIABETES AND THYROID", ["glucose", "hba1c", "tsh"])]
LABS = (["Sample Diagnostics", "Demo Path Lab", "Model Clinical Laboratory"], ["Example Health Labs", "Specimen Test Centre"])
FONTS = ([("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"), ("STIXGeneral.ttf", "STIXGeneralBol.ttf")], [("DejaVuSerif.ttf", "DejaVuSerif-Bold.ttf"), ("DejaVuSansMono.ttf", "DejaVuSansMono-Bold.ttf")])
LOOKALIKES = [["ast", "alt"], ["urea", "urea_nitrogen"], ["mch", "mchc"], ["hdl", "ldl", "vldl"], ["total_bilirubin", "direct_bilirubin"]]
# Column orders per trap: (training, test). "now" is the current result, "old" the older one
ORDERS = {
    "plain": ([["name", "now", "unit", "range"], ["name", "now", "range", "unit"]], [["name", "range", "now", "unit"]]),
    "previous": ([["name", "now", "old", "unit", "range"], ["name", "old", "now", "unit", "range"], ["name", "unit", "old", "now", "range"]],
                 [["name", "old", "now", "range", "unit"], ["name", "range", "old", "now", "unit"]]),
    "change": ([["name", "old", "now", "change", "unit", "range"], ["name", "now", "change", "old", "unit", "range"]],
               [["name", "old", "change", "now", "unit", "range"], ["name", "change", "old", "now", "range", "unit"]]),
}
ORDERS["pending"], ORDERS["names"] = ORDERS["previous"], ORDERS["plain"]
HEADS = {"name": (["Test Name", "Test"], ["Investigation"]), "now": (["Result", "Current", "Present Result"], ["Observed Value", "This Visit"]),
         "old": (["Previous", "Prev. Result", "Earlier Result"], ["Last Visit", "Prior Value"]), "change": (["Change", "Diff."], ["Delta"]),
         "unit": (["Unit"], ["Units"]), "range": (["Reference Range", "Normal Range"], ["Bio. Ref. Interval"])}
NOT_READY = (["Pending", "--", "In process"], ["Awaited", "To follow"])
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
COLOURS = (["#1a3c8b", "#7a1f1f", "#222222"], ["#0b6b4f", "#5a2a82"])


def indian(n):
    """245000 -> 2,45,000"""
    s = str(int(n))
    head, tail = s[:-3], s[-3:]
    return ",".join(re.findall(r"\d{1,2}(?=(?:\d\d)*$)", head) + [tail]) if head else tail


def show(x, dec, commas):
    if dec == 0 and x >= 1000 and commas:
        return indian(x)
    return f"{x:.{dec}f}"


def show_range(lo, hi, dec, commas, style):
    f = lambda x: show(x, dec, commas)
    if lo is None:
        return [f"< {f(hi)}", f"Up to {f(hi)}", f"0-{f(hi)}"][style] if style < 2 else f"Less than {f(hi)}"
    if hi is None:
        return f"> {f(lo)}" if style < 2 else f"More than {f(lo)}"
    return [f"{f(lo)} - {f(hi)}", f"{f(lo)}-{f(hi)}", f"[{f(lo)} to {f(hi)}]"][style]


def date_text(y, m, d, style):
    return [f"{d:02d}/{m:02d}/{y}", f"{d:02d}-{m:02d}-{y % 100}", f"{d} {MONTHS[m - 1]} {y % 100}"][style]


def decimals(v):
    return 0 if v is None or float(v).is_integer() else min(len(f"{v:.2f}".rstrip("0").split(".")[1]), 2)


def draw_report(rng, side, trap, bank=None):
    """Return a page: picture, correct rows, older values per test, and pending tests."""
    regular, bold = rng.choice(FONTS[side])
    size = rng.choice([18, 19, 21])
    font, strong = (ImageFont.truetype(str(FONT_DIR / f), size) for f in (regular, bold))
    title, small = ImageFont.truetype(str(FONT_DIR / bold), size + 10), ImageFont.truetype(str(FONT_DIR / regular), size - 5)
    colour, commas, lines = rng.choice(COLOURS[side]), rng.random() < 0.7, rng.choice(["grid", "rules", "none"])
    style = rng.choice([0, 1]) if side == TRAIN else 2
    heads = {k: rng.choice(v[side]) for k, v in HEADS.items()}

    # Which columns, and in what order. Days are above 12, so dates cannot be misread as month/day
    y0, m0 = rng.choice([2024, 2025]), rng.randint(1, 12)
    visits, y, mth = [], y0, m0
    for _ in range(3):  # newest first
        visits.append((y, mth, rng.randint(13, 28)))
        back = rng.randint(1, 7)
        y, mth = (y, mth - back) if mth > back else (y - 1, mth - back + 12)
    date_style = rng.choice([0, 1]) if side == TRAIN else 2
    if trap == "dates":
        olds = ["old", "older"][: rng.choice([1, 2])] if side == TRAIN else ["old", "older"]
        dated = ["now"] + olds
        if rng.random() < 0.6:
            dated.reverse()  # oldest first, so the current result is the last one
        order = ["name", *dated, "unit", "range"] if side == TRAIN or rng.random() < 0.5 else ["name", "range", *dated, "unit"]
        for col, v in zip(("now", "old", "older"), visits):
            heads[col] = date_text(*v, date_style)
    else:
        order = rng.choice(ORDERS[trap][side])
        olds = ["old"] if "old" in order else []

    # Which tests
    total = rng.randint(5, 9)
    if trap == "names":
        pairs = [p for p in LOOKALIKES if not bank or all(c in bank for c in p)]
        wanted = set(sum(rng.sample(pairs, min(3, len(pairs))), []))
        picked = [(g, [c for c in codes if c in wanted]) for g, codes in GROUPS]
        picked = [(g, c) for g, c in picked if c]
    else:
        usable = [(g, [c for c in codes if not bank or c in bank]) for g, codes in GROUPS]
        usable = [(g, c) for g, c in usable if len(c) >= 2]
        picked, groups = [], rng.sample(usable, 2 if bank else rng.choice([1, 2]))
        for i, (g, codes) in enumerate(groups):
            chosen = set(rng.sample(codes, min(len(codes), total if len(groups) == 1 else (total + i) // 2)))
            picked.append((g, [c for c in codes if c in chosen]))
    n_rows = sum(len(c) for _, c in picked)
    waiting = set(rng.sample(range(n_rows), min(rng.choice([1, 2]), n_rows - 1))) if trap == "pending" else set()

    W, pad, rh = 1000 if len(order) < 6 else 1120, 36, size + rng.randint(11, 16)
    H = 215 + rh * (n_rows + 1 + len(picked)) + 80
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    d.text((pad, 22), rng.choice(LABS[side]).upper(), font=title, fill=colour)
    d.text((pad, 62), "Made-up page for software training" + (", using anonymised NidaanKosha readings (Eka Care)." if bank else ". Not a real patient."), font=small, fill="#555555")
    d.line((pad, 88, W - pad, 88), fill=colour, width=2)
    for j, (a, b) in enumerate([(f"Patient: Sample {rng.randint(100, 999)}", f"Report No: {rng.randint(10000, 99999)}"),
                                (f"Age/Sex: {rng.randint(19, 84)} / {rng.choice('MF')}", f"Printed: {date_text(*visits[0], date_style)}")]):
        d.text((pad, 100 + j * (size + 8)), a, font=font, fill="black")
        d.text((W * 0.58, 100 + j * (size + 8)), b, font=font, fill="black")

    weights = {"name": 3.2, "now": 1.7, "old": 1.6, "older": 1.6, "change": 1.3, "unit": 1.6, "range": 2.5}
    scale = (W - 2 * pad) / sum(weights[c] for c in order)
    xs, x = {}, pad
    for c in order:
        xs[c] = x
        x += weights[c] * scale
    y = top = 100 + 2 * (size + 8) + 14
    d.rectangle((pad, y, W - pad, y + rh), fill=colour)

    def cell(c, text, y, f=font, fill="black"):
        while f.getlength(text) > weights[c] * scale - 12:  # shrink long text so columns never overlap
            f = f.font_variant(size=f.size - 1)
        d.text((xs[c] + 8, y + (rh - f.size) / 2 - 2), text, font=f, fill=fill)

    for c in order:
        cell(c, heads[c], y, strong, "white")
    y += rh
    rows, older, pending, i = [], {}, [], 0
    tidy = lambda v: None if v is None else (int(v) if float(v).is_integer() else v)
    for g, codes in picked:
        d.text((pad + 8, y + (rh - size) / 2 - 2), g, font=strong, fill=colour)
        y += rh
        for code in codes:
            if bank:  # a real reading: its own printed name, unit and range
                rec = rng.choice(bank[code])
                name, unit, lo, hi, now = rec["name"], rec["unit"], rec["lo"], rec["hi"], rec["value"]
                others = [r["value"] for r in bank[code] if norm_unit(r["unit"]) == norm_unit(unit) and r["value"] != now]
                past = {c: rng.choice(others) if others else round(now * 1.2 + 1, 1) for c in olds}
                dec = max(decimals(v) for v in (now, lo, hi, *past.values()))
            else:
                names, new_names, unit, lo, hi, dec = TESTS[code]
                a = lo if lo is not None else hi * 0.3
                b = hi if hi is not None else lo * 2
                spread = (b - a) * rng.choice([0, 0.3, 0.6])

                def draw():
                    v = round(max(rng.uniform(a - spread, b + spread), a * 0.4, 10 ** -dec), dec)
                    return round(v, -2) if code in ("wbc", "platelets") else v

                now = draw()
                past = {}
                for c in olds:
                    past[c] = draw()
                    while past[c] == now:  # must differ, or copying the wrong column would go unnoticed
                        past[c] = round(now + rng.choice([-1, 1]) * (100 if code in ("wbc", "platelets") else 10 ** -dec) * rng.randint(1, 5), dec)
                        if past[c] <= 0:
                            past[c] = now
                name = rng.choice(names if side == TRAIN else new_names)
            text = {"name": name, "now": show(now, dec, commas), "unit": unit,
                    "range": "" if lo is None and hi is None else show_range(lo, hi, dec, commas, style)}
            text.update({c: show(v, dec, commas) for c, v in past.items()})
            if "change" in order:
                diff = now - past["old"]
                text["change"] = ("+" if diff > 0 else "-") + show(abs(diff), dec, commas)
            if i in waiting:
                text["now"] = rng.choice(NOT_READY[side])
                pending.append(code)
            else:
                rows.append([code, tidy(now), unit, tidy(lo), tidy(hi)])
            older[code] = [tidy(v) for v in past.values()]
            outside = lambda v: (lo is not None and v < lo) or (hi is not None and v > hi)
            for c in order:  # bold appears in old columns too, so it gives nothing away
                is_bold = (c == "now" and i not in waiting and outside(now)) or (c in past and outside(past[c]))
                cell(c, text[c], y, strong if is_bold else font)
            if lines != "none":
                d.line((pad, y + rh, W - pad, y + rh), fill="#bbbbbb", width=1)
            y += rh
            i += 1
    if lines == "grid":
        for c in order[1:]:
            d.line((xs[c], top, xs[c], y), fill="#bbbbbb", width=1)
    d.text((pad, y + 14), "Results relate only to the sample tested. Values in bold are outside the range.", font=small, fill="#555555")
    d.text((pad, y + 36), "*** End of report ***", font=small, fill="#555555")
    return {"source": "india" if bank else "synthetic", "trap": "india" if bank else trap, "kind": trap, "image": page, "rows": rows, "older": older, "pending": pending}


def photo(img, rng):
    """Make a clean page look like a phone photo: tilt, uneven light, blur, noise, JPEG."""
    a = np.asarray(img)[:, :, ::-1].copy()
    h, w = a.shape[:2]
    m = 26
    a = cv2.copyMakeBorder(a, m, m, m, m, cv2.BORDER_CONSTANT, value=[rng.randint(60, 150)] * 3)
    H, W = a.shape[:2]
    j = lambda: rng.uniform(0, 24)
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    dst = np.float32([[j(), j()], [W - j(), j()], [W - j(), H - j()], [j(), H - j()]])
    a = cv2.warpPerspective(a, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    gx, gy = rng.uniform(-0.25, 0.25), rng.uniform(-0.2, 0.2)
    light = 0.88 + gx * (np.linspace(0, 1, W)[None, :] - 0.5) + gy * (np.linspace(0, 1, H)[:, None] - 0.5)
    tint = np.array([rng.uniform(0.9, 1), 0.98, 1.0])  # slightly warm light (BGR)
    b = a.astype(np.float32) * light[:, :, None] * tint
    b += np.random.default_rng(rng.randrange(2**32)).normal(0, rng.uniform(1, 5), b.shape)
    b = np.clip(b, 0, 255).astype(np.uint8)
    if rng.random() < 0.5:
        b = cv2.GaussianBlur(b, (3, 3), rng.uniform(0.4, 0.9))
    _, enc = cv2.imencode(".jpg", b, [cv2.IMWRITE_JPEG_QUALITY, rng.randint(55, 90)])
    return Image.fromarray(cv2.imdecode(enc, cv2.IMREAD_COLOR)[:, :, ::-1])


def draw_set(counts, side, seed, bank=None):
    rng, out = random.Random(seed), []
    for trap, n in counts.items():
        for _ in range(n):
            page = draw_report(rng, side, trap, bank)
            page["image"] = photo(page["image"], rng)
            out.append(page)
    return out
