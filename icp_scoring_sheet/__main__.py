import argparse, sys
from . import INPUT_FIELDS, score_csv


def main(argv=None):
    p = argparse.ArgumentParser(prog="icp-scoring-sheet", description="Build the ICP scoring spreadsheet, or score a CSV with the same maths.")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="write the .xlsx template (needs: pip install openpyxl)")
    b.add_argument("path", nargs="?", default="icp-scoring-template.xlsx")
    b.add_argument("--empty", action="store_true", help="leave out the three fictional example rows")
    s = sub.add_parser("score", help="score a CSV with columns: " + ", ".join(INPUT_FIELDS))
    s.add_argument("csv"); s.add_argument("--out")
    a = p.parse_args(argv)
    if a.cmd == "build":
        from .build import build
        build(a.path, sample=not a.empty)
        print("wrote " + a.path)
    else:
        rows = score_csv(a.csv, a.out)
        for r in rows:
            print("%-20s %3d  %s" % (r.get("company", ""), r["score"], r["tier"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
