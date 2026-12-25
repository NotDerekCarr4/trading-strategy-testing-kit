# Trial log: data dictionary

One row per run you look at. Add rows with `scripts/trial_log.py append`, which fills in `trial`, `rules_sha256` and `running_total` for you. The blank log is `trial_log.csv`.

| Column | What to put there |
|---|---|
| `trial` | Row number, starting at 1. Filled in automatically. |
| `date` | Date the run was logged, YYYY-MM-DD. |
| `study` | Name of the idea or test. |
| `variant` | Which version was run, for example "lookback 6 months". |
| `rules_file` | Path to the preregistration or rules file that was run. |
| `rules_sha256` | SHA-256 of that rules file at the time of logging. Filled in automatically. If it differs from the lock, the rules changed. |
| `period` | `in-sample`, `out-of-sample`, or `other` (for example a cost check). |
| `outcome` | Short result, for example "Sharpe 0.50, CAGR 6.1%". Include losing results. |
| `selected` | `yes` if this variant was the one picked to check out-of-sample, otherwise `no`. |
| `counts_as_trial` | `yes` for each new variant. `no` for a row that repeats a variant already counted, such as the out-of-sample run of the in-sample pick. |
| `running_total` | Number of counted trials so far, including this row. Filled in automatically. |
| `notes` | Anything a reader would need, such as why a variant was added or dropped. |
