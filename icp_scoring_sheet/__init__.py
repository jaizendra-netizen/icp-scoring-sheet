"""ICP account scoring: one set of weights, used by both the spreadsheet and the Python scorer."""
import csv

__version__ = "0.1.0"

# (name, default weight): each criterion is scored 0-5 per account.
CRITERIA = [
    ("Industry fit", 3),
    ("Tech stack match", 2),
    ("Company size", 2),
    ("Region match", 1),
    ("Trigger event", 2),
]
# Lower bound of the employee band -> points (0-5). Edit in the sheet or here.
SIZE_BANDS = [(0, 0), (11, 2), (51, 4), (201, 5), (1001, 3)]
TIER_A, TIER_B = 75, 50  # score thresholds out of 100

INPUT_FIELDS = ["company", "domain", "employees", "industry_fit", "tech_match", "region_match", "trigger_event"]


def size_points(employees, bands=SIZE_BANDS):
    pts = 0
    for lower, p in bands:  # approximate-match lookup, same as the sheet's LOOKUP()
        if employees >= lower:
            pts = p
    return pts


def score_row(row, weights=None, bands=SIZE_BANDS, tier_a=TIER_A, tier_b=TIER_B):
    """row: dict with employees (number), industry_fit and tech_match (0-5), region_match and trigger_event (yes/no)."""
    w = weights or [c[1] for c in CRITERIA]
    yes = lambda v: 5 if str(v).strip().lower() in ("yes", "y", "true", "1") else 0
    pts = [
        float(row["industry_fit"]), float(row["tech_match"]), size_points(float(row["employees"]), bands),
        yes(row["region_match"]), yes(row["trigger_event"]),
    ]
    total = round(100 * sum(p * x for p, x in zip(pts, w)) / (5 * sum(w)))
    tier = "A" if total >= tier_a else "B" if total >= tier_b else "C"
    return total, tier


def read_accounts(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def score_csv(path, out=None):
    rows = read_accounts(path)
    res = []
    for r in rows:
        s, t = score_row(r)
        res.append(dict(r, score=s, tier=t))
    if out:
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + ["score", "tier"])
            w.writeheader(); w.writerows(res)
    return res
