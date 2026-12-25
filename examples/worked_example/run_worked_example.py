#!/usr/bin/env python3
"""Worked example of the testing kit, on SYNTHETIC prices and a MADE-UP monthly rule.

Nothing here is market data, and the rule is invented for this kit. The numbers
it prints say nothing about any real strategy. The point is to show the order of
the steps: write the rules, lock them, check the code follows the rules, try the
variants in-sample only, log every trial, pick one, open out-of-sample once, and
compare with the benchmark after costs.

    python examples/worked_example/run_worked_example.py
"""

from __future__ import annotations

import json
import pathlib
import sys

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import check_pass_bar as cpb  # noqa: E402
import conformance_example as ce  # noqa: E402
import lock_rules  # noqa: E402
import trial_log  # noqa: E402

LOOKBACKS = [3, 6, 12]
COST_BPS = 10.0  # per side, made-up example cost
IS_START, IS_END = "2013-01-01", "2019-12-31"
OOS_START, OOS_END = "2020-01-01", "2024-12-31"


def backtest(close: pd.Series, signal: pd.Series, cost_bps: float = COST_BPS) -> pd.Series:
    """Daily net returns. A signal known at the close of day t is held from day t+1."""
    ret = close.pct_change().fillna(0.0)
    pos = signal.fillna(0.0).shift(1).fillna(0.0)
    turnover = pos.diff().abs().fillna(pos.abs())
    return pos * ret - turnover * cost_bps / 1e4


def buy_and_hold(close: pd.Series, cost_bps: float = COST_BPS) -> pd.Series:
    ret = close.pct_change().fillna(0.0).copy()
    ret.iloc[0] = -cost_bps / 1e4
    return ret


def fmt(s: dict) -> str:
    return f"CAGR {s['cagr']:.2%}, Sharpe {s['sharpe']:.3f}, max drawdown {s['max_dd']:.2%}"


def main() -> int:
    import os
    os.chdir(ROOT)  # so relative paths in the trial log are the same wherever it is run from
    out = []
    p = out.append
    p("WORKED EXAMPLE - SYNTHETIC DATA, MADE-UP RULE. Not a real strategy.")
    p("")

    # 1-2. Rules written and locked before anything is run.
    rules = HERE / "preregistration.md"
    ok, msg = lock_rules.verify(rules)
    p(f"1. Rules lock check: {msg.splitlines()[0]}")

    close = ce.synthetic_prices()
    p(f"   Synthetic prices: {close.index[0].date()} to {close.index[-1].date()}, {len(close)} business days")

    # 3. Rules conformance, before any performance number.
    me = ce.month_end_mask(close.index)
    lines = []
    all_ok = True
    for n in LOOKBACKS:
        sig = ce.monthly_momentum_signal(close, n)
        sched = ce.off_schedule_changes(sig, me)
        look = ce.lookahead_violations(lambda c, n=n: ce.monthly_momentum_signal(c, n), close)
        ok_n = not sched and not look
        all_ok &= ok_n
        lines.append(f"   lookback {n:>2} months: changes outside month-end = {len(sched)}, lookahead rows = {len(look)}")
    broken_daily = ce.off_schedule_changes(ce.daily_momentum_signal_broken(close, 6), me)
    broken_peek = ce.lookahead_violations(ce.peeking_signal_broken, close)
    conformance = "PASS" if all_ok else "FAIL"
    p(f"2. Rules-conformance check: {conformance}")
    out.extend(lines)
    p(f"   (for contrast, the deliberately broken daily version changes outside month-end on {len(broken_daily)} days,")
    p(f"    and the deliberately peeking version fails the lookahead check on {len(broken_peek)} checked rows)")
    if not all_ok:
        print("\n".join(out))
        return 1
    p("")

    # 4. In-sample only: try each variant and log it.
    log = HERE / "trial_log.csv"
    if log.exists():
        log.unlink()
    bench = buy_and_hold(close)
    is_slice = slice(IS_START, IS_END)
    results = {}
    p(f"3. In-sample {IS_START} to {IS_END}, after {COST_BPS:.0f} bps per side:")
    p(f"   benchmark (buy and hold the synthetic asset): {fmt(cpb.stats(bench.loc[is_slice]))}")
    for n in LOOKBACKS:
        net = backtest(close, ce.monthly_momentum_signal(close, n))
        results[n] = net
        s = cpb.stats(net.loc[is_slice])
        p(f"   lookback {n:>2} months: {fmt(s)}")
    pick = max(LOOKBACKS, key=lambda n: (cpb.stats(results[n].loc[is_slice])["sharpe"], -n))
    for n in LOOKBACKS:
        s = cpb.stats(results[n].loc[is_slice])
        trial_log.append(log, "made-up monthly momentum (synthetic)", f"lookback {n} months",
                         str(rules.relative_to(ROOT)), "in-sample",
                         f"Sharpe {s['sharpe']:.3f}, CAGR {s['cagr']:.2%}",
                         selected="yes" if n == pick else "no",
                         notes="made-up example", date="2026-12-24")
    p(f"   in-sample pick (highest in-sample Sharpe): lookback {pick} months")
    p("")

    # 5. Out-of-sample, opened once, for the pick only.
    oos = slice(OOS_START, OOS_END)
    s_oos = cpb.stats(results[pick].loc[oos])
    b_oos = cpb.stats(bench.loc[oos])
    trial_log.append(log, "made-up monthly momentum (synthetic)", f"lookback {pick} months",
                     str(rules.relative_to(ROOT)), "out-of-sample",
                     f"Sharpe {s_oos['sharpe']:.3f}, CAGR {s_oos['cagr']:.2%}",
                     counts_as_trial="no", notes="same variant as the in-sample pick; not a new trial",
                     date="2026-12-24")
    p(f"4. Out-of-sample {OOS_START} to {OOS_END}, pick only (lookback {pick} months):")
    p(f"   strategy:  {fmt(s_oos)}")
    p(f"   benchmark: {fmt(b_oos)}")
    c = trial_log.count(log)
    p(f"   trial log: {c['rows']} rows, {c['trials']} trials")
    p("")

    # 6. Pass bar, with example thresholds written in the preregistration.
    rets = pd.DataFrame({"strategy": results[pick].loc[oos], "benchmark": bench.loc[oos]})
    rets.index.name = "date"
    rets.to_csv(HERE / "oos_returns.csv", float_format="%.10f")
    bar = json.loads((HERE / "pass_bar.json").read_text())
    res = cpb.check(rets, bar)
    p("5. Pass bar on the out-of-sample period (example thresholds, see pass_bar.json):")
    out.extend("   " + line for line in cpb.format_report(res).splitlines())
    text = "\n".join(out)
    print(text)
    (HERE / "output.txt").write_text(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
