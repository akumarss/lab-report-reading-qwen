# Every page the tuned model still gets wrong

Made by `python3 src/analyze.py` from the saved answers in `runs/full/`. Page numbers start at 0.

Pages 46 to 69 use Indian readings. Their older and pending results were not saved, so an extra test on them is listed as "invented", although it may have been pending on the page.

## Page 18 (dates)

![Test page 18](../data/test_pages/18_dates.jpg)

**Before tuning**

- wrong value: `ast`, wrote 15.0, should be 18
- wrong value: `alt`, wrote 18.0, should be 15

**After tuning**

- wrong value: `ast`, wrote 15.0, should be 18
- wrong value: `alt`, wrote 18.0, should be 15

Raw answer after tuning:

```json
{"tests": [["total_bilirubin", 0.43, "mg/dL", 0.3, 1.2], ["direct_bilirubin", 0.12, "mg/dL", null, 0.3], ["alt", 18, "U/L", null, 35], ["ast", 15, "U/L", null, 45], ["total_protein", 7.5, "g/dL", 6.6, 8.3], ["albumin", 5.5, "g/dL", 3.5, 5.2]]}
```

## Page 25 (change)

![Test page 25](../data/test_pages/25_change.jpg)

**Before tuning**

- missed test: `ast`, should be 4
- wrong value: `alt`, wrote 4.0, should be 5

**After tuning**

- missed test: `ast`, should be 4
- missed test: `alt`, should be 5
- missed test: `alp`, should be 116
- missed test: `albumin`, should be 4.8
- missed test: `rbc`, should be 5.33
- missed test: `hemoglobin`, should be 18.4
- missed test: `platelets`, should be 99300
- missed test: `lymphocytes`, should be 40
- missed test: `eosinophils`, should be 5

Raw answer after tuning:

```json
{"tests": [["alt", 4, "U/L"], ["ast", 5, "U/L"], ["alp", 116, "U/L"], ["albumin", 4.8, "g/dL"], ["rbc", 5.33, "million/cumm"], ["hemoglobin", 18.4, "g/dL"], ["platelets", 99300, "/cumm"], ["lymphocytes", 40, "%"], ["eosinophils", 5, "%"]]]}
```

## Page 27 (change)

![Test page 27](../data/test_pages/27_change.jpg)

**Before tuning**

- wrong value: `ast`, wrote 28.0, should be 21
- wrong value: `alt`, wrote 21.0, should be 28

**After tuning**

- wrong value: `ast`, wrote 28.0, should be 21
- wrong value: `alt`, wrote 21.0, should be 28

Raw answer after tuning:

```json
{"tests": [["total_bilirubin", 0.3, "mg/dL", 0.3, 1.2], ["direct_bilirubin", 0.16, "mg/dL", null, 0.3], ["alt", 21, "U/L", null, 35], ["ast", 28, "U/L", null, 45], ["alp", 80, "U/L", 30, 120], ["total_protein", 7.3, "g/dL", 6.6, 8.3], ["albumin", 5.1, "g/dL", 3.5, 5.2]]}
```

## Page 29 (pending)

![Test page 29](../data/test_pages/29_pending.jpg)

**Before tuning**

- wrong value: `ast`, wrote 24.0, should be 26
- wrong value: `alt`, wrote 26.0, should be 24
- listed a pending test: `total_bilirubin`, wrote 1.29

**After tuning**

- wrong value: `ast`, wrote 24.0, should be 26
- wrong value: `alt`, wrote 26.0, should be 24

Raw answer after tuning:

```json
{"tests": [["direct_bilirubin", 0.3, "mg/dL", null, 0.3], ["alt", 26, "U/L", null, 35], ["ast", 24, "U/L", null, 45], ["alp", 138, "U/L", 30, 120], ["total_protein", 8.1, "g/dL", 6.6, 8.3], ["albumin", 4.2, "g/dL", 3.5, 5.2]]}
```

## Page 33 (pending)

![Test page 33](../data/test_pages/33_pending.jpg)

**Before tuning**

- missed test: `ast`, should be 35
- wrong value: `alp`, wrote 35.0, should be 141
- listed a pending test: `total_bilirubin`, wrote 0.99
- listed a pending test: `direct_bilirubin`, wrote 0.11

**After tuning**

- wrong test name: `ast`, called it sgot

Raw answer after tuning:

```json
{"tests": [["sgot", 35, "U/L", null, 35], ["alt", 26, "U/L", null, 45], ["alp", 141, "U/L", 30, 120], ["total_protein", 9.1, "g/dL", 6.6, 8.3], ["albumin", 3.9, "g/dL", 3.5, 5.2]]}
```

## Page 35 (pending)

![Test page 35](../data/test_pages/35_pending.jpg)

**Before tuning**

- copied an older result: `direct_bilirubin`, wrote 0.21, should be 0.3
- wrong value: `ast`, wrote 29.0, should be 41
- wrong value: `alt`, wrote 4.0, should be 47
- copied an older result: `alp`, wrote 41.0, should be 12
- copied an older result: `albumin`, wrote 4.9, should be 3.9
- listed a pending test: `total_bilirubin`, wrote 0.57
- listed a pending test: `total_protein`, wrote 7.2

**After tuning**

- wrong value: `ast`, wrote 47.0, should be 41
- wrong value: `alt`, wrote 41.0, should be 47

Raw answer after tuning:

```json
{"tests": [["direct_bilirubin", 0.3, "mg/dL", null, 0.3], ["alt", 41, "U/L", null, 35], ["ast", 47, "U/L", null, 45], ["alp", 12, "U/L", 30, 120], ["albumin", 3.9, "g/dL", 3.5, 5.2]]}
```

## Page 46 (india)

**Before tuning**

- wrong test name: `ast`, called it alt

**After tuning**

- wrong test name: `ast`, called it alt

Raw answer after tuning:

```json
{"tests": [["total_cholesterol", 237, "mg/dl", null, null], ["triglycerides", 160, "mg/dL", null, null], ["hdl", 40, "mg/dl", 35, 80], ["ldl", 126, "mg/dl", 85, 130], ["total_bilirubin", 0.38, "mg/dl", 0.3, 1.2], ["alt", 18, "U/L", 15, 37], ["alp", 118, "U/L", 30, 120], ["total_protein", 6.8, "gm/dL", 6.4, 8.3], ["albumin", 4.07, "gm/dl", 3.2, 4.8]]}
```

## Page 58 (india)

**Before tuning**

- all correct

**After tuning**

- wrong unit or range: `hba1c`, wrote % 0.3 to 5.5, should be % None to None

Raw answer after tuning:

```json
{"tests": [["glucose", 104.3, "mg/dL", 74, 100], ["hba1c", 5.9, "%", 0.3, 5.5], ["tsh", 4.94, "uIU/ml", 0.3, 5.5], ["urea", 25.92, "mg/dL", 17, 43], ["creatinine", 0.84, "mg/dl", 0.67, 1.17], ["uric_acid", 4.98, "mg/dL", 2.4, 5.7], ["chloride", 104, "mmol/L", 94, 110]]}
```

## Page 67 (india)

**Before tuning**

- invented a test: `alt`, wrote None

**After tuning**

- invented a test: `alt`, wrote None

Raw answer after tuning:

```json
{"tests": [["hba1c", 6.4, "%", null, null], ["tsh", 4.01, "ulU/mL", 0.34, 5.6], ["total_bilirubin", 0.49, "mg/dl", 0.3, 1.2], ["alt", null, "U/L", 15, 45], ["albumin", 5.29, "gm/dL", 3.2, 4.8]]}
```

## Page 68 (india)

**Before tuning**

- wrong value: `hba1c`, wrote 2.86, should be 7.9
- missed test: `tsh`, should be 2.86
- invented a test: `glucose`, wrote 7.9

**After tuning**

- wrong unit or range: `tsh`, wrote ulU/ml 0.3 to 5.5, should be uIU/ml 0.3 to 5.5

Raw answer after tuning:

```json
{"tests": [["total_bilirubin", 0.4, "mg/dl", 0, 1.2], ["ast", 20.5, "U/L", 0, 32], ["alt", 22.76, "U/I", 10, 28], ["hba1c", 7.9, "%", null, null], ["tsh", 2.86, "ulU/ml", 0.3, 5.5]]}
```
