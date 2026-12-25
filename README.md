# Trading strategy testing kit

I'm NDC4, a manual stock trader learning to use automated trading systems, built around clear rules and market techniques, to develop alpha (returns that beat the market). This repo is a set of blank templates and small scripts for testing a trading idea without fooling yourself. It goes with my other repo, [trading-strategies-tested](https://github.com/NotDerekCarr4/trading-strategies-tested), which has the lessons I learned and the results of tests that failed. This one is the paperwork and the checks, ready to copy.

Passing everything in this kit does not mean a strategy will make money. It only means the test was set up so the result is harder to fool yourself with.

## How to use it, in order

1. **Write the rules down first.** Copy `templates/preregistration.md` and fill in every section: hypothesis, universe, data, exact rules, costs and fills, in-sample and out-of-sample dates, every variant, the pass bar, and what would make you stop.
2. **Lock the rules file.** `python scripts/lock_rules.py lock my_rules.md` records its SHA-256 and the time. Later, `verify` tells you if the file changed.
3. **Check the code follows the rules, before looking at any results.** `tests/conformance_example.py` shows a schedule check (a monthly signal only changes at the month-end close) and a lookahead check (the signal on a day doesn't change when later data is removed).
4. **Try the variants on the in-sample period only, and log every one.** `python scripts/trial_log.py append ...` adds a row and keeps the running count. Log the losers too.
5. **Pick one variant using the in-sample results only.**
6. **Open the out-of-sample period once, for the pick only.**
7. **Compare with a benchmark after costs, against the pass bar you wrote down.** `python scripts/check_pass_bar.py returns.csv pass_bar.json` reports CAGR, Sharpe and max drawdown for both, and PASS or FAIL for each check you set.
8. **Write up the result** in `templates/results_summary.md`, which starts with the rules-conformance PASS/FAIL line, and go through `templates/review_checklist.md`.

See it done end to end on a made-up rule and synthetic data in [examples/worked_example](examples/worked_example/).

## Why each step exists

- **Preregistration.** Writing the plan before the test keeps you from adjusting the rules or the pass bar to fit the result. The Center for Open Science describes preregistration as "specifying your research plan in advance of your study" ([COS](https://www.cos.io/initiatives/prereg)).
- **Locking.** A SHA-256 hash changes if the file changes at all, so you can show the rules you tested are the ones you wrote down. SHA-256 is part of the Secure Hash Standard ([NIST FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final)).
- **Rules-conformance check.** A signal that uses later data, or changes at times the rules don't allow, can make a backtest look better than the rules really are. Checking this before seeing results means you fix bugs without being tempted by the numbers.
- **Counting every trial.** If you try many versions and report the best, the best one is partly luck. Bailey and López de Prado write that "the most important piece of information missing from virtually all backtests published in academic journals and investment offerings is the number of trials attempted" ([The Deflated Sharpe Ratio, 2014](https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf)). Their deflated Sharpe ratio, which adjusts for the number of trials, is implemented in [trading-strategies-tested](https://github.com/NotDerekCarr4/trading-strategies-tested/blob/main/backtest_tools/deflated_sharpe.py).
- **In-sample pick, out-of-sample once.** If you look at the out-of-sample results and then choose, that period is no longer unseen.
- **Benchmark after costs.** A strategy that makes money can still be worse than simply holding the benchmark, and costs can decide the result.

## What each file does

| File | What it is |
|---|---|
| `templates/preregistration.md` | Blank plan to fill in before testing. |
| `templates/trial_log.csv` | Blank trial log (header only). |
| `templates/trial_log_data_dictionary.md` | What each trial log column means. |
| `templates/results_summary.md` | Blank results write-up, with the rules-conformance PASS/FAIL line at the top. |
| `templates/review_checklist.md` | Checklist to go through before trusting or sharing a result. |
| `templates/pass_bar.example.json` | Pass bar file with every threshold left empty (`null`) for you to fill in. |
| `scripts/lock_rules.py` | Records a rules file's SHA-256 and time, and checks later whether it changed. |
| `scripts/trial_log.py` | Adds rows to the trial log and counts the trials. |
| `scripts/check_pass_bar.py` | Compares strategy and benchmark returns after costs on CAGR, Sharpe and max drawdown, using your thresholds. |
| `tests/conformance_example.py` | Example rules-conformance checks on a made-up monthly rule, plus two deliberately broken versions the checks catch. |
| `tests/test_kit.py` | Tests for all of the above. |
| `examples/worked_example/` | The whole process filled in for a made-up monthly rule on synthetic data. |

## Running it

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q                                   # tests, including the conformance example
python examples/worked_example/run_worked_example.py  # the worked example
```

The scripts need Python 3.9 or newer. The lock and trial log scripts use only the Python standard library; the pass bar checker and the examples use pandas and numpy.

## Not financial advice

This kit is shared as-is for research. It is not financial advice, and past results, backtested or not, do not predict future returns.

## License

The code and templates are under the [MIT License](LICENSE).
