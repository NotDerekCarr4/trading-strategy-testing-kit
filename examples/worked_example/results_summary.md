# Results summary: made-up monthly momentum rule (SYNTHETIC data)

> **MADE UP.** Invented rule, synthetic prices. Nothing here says anything about a real strategy.

**Rules-conformance check: PASS** (run before any performance number; checks: lookahead, schedule, costs, one-day timing lag)

Rules file: `preregistration.md`, SHA-256 `1174e3fcbad47a9ebbf9668a8fb6852cf5e34f6a822537efa1564e793150f2c9`, locked on 2026-12-24. Lock check at the end: UNCHANGED

## What was tested

- Hypothesis (made up): holding a synthetic asset only after months when it is above its close N month-ends earlier might beat holding it all the time on a risk-adjusted basis.
- Universe and data: one made-up asset; synthetic daily closes, seed 11, 2012-01-03 to 2024-12-31.
- Costs and fills: 10 bps per side on every change in position; fills at the decision close; benchmark pays 10 bps once.
- In-sample: 2013-01-01 to 2019-12-31. Out-of-sample: 2020-01-01 to 2024-12-31.
- Variants tried: 3. Trials in the log after this test: 3 (the out-of-sample row repeats the pick and is not counted again).

## In-sample results

| Variant | CAGR | Sharpe | Max drawdown | Benchmark CAGR | Benchmark Sharpe | Benchmark max drawdown |
|---|---|---|---|---|---|---|
| Lookback 3 months | -0.49% | 0.027 | -34.16% | 5.41% | 0.407 | -25.93% |
| Lookback 6 months | -1.24% | -0.034 | -34.58% | 5.41% | 0.407 | -25.93% |
| Lookback 12 months | -1.35% | -0.037 | -33.97% | 5.41% | 0.407 | -25.93% |

In-sample pick, and the rule used to pick it: lookback 3 months, the highest in-sample Sharpe.

## Out-of-sample result (opened once)

| | CAGR | Sharpe | Max drawdown |
|---|---|---|---|
| Pick: lookback 3 months | -0.80% | -0.001 | -32.00% |
| Benchmark: buy and hold the synthetic asset | 12.86% | 0.824 | -19.93% |

## Pass bar

Example thresholds for this made-up example only.

| Check | Threshold | Value | Result |
|---|---|---|---|
| Strategy CAGR minus benchmark CAGR | at least 0 | -0.1367 | FAIL |
| Strategy Sharpe minus benchmark Sharpe | at least 0 | -0.8247 | FAIL |
| Strategy max drawdown | no worse than -35% | -32.00% | PASS |

**Overall: FAIL**

## Departures from the preregistration

- None. The preregistration said the harsher cost case would not be run in this small example, and it was not.

## Limits

- Synthetic prices from a random walk have no real momentum to find, so a failure here is expected and says nothing about momentum in real markets.
- One made-up asset, one cost level.
- The signal and the fill use the same close, which is a simplification: in practice you'd need the signal just before the close. A stricter test would fill at the next open or close.
- A pass on past data does not mean the strategy will make money.

## Decision

- Stop. The in-sample pick failed the pass bar out-of-sample, which is one of the stop rules written in the preregistration.
