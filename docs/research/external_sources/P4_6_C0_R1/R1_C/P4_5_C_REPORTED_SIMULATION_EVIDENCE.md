# P4.5-C — Reported simulation evidence recovery
Status: HISTORICALLY_REPORTED, not independently reproduced. Derived from AM02 §14 and AM01 §19. No new simulation executed. Earlier conversation retrieval identifies a reported Python/NumPy/SciPy Monte Carlo run (13 December 2026, 14:26:19 UTC), not actual code or files.

## Reported configuration
Seed 20261214; 4,000 replicates per condition; 499 percentile-bootstrap resamples; groups 30/60/120; group size 6; paired disagreement .10; correlation .20; true paired difference −.05 (NI boundary) or 0 (equality); margin .05; Dirichlet-multinomial. Exact RNG, parameterization, test implementation, software versions, failure handling, and raw output unavailable. Candidate alpha .05 and power target .80 are unapproved.

## Values carried forward from AM02 §14 (percent)
| Method | Boundary G30 | G60 | G120 | Equality power G30 | G60 | G120 |
|---|---:|---:|---:|---:|---:|---:|
| Group t | 9.025 | 6.9 | 6.725 | 48.825 | 68.175 | 90.2 |
| Percentile bootstrap | 9.5 | 7.525 | 6.675 | 50.575 | 68.85 | 90.15 |
| Betting | 0 | 0 | .075 | .05 | 6.425 | 48.025 |
| Hoeffding | 0 | 0 | 0 | 0 | 0 | 0 |

The reported results suggest inflated boundary error for t/bootstrap and low power for conservative alternatives. None establishes a validated procedure. Do not treat reported zero rejections as proof of zero error. No conclusion beyond these specific reported conditions.

## Reproducibility gap
Missing: original script/notebook, input condition grid, RNG algorithm and stream allocation, exact joint outcome generator, correlation calibration, bootstrap resampling and interval conventions, t/betting/Hoeffding formulas and decision rules, dependency versions, raw replicate records or aggregates, logs and source/output hashes. Do not invent these. A replacement study requires distinct identifier, approved specification and separate authorization; it is not exact reproduction.

AM02 candidate validation grid (proposal): G 12/30/60/90/120; m 3/6/10; disagreement .02/.05/.10/.20/.40; correlation 0/.1/.2/.4; margins .03/.05/.075/.10; interior null, boundary, equality, superiority; unequal sizes, sparse/degenerate outcomes, alternative dependence, coverage and stability. Exclude impossible combinations. Validate case-weighted estimand and joint error/power; no final method selected.
