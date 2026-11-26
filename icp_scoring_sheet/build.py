"""Write the .xlsx template (needs openpyxl). Every score cell is a live formula."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from . import CRITERIA, SIZE_BANDS, TIER_A, TIER_B

SAMPLE = [  # fictional example rows, to show the formulas working
    ("Example Co A", "example-a.test", 120, 5, 4, "Yes", "Yes"),
    ("Example Co B", "example-b.test", 30, 3, 2, "Yes", "No"),
    ("Example Co C", "example-c.test", 2500, 2, 1, "No", "No"),
]
ROWS = 200  # formulas pre-filled this far down


def build(path, sample=True):
    wb = Workbook()
    cr = wb.active; cr.title = "Criteria"
    bold = Font(bold=True); fill = PatternFill("solid", fgColor="FFF2CC")
    cr.append(["Criterion", "Weight (edit)", "How it is scored (0-5)"])
    how = ["Type 0-5 in the Accounts sheet", "Type 0-5 in the Accounts sheet",
           "Looked up from the Size bands table", "Yes = 5, No = 0", "Yes = 5, No = 0"]
    for (n, w), h in zip(CRITERIA, how):
        cr.append([n, w, h])
    cr["A8"], cr["B8"] = "Tier A at or above", TIER_A
    cr["A9"], cr["B9"] = "Tier B at or above", TIER_B
    cr["A11"] = "Size bands (employees from -> points)"; cr["A11"].font = bold
    cr["A12"], cr["B12"] = "Employees from", "Points"
    for i, (lo, p) in enumerate(SIZE_BANDS):
        cr.cell(row=13 + i, column=1, value=lo); cr.cell(row=13 + i, column=2, value=p)
    for c in ("A1", "B1", "C1", "A12", "B12"): cr[c].font = bold
    for r in range(2, 7): cr.cell(row=r, column=2).fill = fill
    cr["B8"].fill = fill; cr["B9"].fill = fill
    cr.column_dimensions["A"].width = 38; cr.column_dimensions["C"].width = 40

    ac = wb.create_sheet("Accounts")
    head = ["Company", "Domain", "Employees", "Industry fit (0-5)", "Tech match (0-5)", "Region match", "Trigger event",
            "Size points", "Region points", "Trigger points", "Score (0-100)", "Tier"]
    ac.append(head)
    for c in ac[1]: c.font = bold
    n_bands = len(SIZE_BANDS)
    lo, pts = "Criteria!$A$13:$A$%d" % (12 + n_bands), "Criteria!$B$13:$B$%d" % (12 + n_bands)
    for r in range(2, ROWS + 2):
        if sample and r - 2 < len(SAMPLE):
            for c, v in enumerate(SAMPLE[r - 2], start=1): ac.cell(row=r, column=c, value=v)
        ac.cell(row=r, column=8, value='=IF(C%d="","",LOOKUP(C%d,%s,%s))' % (r, r, lo, pts))
        ac.cell(row=r, column=9, value='=IF(F%d="","",IF(F%d="Yes",5,0))' % (r, r))
        ac.cell(row=r, column=10, value='=IF(G%d="","",IF(G%d="Yes",5,0))' % (r, r))
        ac.cell(row=r, column=11, value=(
            '=IF(OR(C{r}="",D{r}="",E{r}="",F{r}="",G{r}=""),"",ROUND(100*(D{r}*Criteria!$B$2+E{r}*Criteria!$B$3+H{r}*Criteria!$B$4'
            '+I{r}*Criteria!$B$5+J{r}*Criteria!$B$6)/(5*SUM(Criteria!$B$2:$B$6)),0))').format(r=r))
        ac.cell(row=r, column=12, value='=IF(K{r}="","",IF(K{r}>=Criteria!$B$8,"A",IF(K{r}>=Criteria!$B$9,"B","C")))'.format(r=r))
    yn = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
    nums = DataValidation(type="whole", operator="between", formula1="0", formula2="5", allow_blank=True)
    ac.add_data_validation(yn); ac.add_data_validation(nums)
    yn.add("F2:G%d" % (ROWS + 1)); nums.add("D2:E%d" % (ROWS + 1))
    for col, wdt in zip("ABCDEFGHIJKL", (22, 20, 12, 18, 16, 14, 14, 12, 14, 14, 14, 8)):
        ac.column_dimensions[col].width = wdt
    ac.freeze_panes = "A2"
    wb.save(path)
