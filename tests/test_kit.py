import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts"))

import conformance_example as ce  # noqa: E402
import lock_rules  # noqa: E402
import trial_log  # noqa: E402
import check_pass_bar as cpb  # noqa: E402


# ---------- rules conformance ----------

def test_month_end_mask_marks_last_trading_day():
    idx = pd.bdate_range("2020-01-01", "2020-03-31")
    me = ce.month_end_mask(idx)
    assert list(idx[me]) == [pd.Timestamp("2020-01-31"), pd.Timestamp("2020-02-28"), pd.Timestamp("2020-03-31")]


def test_partial_last_month_is_not_a_month_end():
    idx = pd.bdate_range("2020-01-01", "2020-03-16")
    me = ce.month_end_mask(idx)
    assert not me.iloc[-1]


def test_monthly_signal_only_changes_at_month_end():
    close = ce.synthetic_prices()
    sig = ce.monthly_momentum_signal(close, 6)
    assert ce.off_schedule_changes(sig, ce.month_end_mask(close.index)) == []


def test_daily_signal_is_caught_by_schedule_check():
    close = ce.synthetic_prices()
    bad = ce.daily_momentum_signal_broken(close, 6)
    assert len(ce.off_schedule_changes(bad, ce.month_end_mask(close.index))) > 0


def test_monthly_signal_has_no_lookahead():
    close = ce.synthetic_prices()
    assert ce.lookahead_violations(lambda c: ce.monthly_momentum_signal(c, 6), close) == []


def test_peeking_signal_is_caught_by_lookahead_check():
    close = ce.synthetic_prices()
    assert len(ce.lookahead_violations(ce.peeking_signal_broken, close)) > 0


def test_signal_is_nan_until_lookback_exists():
    close = ce.synthetic_prices()
    sig = ce.monthly_momentum_signal(close, 6)
    me = close.index[ce.month_end_mask(close.index)]
    assert sig.loc[: me[5]].isna().all()
    assert not pd.isna(sig.loc[me[6]])


# ---------- lock ----------

def test_lock_and_verify(tmp_path):
    f = tmp_path / "rules.md"
    f.write_text("buy when ...\n")
    assert lock_rules.main(["lock", str(f)]) == 0
    assert lock_rules.main(["verify", str(f)]) == 0
    f.write_text("buy when changed\n")
    assert lock_rules.main(["verify", str(f)]) == 1


def test_lock_refuses_overwrite_unless_relock(tmp_path):
    f = tmp_path / "rules.md"
    f.write_text("v1\n")
    lock_rules.lock(f)
    raised = False
    try:
        lock_rules.lock(f)
    except FileExistsError:
        raised = True
    assert raised
    f.write_text("v2\n")
    rec = lock_rules.lock(f, relock=True, note="new trial")
    assert len(rec["history"]) == 1
    assert lock_rules.verify(f)[0]


def test_verify_without_lock(tmp_path):
    f = tmp_path / "rules.md"
    f.write_text("x")
    assert lock_rules.main(["verify", str(f)]) == 2


# ---------- trial log ----------

def test_trial_log_append_and_count(tmp_path):
    log = tmp_path / "trial_log.csv"
    rules = tmp_path / "rules.md"
    rules.write_text("rules\n")
    trial_log.append(log, "made-up", "lookback 3", str(rules), "in-sample", "Sharpe 0.1")
    trial_log.append(log, "made-up", "lookback 6", str(rules), "in-sample", "Sharpe 0.2", selected="yes")
    trial_log.append(log, "made-up", "lookback 6", str(rules), "out-of-sample", "Sharpe 0.1",
                     counts_as_trial="no")
    rows = trial_log.read_rows(log)
    assert [r["trial"] for r in rows] == ["1", "2", "3"]
    assert [r["running_total"] for r in rows] == ["1", "2", "2"]
    assert rows[0]["rules_sha256"] == lock_rules.sha256_of(rules)
    assert trial_log.count(log) == {"rows": 3, "trials": 2, "selected": 1}


def test_trial_log_rejects_wrong_columns(tmp_path):
    log = tmp_path / "bad.csv"
    log.write_text("a,b\n1,2\n")
    raised = False
    try:
        trial_log.read_rows(log)
    except ValueError:
        raised = True
    assert raised


# ---------- pass bar ----------

def _series(vals, start="2020-01-01"):
    return pd.Series(vals, index=pd.bdate_range(start, periods=len(vals)), dtype=float)


def test_stats_known_values():
    r = _series([0.10, -0.50, 0.20])
    s = cpb.stats(r)
    assert abs(s["max_dd"] - (-0.50)) < 1e-12
    equity_end = 1.1 * 0.5 * 1.2
    assert abs(s["cagr"] - (equity_end ** (252 / 3) - 1)) < 1e-12


def test_drawdown_counts_loss_from_start():
    s = cpb.stats(_series([-0.10, 0.05]))
    assert abs(s["max_dd"] - (-0.10)) < 1e-12


def test_pass_bar_pass_and_fail():
    rng = np.random.default_rng(3)
    bench = _series(rng.normal(0.0003, 0.01, 500))
    df = pd.DataFrame({"strategy": bench + 0.0005, "benchmark": bench})
    bar = {"min_excess_cagr": 0.0, "min_excess_sharpe": 0.0,
           "max_drawdown_floor": None, "max_drawdown_vs_benchmark_multiple": None}
    assert cpb.check(df, bar)["overall"] == "PASS"
    df2 = pd.DataFrame({"strategy": bench - 0.0005, "benchmark": bench})
    assert cpb.check(df2, bar)["overall"] == "FAIL"


def test_pass_bar_with_no_checks_is_not_a_pass():
    bench = _series([0.01, -0.01, 0.02])
    df = pd.DataFrame({"strategy": bench, "benchmark": bench})
    assert cpb.check(df, {})["overall"] == "NO CHECKS SET"


def test_pass_bar_cli(tmp_path):
    bench = _series([0.01, -0.01, 0.02, 0.0])
    df = pd.DataFrame({"strategy": bench, "benchmark": bench})
    df.index.name = "date"
    rp = tmp_path / "r.csv"
    df.to_csv(rp)
    bp = tmp_path / "bar.json"
    bp.write_text('{"min_excess_cagr": 0.0}')
    assert cpb.main([str(rp), str(bp)]) == 0
    bp.write_text('{"min_excess_cagr": 0.01}')
    assert cpb.main([str(rp), str(bp)]) == 1


# ---------- worked example ----------

def test_worked_example_rules_still_match_lock():
    rules = HERE.parent / "examples" / "worked_example" / "preregistration.md"
    ok, msg = lock_rules.verify(rules)
    assert ok, msg


def test_worked_example_output_is_reproducible(tmp_path):
    import shutil
    import subprocess
    repo = HERE.parent
    before = (repo / "examples" / "worked_example" / "output.txt").read_text()
    log_before = (repo / "examples" / "worked_example" / "trial_log.csv").read_text()
    subprocess.run([sys.executable, str(repo / "examples" / "worked_example" / "run_worked_example.py")],
                   check=True, capture_output=True, cwd=tmp_path)
    assert (repo / "examples" / "worked_example" / "output.txt").read_text() == before
    assert (repo / "examples" / "worked_example" / "trial_log.csv").read_text() == log_before
