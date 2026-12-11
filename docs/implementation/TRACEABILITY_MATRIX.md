# Research traceability register — planned mappings (not implemented)

| ID | Source / requirement | Target component | Verification / phase |
|---|---|---|---|
| R01 | D04 §4 nonempty uncertainty, evidence applicability | contracts/validity.py, uncertainty.py | CT03/06/07, DT07; P3.1 |
| R02 | D04 §5 contract relative soundness | contracts/admissibility.py | CT01–05; P3.1 |
| R03 | AAI2026 §III/Table I, D05.2 semantic type set and C0–C3 | contracts/governance.py | CT08–10, VT08/14/15; P3.1/5 |
| R04 | D04 §3 immutable original task | domain/case.py | CT11, hash equality; P3.1/4 |
| R05 | D05.2 S01–S12, K profiles | generators/ | DT01–05/14; P3.2 |
| R06 | D04 §10 independent reference | reference_oracle/ | DT06, forbidden import, LK02; P3.2 |
| R07 | D05.2 groups/label isolation | splitting.py, renderer allowlist, separate reference process | LK01–10; P3.2/4/7 |
| R08 | D04 §6 hard/soft preference, D05.1 eligible utility refinement | baselines/preference_parser.py, ranker.py | B0 grammar/boundary tests; P3.3 |
| R09 | D03 B0 necessity test, D04 residual task | baselines/deterministic.py, templates.py | B0 regression, H6 later; P3.3 |
| R10 | D04 §7 lift and preservation, D05.3 T0–T3 | representations/, evaluation/preservation.py | mapping, equivalent input, loss invariants; P3.4 |
| R11 | D04 §8 residual complexity | representations/ metadata | fixed DAG count rules and delegation; P3.4 |
| R12 | D04 §5 output/fallback, D05.1 reason codes | verification/ | VT01–08/11; P3.5 |
| R13 | D04 §10 independent scores and availability | evaluation/metrics.py | VT09–13, MET01–13; P3.5 |
| R14 | AAI2026 §VI future binding, D05.2 | evaluation/binding.py | VT14–15, MET14; P3.5 |
| R15 | D03 §6 cost, D04 §9 configuration | adapters/, evaluation/resources.py | actual instrumentation, MET15–18; P3.6 |
| R16 | D04 §11 reproducibility, D05.3 manifest | experiments/runner.py, manifest.py | DT15, integration audit; P3.7 |
| R17 | A18.1 audit constraints | data/raw/aai2026, provenance | hash/time/source checks, HIST blocked until sources |
| R18 | D04 §§12–15 falsifiability and no-go | protocol/report | H1–H6, Pass 4–D06; not yet authorized |
| R19 | D03 strong composite competitor | future B9c/B9d | conditional after representation effect; deferred |

For each completed phase append actual path, test ID, command, commit and result. Never mark research hypothesis verified by software tests alone.
