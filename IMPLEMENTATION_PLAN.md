# A01 implementation plan — V1.0

**Current scope: documentation package only. First authorized phase when researcher says begin: P3.0.** No actual experiment, dataset generation or SPATA in this package. Use CLAUDE.md and AGENTS.md. D05 Pass 4 controls frozen protocol; Pass 5 executes preliminary smoke evaluation after readiness. Software tests in earlier authorized phases are distinct from held-out scientific runs.

## Target tree (planned, not yet initialized)
```
a01-advisory-feasibility/
  CLAUDE.md AGENTS.md RESEARCH_CONTEXT.md README.md
  IMPLEMENTATION_PLAN.md ACCEPTANCE_CRITERIA.md
  pyproject.toml uv.lock .python-version .gitignore
  docs/research/                         # supplied D01-D05
  docs/prior_research/                   # supplied summaries
  docs/implementation/                   # supplied registers
  docs/reports/P3_X_REPORT.md
  references/P01-P05/ references/P06-P10/
  configs/contracts/sc_syn_01.json ... sc_syn_04.json
  configs/{complexity_profiles,utility_rubric,generation_config,split_config,experiment_config}.json
  schemas/{case,candidate,reference,output,run}.schema.json
  data/{fixtures,synthetic,historical,domain_reviewed,protected_references,manifests}/
  data/raw/aai2026/                       # read-only; missing inputs
  src/a01/
    domain/{evidence,candidate,preferences,contract,case,output}.py
    contracts/{validity,uncertainty,admissibility,governance}.py
    generators/{synthetic,scenario_families,complexity,splitting}.py
    baselines/{deterministic,preference_parser,ranker,templates}.py
    representations/{base,t0_narrative,t1_structured,t2_masked,t3_delegated}.py
    verification/{output_verifier,reason_codes}.py
    adapters/{base,mock}.py
    evaluation/{metrics,preservation,binding,resources}.py
    experiments/{runner,manifest}.py
    cli.py
  reference_oracle/{README.md,exhaustive,preference_reference,utility_reference,validate_fixtures}.py
  tests/{unit,integration,property,fixtures,regression,leakage}/
  scripts/{generate_dataset,build_references,validate_dataset,run_baselines}.py
  results/{runs,summaries,manifests}/
```

## Sequential phases
| Phase | Required implementation | Exit artifact and dependencies |
|---|---|---|
| P3.0 | Inspect workspace, initialize Python 3.11/3.12 + uv, lock dependencies, scaffold, research docs and boundaries; preserve supplied files | P3_0_REPORT; no generators, contracts, model code or inference |
| P3.1 | Immutable typed schemas; four synthetic fixtures and explicit contract composition; validity, uncertainty, semantic scope | CT tests and schemas/configs; requires P3.0 acceptance |
| P3.2 | Generate hand-worked fixtures and up-to-36 smoke cases with independent exhaustive oracle; protect references; groups and hashes | dataset manifest, family compatibility/retry log, LK tests; requires P3.1; no 360-case pilot yet |
| P3.3 | Complete B0 parser/ranker/templates with controlled Malay/English grammar and explicit unsupported handling | documented grammar and regression results; requires oracle and P3.2 |
| P3.4 | T0–T3 matched rendering/masking/static delegation; cost, lift, provenance and residual operations | preservation tests and representation manifests; P3.3 |
| P3.5 | Common verifier, raw vs delivered records, independent scorer and binding | MET/VT tests; P3.4 |
| P3.6 | Adapter interface and mock; resource instrumentation, optional backend design only | mock cases and measured instrumentation validation; exact models/downloads separately authorized |
| P3.7 | Integrated runner, CLI, manifests, property and leakage checks | deterministic/mock integration audit and readiness report; no actual model pilot |
| D05 Pass 4 | Researcher freezes model/hardware, cost/quality thresholds, statistical design, actual split counts | approved protocol; no held-out tuning |
| D05 Pass 5 | Authorized smoke evaluation and readiness decision | actual report; D06 pilot results later; D07 conditional only |

For every phase: inspect, plan, implement only approved scope, test, report actual command/exit/result, traceability, decisions/deviations, limitations, GO/CONDITIONAL GO/NO-GO, stop. No implied authorization of next phase. Use separate dev/cal/test. Agent must not optimize to support hypothesis or hide negative findings. For P3.0 keep original exports unmodified, add missing source requests to limitations, no source placeholders presented as actual data.
