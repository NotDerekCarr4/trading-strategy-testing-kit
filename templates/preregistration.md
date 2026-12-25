# Preregistration: [short name of the idea]

Written on: [YYYY-MM-DD]
Author: [name or handle]

Fill this in **before** running any backtest of the idea. Then lock it:

```bash
python scripts/lock_rules.py lock templates/preregistration.md
```

If you change anything after locking, that is a new trial. Write down what changed and why, log it in the trial log, and relock with `--relock` so the earlier version stays on record.

## 1. Hypothesis

- What do I think happens, and why would it happen?
- [ ]

## 2. Universe

- Which stocks, ETFs or other instruments?
- How is the list chosen, and as of when? (Use the list as it was known at the time if you can, so delisted names are not left out.)
- [ ]

## 3. Data

- Source, frequency (daily, hourly, ...), and date range:
- Price type (split-adjusted, total return with dividends, ...):
- Known gaps or limits in the data:
- What have I already seen of this data? (If the idea came from looking at a period, that period is not a clean out-of-sample test.)
- [ ]

## 4. Exact rules

Write them so someone else could code them without asking you anything.

- **When decisions are made:** [for example, at the close of the last trading day of each month]
- **Entry:** [ ]
- **Exit:** [ ]
- **Position sizing:** [ ]
- **What is held when there is no position:** [cash, the benchmark, ...]
- **Anything else (filters, rebalance timing, ties):** [ ]

## 5. Costs and fills

- Cost per side (commission, spread, slippage), in bps or currency:
- When is a trade filled? (same close, next open, ...):
- A harsher cost case to run as a check:
- [ ]

## 6. Dates

- In-sample (used to compare and pick variants): [start] to [end]
- Out-of-sample (opened once, after the pick is made): [start] to [end]

## 7. Variants

- List every variant I will try, before running any of them:
  1. [ ]
  2. [ ]
- Number of variants this test adds to my trial log: [ ]
- How the one variant to check out-of-sample is picked (in-sample only): [for example, highest in-sample Sharpe]

## 8. Pass bar

Decide now what counts as a pass. Fill in `pass_bar.json` with the same numbers.

- Benchmark: [for example, buy and hold of an index fund, total return]
- Strategy CAGR must beat the benchmark CAGR by at least: [ ]
- Strategy Sharpe must beat the benchmark Sharpe by at least: [ ]
- Strategy max drawdown must be no worse than: [ ]
- Strategy max drawdown compared with the benchmark's: [ ]
- Other checks (for example, trade-level measures): [ ]
- Period the pass bar is judged on: [out-of-sample]

## 9. What would make me stop

- [For example: the rules-conformance check fails and I cannot fix it without changing the rules]
- [For example: the in-sample pick fails the pass bar out-of-sample]
- [For example: the result depends on one year or one cost assumption]

## 10. Rules-conformance checks to run before looking at results

- [ ] The signal does not use later data (lookahead check).
- [ ] The signal only changes when the rules say it can (schedule check).
- [ ] Costs are charged on every trade.
- [ ] The position starts only after the signal is known.
