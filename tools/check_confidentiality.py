"""Check that the files git would publish are aggregate only.  Run before every push:

    python tools/check_confidentiality.py

It looks at every file that is tracked or not ignored, and fails on: data or archive files, record
identifiers, record-level tables, minimum/maximum columns, and counts of 1 to 9 records.
It cannot judge pictures or free text: look at new figures yourself (no mark may stand for one taxpayer),
and read the report in paper/ before replacing it. A PDF is accepted only there.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MIN_CELL = 10
MAX_ROWS = 200                                    # the longest aggregate table is far below this
ALLOWED = {".py", ".md", ".txt", ".csv", ".json", ".png", ""}
COUNT_COL = re.compile(r"^(n|n_.*|flagged_.*|overlap|TN|FP|FN|TP|smallest_segment)$")
NOT_A_COUNT = {"n_seeds", "n_components"}
BAD_COL = re.compile(r"^(ind|id|record_id|index|min|max|minimum|maximum)$", re.I)
problems = []


def bad(path, why):
    problems.append(f"{path}: {why}")


def check_items(path, pairs):
    for name, value in pairs:
        if BAD_COL.match(str(name)):
            bad(path, f"column or key '{name}'")
        if COUNT_COL.match(str(name)) and name not in NOT_A_COUNT and isinstance(value, (int, float)) and 0 < value < MIN_CELL:
            bad(path, f"'{name}' = {value:g} (fewer than {MIN_CELL} records)")


def walk(path, obj):
    if isinstance(obj, dict):
        check_items(path, [(k, v) for k, v in obj.items() if not isinstance(v, (dict, list))])
        for v in obj.values():
            walk(path, v)
    elif isinstance(obj, list):
        if len(obj) > MAX_ROWS:
            bad(path, f"list of {len(obj)} items")
        for v in obj:
            walk(path, v)


names = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", check=True).stdout.split("\0")
files = sorted({n for n in names if n and (ROOT / n).exists()})
for n in files:
    p = ROOT / n
    is_report = p.suffix.lower() == ".pdf" and p.parent.name == "paper" and p.parent.parent == ROOT
    if (p.suffix.lower() not in ALLOWED and not is_report) or re.search(r"sample_file|password|taxpayer_scores|local_only", n, re.I):
        bad(n, "this kind of file must not be published")
    elif p.suffix == ".csv":
        t = pd.read_csv(p)
        if len(t) > MAX_ROWS:
            bad(n, f"{len(t)} rows: looks like record-level data")
        for c in t.columns:
            if BAD_COL.match(str(c)):
                bad(n, f"column '{c}'")
        for row in t.to_dict("records"):
            check_items(n, [(k, v) for k, v in row.items() if not BAD_COL.match(str(k))])
    elif p.suffix == ".json":
        walk(n, json.loads(p.read_text(encoding="utf-8")))

print(f"{len(files)} files checked")
if problems:
    print("DO NOT PUSH:\n  " + "\n  ".join(problems))
    sys.exit(1)
print("OK: no identifiers, record-level tables, minima/maxima or counts under 10 were found.")
