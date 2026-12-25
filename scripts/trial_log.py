#!/usr/bin/env python3
"""Append to a trial log CSV and count the trials in it.

    python scripts/trial_log.py append trial_log.csv --study "..." --variant "..." \
        --rules-file rules.md --period in-sample --outcome "Sharpe 0.50"
    python scripts/trial_log.py count trial_log.csv

Every variant you look at is a trial, including the ones that lose. The trial
number and the running total are filled in automatically. If --rules-file is
given, its SHA-256 is recorded, so each row is tied to the exact rules that ran.

Columns are described in templates/trial_log_data_dictionary.md.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import sys
from pathlib import Path

COLUMNS = [
    "trial", "date", "study", "variant", "rules_file", "rules_sha256", "period",
    "outcome", "selected", "counts_as_trial", "running_total", "notes",
]
YES = {"yes", "y", "true", "1"}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"{path} does not have the expected columns: {COLUMNS}")
        return list(reader)


def count(path: Path) -> dict:
    rows = read_rows(path)
    trials = [r for r in rows if r["counts_as_trial"].strip().lower() in YES]
    selected = [r for r in rows if r["selected"].strip().lower() in YES]
    return {"rows": len(rows), "trials": len(trials), "selected": len(selected)}


def append(path: Path, study: str, variant: str, rules_file: str = "", period: str = "",
           outcome: str = "", selected: str = "no", counts_as_trial: str = "yes",
           notes: str = "", date: str = "") -> dict:
    rows = read_rows(path)
    sha = ""
    if rules_file:
        rp = Path(rules_file)
        if not rp.is_file():
            raise FileNotFoundError(f"rules file not found: {rules_file}")
        sha = _sha256(rp)
    running = sum(1 for r in rows if r["counts_as_trial"].strip().lower() in YES)
    if counts_as_trial.strip().lower() in YES:
        running += 1
    row = {
        "trial": str(len(rows) + 1),
        "date": date or dt.date.today().isoformat(),
        "study": study,
        "variant": variant,
        "rules_file": rules_file,
        "rules_sha256": sha,
        "period": period,
        "outcome": outcome,
        "selected": selected,
        "counts_as_trial": counts_as_trial,
        "running_total": str(running),
        "notes": notes,
    }
    new_file = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        if new_file:
            w.writeheader()
        w.writerow(row)
    return row


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("append", help="add one row")
    a.add_argument("log", type=Path)
    a.add_argument("--study", required=True)
    a.add_argument("--variant", required=True)
    a.add_argument("--rules-file", default="")
    a.add_argument("--period", default="", help="in-sample, out-of-sample, or other")
    a.add_argument("--outcome", default="")
    a.add_argument("--selected", default="no", choices=["yes", "no"])
    a.add_argument("--counts-as-trial", default="yes", choices=["yes", "no"],
                   help="'no' for a row that repeats an already counted variant, e.g. its out-of-sample run")
    a.add_argument("--notes", default="")
    a.add_argument("--date", default="", help="YYYY-MM-DD (default: today)")
    c = sub.add_parser("count", help="count rows and trials")
    c.add_argument("log", type=Path)
    args = p.parse_args(argv)

    try:
        if args.cmd == "append":
            row = append(args.log, args.study, args.variant, args.rules_file, args.period,
                         args.outcome, args.selected, args.counts_as_trial, args.notes, args.date)
            print(f"ADDED row {row['trial']}; running total of trials: {row['running_total']}")
            return 0
        c = count(args.log)
        print(f"rows: {c['rows']}  trials: {c['trials']}  selected: {c['selected']}")
        return 0
    except (ValueError, FileNotFoundError) as e:
        print(f"ERROR: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
