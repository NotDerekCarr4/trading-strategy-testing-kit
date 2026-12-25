# Review checklist

Go through this before trusting or sharing a result.

## Before running

- [ ] The preregistration is filled in completely: hypothesis, universe, data, exact rules, costs and fills, dates, variants, pass bar, and what would make me stop.
- [ ] Every variant is listed before any of them is run.
- [ ] The pass bar was chosen before any result was seen.
- [ ] The rules file is locked, and the lock is kept somewhere it cannot be quietly edited (for example a git commit).

## Before looking at results

- [ ] The rules-conformance check ran and its PASS/FAIL is written at the top of the results summary.
- [ ] The signal does not use later data.
- [ ] The signal only changes when the rules allow.
- [ ] Positions start only after the signal is known.
- [ ] Costs are charged on every trade, and a harsher cost case was run.

## Running the test

- [ ] Every variant, including the losers, is in the trial log.
- [ ] Variants were compared and picked on the in-sample period only.
- [ ] The out-of-sample period was opened once, for the pick only.
- [ ] No period was treated as out-of-sample if the idea came from looking at it.
- [ ] The rules file still matches its lock (`lock_rules.py verify`).

## Judging the result

- [ ] The strategy is compared with a buy-and-hold benchmark over the same dates, after costs.
- [ ] CAGR, Sharpe and max drawdown are all reported for both.
- [ ] The pass bar was applied as written, with `check_pass_bar.py` or the same arithmetic.
- [ ] The number of trials is reported next to the result.
- [ ] Any departure from the preregistration is written down.
- [ ] I have not changed the rules or the pass bar after seeing the out-of-sample result. If I did, it is a new trial and needs a new out-of-sample test.

## Sharing

- [ ] The write-up says what the test does not show.
- [ ] It says that past results do not predict future returns, and that it is not financial advice.
