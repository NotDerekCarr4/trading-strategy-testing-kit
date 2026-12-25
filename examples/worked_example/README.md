# Worked example: made-up monthly momentum rule on SYNTHETIC data

> **MADE UP.** The rule is invented for this kit, and the prices come from a seeded random walk. None of the numbers say anything about a real strategy or real markets.

This folder shows the kit used from start to finish, in the order given in the main [README](../../README.md).

| File | Step |
|---|---|
| `preregistration.md` | The plan, written before running anything. |
| `preregistration.md.lock.json` | The SHA-256 lock of that plan. |
| `run_worked_example.py` | Runs the steps: lock check, rules-conformance check, in-sample variants, pick, out-of-sample once, pass bar. |
| `trial_log.csv` | Every variant logged: 3 in-sample trials, plus the out-of-sample run of the pick, which is not counted again. |
| `oos_returns.csv` | Out-of-sample daily returns after costs, strategy and benchmark. |
| `pass_bar.json` | Example thresholds for this made-up example only. |
| `output.txt` | What the script prints. |
| `results_summary.md` | The filled-in results summary, with the rules-conformance line at the top. |

Run it:

```bash
python examples/worked_example/run_worked_example.py
```

What happens: the rules-conformance check passes. All three lookbacks lose to buy and hold in-sample. The best of them in-sample (lookback 3 months) is picked, and out of sample it fails the example pass bar: CAGR -0.80% vs 12.86% for buy and hold, Sharpe -0.001 vs 0.824. The made-up idea is dropped, as the preregistration's stop rule said. A synthetic random walk has no real momentum to find, so this is the expected kind of result, and it shows what a finished, honest write-up of a failed test looks like.
