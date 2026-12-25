#!/usr/bin/env python3
"""Check a strategy against a benchmark, after costs, using a pass bar YOU fill in.

    python scripts/check_pass_bar.py returns.csv pass_bar.json

returns.csv has a header and three columns: date, strategy, benchmark.
"strategy" and "benchmark" are simple returns per period, AFTER costs
(for example 0.004 for +0.4%). Both must cover the same dates.

pass_bar.json holds your thresholds. Any check set to null is skipped.
See templates/pass_bar.example.json.

Definitions (periods_per_year defaults to 252 for daily returns):
  CAGR          (ending equity) ** (periods_per_year / n_periods) - 1
  Sharpe        mean / standard deviation (ddof=1) * sqrt(periods_per_year),
                risk-free rate 0
  max drawdown  the lowest equity / running peak - 1 (zero or negative)

The script prints PASS or FAIL for each check you set, then an overall result.
Passing a pass bar on past data does not mean a strategy will make money.
"""

from __future__ import annotations

import argparse
import json
import sys

import numpy as np
import pandas as pd

CHECKS = [
    "min_excess_cagr",
    "min_excess_sharpe",
    "max_drawdown_floor",
    "max_drawdown_vs_benchmark_multiple",
]


def load_returns(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"]).set_index("date")
    missing = {"strategy", "benchmark"} - set(df.columns)
    if missing:
        raise ValueError(f"returns file is missing columns: {sorted(missing)}")
    df = df[["strategy", "benchmark"]]
    if df.isna().any().any():
        raise ValueError("returns file has missing values")
    if len(df) < 2:
        raise ValueError("need at least two rows of returns")
    return df


def stats(returns: pd.Series, periods_per_year: int = 252) -> dict:
    equity = (1.0 + returns).cumprod()
    end = float(equity.iloc[-1])
    years = len(returns) / periods_per_year
    cagr = end ** (1.0 / years) - 1.0 if end > 0 else -1.0
    sd = float(returns.std(ddof=1))
    sharpe = float(returns.mean() / sd * np.sqrt(periods_per_year)) if sd > 0 else float("nan")
    peak = equity.cummax().clip(lower=1.0)  # the starting equity of 1.0 is the first peak
    max_dd = float((equity / peak - 1.0).min())
    return {"cagr": float(cagr), "sharpe": sharpe, "max_dd": min(max_dd, 0.0)}


def check(df: pd.DataFrame, bar: dict) -> dict:
    ppy = int(bar.get("periods_per_year", 252))
    s = stats(df["strategy"], ppy)
    b = stats(df["benchmark"], ppy)
    results = []

    def add(name, threshold, value, ok, detail):
        if threshold is None:
            return
        results.append({"check": name, "threshold": threshold, "value": value,
                        "result": "PASS" if ok else "FAIL", "detail": detail})

    t = bar.get("min_excess_cagr")
    v = s["cagr"] - b["cagr"]
    add("min_excess_cagr", t, v, v >= t if t is not None else False,
        "strategy CAGR minus benchmark CAGR")

    t = bar.get("min_excess_sharpe")
    v = s["sharpe"] - b["sharpe"]
    add("min_excess_sharpe", t, v, (v >= t) if t is not None else False,
        "strategy Sharpe minus benchmark Sharpe")

    t = bar.get("max_drawdown_floor")
    v = s["max_dd"]
    add("max_drawdown_floor", t, v, v >= t if t is not None else False,
        "strategy max drawdown must be no worse than this (e.g. -0.25)")

    t = bar.get("max_drawdown_vs_benchmark_multiple")
    v = abs(s["max_dd"]) / abs(b["max_dd"]) if b["max_dd"] < 0 else float("inf")
    add("max_drawdown_vs_benchmark_multiple", t, v, v <= t if t is not None else False,
        "strategy max drawdown size divided by benchmark max drawdown size")

    overall = "PASS" if results and all(r["result"] == "PASS" for r in results) else "FAIL"
    if not results:
        overall = "NO CHECKS SET"
    return {"strategy": s, "benchmark": b, "checks": results, "overall": overall}


def format_report(res: dict) -> str:
    s, b = res["strategy"], res["benchmark"]
    lines = [
        f"{'':<14}{'strategy':>12}{'benchmark':>12}",
        f"{'CAGR':<14}{s['cagr']:>12.2%}{b['cagr']:>12.2%}",
        f"{'Sharpe':<14}{s['sharpe']:>12.3f}{b['sharpe']:>12.3f}",
        f"{'max drawdown':<14}{s['max_dd']:>12.2%}{b['max_dd']:>12.2%}",
        "",
    ]
    for c in res["checks"]:
        lines.append(f"{c['result']:<5} {c['check']}: value {c['value']:.4f}, threshold {c['threshold']} ({c['detail']})")
    lines.append("")
    lines.append(f"OVERALL: {res['overall']}")
    return "\n".join(lines)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("returns", help="CSV with columns date, strategy, benchmark")
    p.add_argument("pass_bar", help="JSON file with your thresholds")
    args = p.parse_args(argv)
    try:
        df = load_returns(args.returns)
        bar = json.loads(open(args.pass_bar).read())
    except (ValueError, KeyError, OSError) as e:
        print(f"ERROR: {e}")
        return 2
    unknown = set(bar) - set(CHECKS) - {"periods_per_year", "note"}
    if unknown:
        print(f"ERROR: unknown keys in pass bar: {sorted(unknown)}")
        return 2
    res = check(df, bar)
    print(format_report(res))
    return 0 if res["overall"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
