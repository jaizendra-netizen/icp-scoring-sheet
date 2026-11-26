# icp-scoring-sheet

A spreadsheet template that scores accounts against your **ideal customer profile**, with every score a live formula you can read and change,
plus a small Python scorer that produces the same numbers from a CSV. Open `icp-scoring-template.xlsx` in Excel, Google Sheets or LibreOffice (scores calculate when the file is opened).

| Sheet | What is in it |
|---|---|
| `Criteria` | five editable weights, the Tier A and Tier B thresholds, and the employee-size bands (employees from, points) |
| `Accounts` | type company, domain, employees, industry fit (0-5), tech match (0-5), region match (Yes/No) and trigger event (Yes/No); size points, region points, trigger points, **Score (0-100)** and **Tier** fill in by formula for 200 rows |

The score is the weighted average of the five criteria, each worth up to 5 points:

```
score = round( 100 * (industry*w1 + tech*w2 + size_points*w3 + region*w4 + trigger*w5) / (5 * (w1+...+w5)) )
tier  = A if score >= Tier A threshold, B if score >= Tier B threshold, otherwise C
```

The weights, thresholds and size bands in the file are **placeholders** (weights 3, 2, 2, 1, 2; tiers at 75 and 50): replace them with your own
before you rely on a tier. The three example companies are fictional.

## Score a CSV without a spreadsheet

```bash
python -m icp_scoring_sheet score examples/accounts.csv --out scored.csv
# Example Co A          92  A
# Example Co B          44  C
# Example Co C          28  C
```

Columns: `company, domain, employees, industry_fit, tech_match, region_match, trigger_event`. Python 3.8+, standard library only for scoring.

## Rebuild or customise the template

```bash
pip install openpyxl
python -m icp_scoring_sheet build my-template.xlsx          # with the three example rows
python -m icp_scoring_sheet build my-template.xlsx --empty
```

Edit `CRITERIA`, `SIZE_BANDS`, `TIER_A` and `TIER_B` in `icp_scoring_sheet/__init__.py` to change the defaults.

## Tests

```bash
python -m unittest discover -s tests -v
```

The spreadsheet test recalculates the workbook's formulas with the `formulas` package (`pip install openpyxl formulas`) and checks that every example row equals the Python scorer; without those packages that one test is skipped.

## Background

[Ideal customer profile](https://www.onegtmlab.dev/glossary/ideal-customer-profile),
[lead scoring](https://www.onegtmlab.dev/glossary/lead-scoring),
[firmographics](https://www.onegtmlab.dev/glossary/firmographics) and
[lead qualification](https://www.onegtmlab.dev/glossary/lead-qualification) are defined in the OneGTMLab glossary.
More free GTM material, such as the signal-based outbound playbook, is on the [free resources page](https://www.onegtmlab.dev/free-resources).

## Licence

MIT. Made by [OneGTMLab](https://www.onegtmlab.dev), GTM engineering for B2B teams.
