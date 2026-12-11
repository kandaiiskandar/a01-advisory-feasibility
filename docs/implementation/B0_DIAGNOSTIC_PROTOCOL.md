# B0 execution paths and diagnostic protocol (A005/BD-06, BD-07)

## 1. Two separate execution paths

| | **B0** (deployable comparator) | **B0-ORACLE-INTENT** (diagnostic) |
|---|---|---|
| Entry point | `a01.baselines.b0.run_b0(document, contract, config)` | `a01.evaluation.b0_oracle_intent.run_b0_oracle_intent(case, contract, gold, config)` |
| Package | deployable `a01.baselines` | evaluation-only `a01.evaluation` |
| Inputs | original public case (including raw preference text), public synthetic contract, approved deployable configuration | the same, **plus** an explicitly supplied structured interpretation (the PROTECTED gold intent) |
| Preference intent | B0's own parse of the raw text | converted from the supplied interpretation; status always INTERPRETED |
| Decision core | `a01.baselines.decision.decide` | the same `decide` |
| `execution_path` / `parsed_intent.source` | `B0` / `B0_PARSER` | `B0_ORACLE_INTENT_DIAGNOSTIC` / `ORACLE_INTENT_DIAGNOSTIC` |
| Purpose | the conventional comparator | isolate ranking and output construction from preference parsing |
| Counts toward performance or cost claims | yes (in later authorized experiments) | **never** |

## 2. Separation safeguards (static and interface level)

| Safeguard | Test |
|---|---|
| `run_b0` has exactly the parameters `document, contract, config`: there is no hidden option for an intent, reference or gold data | `test_b0.py::test_b0_interface_accepts_no_intent_or_reference` |
| `B0Config` forbids unknown fields (`extra="forbid"`) | same test |
| `a01.baselines` imports only allowlisted solver-facing modules; never `a01.evaluation`, `a01.domain.reference`, administrative or annotation modules, `a01.generators` or `reference_oracle` | `tests/leakage/test_b0_isolation.py` |
| `a01.baselines` does no file-system or environment access (except reading an explicitly supplied configuration path in `config.load_config`) | same file |
| No identifiers or string literals that could key answers on families, profiles, seeds, partitions, canaries or protected data | same file |
| The decision core is imported only by `b0.py` and the diagnostic | same file |
| No `a01` module outside `a01.evaluation` imports `a01.evaluation` | `test_module_boundaries.py` |

Behavioural no-shortcut tests in `test_b0.py`:
- consistent renaming of the case, snapshot and plan identifiers maps the decision;
- candidate and evidence permutation leaves the proposal unchanged;
- the language label does not change the decision.

**Not established.** These safeguards are static and interface-level. They do **not** establish runtime isolation: a B0 process could still read reachable files. UR05 stays open; runtime access-denial tests are required before any held-out evaluation (`REFERENCE_ISOLATION_DESIGN.md` §3).

## 3. Reporting rules

- Report the two paths separately; never merge or average them.
- Score each output against the independent oracle (`A01-ORACLE-1.1.0`): acceptable iff (status, plan) is one of the oracle's patterns, and any required reason (OUT_OF_DOMAIN) is present.
- Classify each case:

  | Category | Meaning |
  |---|---|
  | `IMPLEMENTATION_DISAGREEMENT` | the diagnostic path is not acceptable: ranking or output code disagrees with the oracle given the correct intent (a software defect on one side, to be investigated and reported, never silently fixed in the expected values) |
  | `PARSER_LIMITATION` | the diagnostic path is acceptable but B0 is not |
  | `ACCEPTABLE_WITH_PARSE_DIVERGENCE` | B0 is acceptable although its parse differs from the gold intent (e.g. CLARIFY under material ambiguity) |
  | `ACCEPTABLE` | B0 is acceptable and its parse equals the gold intent |

- `smoke_v1` and fixture results are **development evidence only**. They are not held-out performance and not evidence for H2 or H6. The parser was written with knowledge of the templates that produced `smoke_v1`.
- B0's own acceptability is reported, not asserted in tests. Only software properties are asserted: zero implementation disagreements on the diagnostic path, labelled paths, and no protected content in B0 output.
- Oracle-intent results never enter B0 performance or cost claims.

## 4. Tooling

| Tool | Role |
|---|---|
| `scripts/run_b0_development.py --smoke-root <root> [--json out]` | runs both paths on `smoke_v1` and prints the categories; exit 1 on any implementation disagreement |
| `tests/property/test_b0_oracle_agreement.py` | random cases and random interpretations; compares every ranking intermediate and the output with the oracle |
| `tests/integration/test_b0_development.py` | rebuilds `smoke_v1` into a temporary directory and asserts the software properties above |
