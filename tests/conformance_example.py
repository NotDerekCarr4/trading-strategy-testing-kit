"""Rules-conformance test example: a monthly signal may only change at the month-end close.

MADE-UP EXAMPLE. The rule here is invented for this kit and is not a real strategy.

The made-up rule: at the close of the last trading day of each month, hold the
asset next month if its close is above its close N month-ends earlier, otherwise
hold cash. Because the decision is only made at the month-end close, the signal
must stay the same on every day in between.

Two checks, both meant to run BEFORE any performance number is looked at:

1. Schedule: the signal never changes on a day that is not a month-end.
2. Lookahead: the signal on day t does not change when data after day t is removed.

The same two checks, written more generally, are in the companion repo
trading-strategies-tested (backtest_tools/lookahead.py).

Run it:  python -m pytest -q
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def synthetic_prices(start: str = "2012-01-03", end: str = "2024-12-31", seed: int = 11,
                     annual_drift: float = 0.07, annual_vol: float = 0.16,
                     start_price: float = 100.0) -> pd.Series:
    """Daily closes from a seeded geometric random walk. NOT market data."""
    idx = pd.bdate_range(start, end)
    rng = np.random.default_rng(seed)
    dt = 1.0 / 252.0
    shocks = rng.normal((annual_drift - 0.5 * annual_vol**2) * dt, annual_vol * np.sqrt(dt), len(idx))
    return pd.Series(start_price * np.exp(np.cumsum(shocks)), index=idx, name="close")


def month_end_mask(index: pd.DatetimeIndex) -> pd.Series:
    """True on the last trading day of each month in ``index``.

    The very last row is only a month-end if it is the last business day of its
    month, so a partial final month is not treated as a decision day.
    """
    months = pd.Series(index.to_period("M"), index=index)
    is_last = months.ne(months.shift(-1))
    last = index[-1]
    if last != (last + pd.offsets.BMonthEnd(0)):
        is_last.iloc[-1] = False
    return is_last


def monthly_momentum_signal(close: pd.Series, lookback_months: int = 6) -> pd.Series:
    """1 = hold the asset, 0 = hold cash. Decided only at month-end closes.

    Uses only data up to and including each day.
    """
    me = month_end_mask(close.index)
    month_end_close = close[me]
    past = month_end_close.shift(lookback_months)
    decision = (month_end_close > past).astype(float)
    decision[past.isna()] = np.nan
    signal = decision.reindex(close.index).ffill()
    return signal.rename("signal")


def daily_momentum_signal_broken(close: pd.Series, lookback_months: int = 6) -> pd.Series:
    """BROKEN on purpose: re-decides every day, so it changes between month-ends."""
    past = close.shift(lookback_months * 21)
    sig = (close > past).astype(float)
    sig[past.isna()] = np.nan
    return sig.rename("signal")


def peeking_signal_broken(close: pd.Series, lookback_months: int = 6) -> pd.Series:
    """BROKEN on purpose: uses the next day's decision one day early."""
    return monthly_momentum_signal(close, lookback_months).shift(-1).rename("signal")


def off_schedule_changes(signal: pd.Series, allowed_change: pd.Series) -> list:
    """Rows where ``signal`` changes although a change is not allowed there."""
    if not signal.index.equals(allowed_change.index):
        raise ValueError("signal and allowed_change must share an index")
    prev = signal.shift(1)
    both_nan = signal.isna() & prev.isna()
    changed = ~(signal.eq(prev) | both_nan)
    changed.iloc[0] = False
    return list(signal.index[changed & ~allowed_change.astype(bool)])


def lookahead_violations(signal_fn, close: pd.Series, step: int = 5) -> list:
    """Rows where the signal at t changes when data after t is removed.

    Checks every ``step``-th row to keep the example quick.
    """
    full = signal_fn(close)
    bad = []
    for t in range(0, len(close), step):
        partial = signal_fn(close.iloc[: t + 1])
        a, b = full.iloc[t], partial.iloc[-1]
        if pd.isna(a) and pd.isna(b):
            continue
        if pd.isna(a) != pd.isna(b) or a != b:
            bad.append(close.index[t])
    return bad
