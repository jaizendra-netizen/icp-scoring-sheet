import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from icp_scoring_sheet import score_row, size_points, score_csv
HERE = os.path.dirname(__file__)


class T(unittest.TestCase):
    def test_size_points(self):
        self.assertEqual([size_points(n) for n in (1, 10, 11, 50, 51, 200, 201, 1000, 1001)], [0, 0, 2, 2, 4, 4, 5, 5, 3])

    def test_known_scores(self):
        a = dict(employees=120, industry_fit=5, tech_match=4, region_match="Yes", trigger_event="Yes")
        # (5*3 + 4*2 + 4*2 + 5*1 + 5*2) / (5*10) = 46/50 -> 92
        self.assertEqual(score_row(a), (92, "A"))
        b = dict(employees=30, industry_fit=3, tech_match=2, region_match="Yes", trigger_event="No")
        # (3*3 + 2*2 + 2*2 + 5*1 + 0) / 50 = 22/50 -> 44
        self.assertEqual(score_row(b), (44, "C"))

    def test_csv(self):
        out = os.path.join(tempfile.mkdtemp(), "o.csv")
        res = score_csv(os.path.join(HERE, "..", "examples", "accounts.csv"), out)
        self.assertEqual([(r["score"], r["tier"]) for r in res][:2], [(92, "A"), (44, "C")])
        self.assertTrue(open(out).read().startswith("company,domain"))


class SheetMatchesPython(unittest.TestCase):
    """Recalculate the .xlsx formulas with the `formulas` package and compare to score_row(). Skipped when not installed."""
    def test_sheet(self):
        try:
            import formulas, openpyxl  # noqa
        except ImportError:
            self.skipTest("pip install openpyxl formulas to run the spreadsheet check")
        from icp_scoring_sheet.build import build, SAMPLE
        d = tempfile.mkdtemp(); p = os.path.join(d, "t.xlsx"); build(p)
        xl = formulas.ExcelModel().loads(p).finish(); sol = xl.calculate()
        def cell(ref):
            v = sol["'[t.xlsx]ACCOUNTS'!" + ref].value[0, 0]
            return v
        for i, (_, _, emp, ind, tech, reg, trg) in enumerate(SAMPLE):
            want = score_row(dict(employees=emp, industry_fit=ind, tech_match=tech, region_match=reg, trigger_event=trg))
            r = i + 2
            self.assertEqual((int(cell("K%d" % r)), cell("L%d" % r)), want, "row %d" % r)
        self.assertEqual(cell("K50"), "")  # empty rows stay blank


if __name__ == "__main__":
    unittest.main()
