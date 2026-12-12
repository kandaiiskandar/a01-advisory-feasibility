# Blockers, missing inputs and unresolved requirements (append-only)

Supplements `KNOWN_LIMITATIONS.md` V1.0 (unchanged; DR17). Status: OPEN unless stated otherwise. "Blocks" names the earliest phase that cannot proceed as specified without the item. Synthetic work may proceed only with approved, visibly artificial fixtures. Nothing below may be filled with invented maritime values.

## P3.0 inventory (11 December 2026)

### A. Missing source artifacts (researcher must supply)
| ID | Item | Evidence of absence | Blocks |
|---|---|---|---|
| MI01 | P01 PDF (Abel et al. 2016) | SOURCE_REGISTER; not in `references/` | Nothing in P3.1–P3.7; citation verification only |
| MI02 | AAI2026 final manuscript PDF (original bytes) | SOURCE_REGISTER; summary only | A01-HIST; exact classifier reconstruction |
| MI03 | `10_A18_1_STEP2_AUDIT_REPORT.md` (original bytes) | SOURCE_REGISTER; summary only | A01-HIST provenance checks (DT12, R17) |
| MI04 | Raw CSVs `raw_weather_sea.csv`, `raw_marine_era5_sea.csv`, `raw_marine_mfwam.csv`, `prediction-register.csv`; original classifier scripts; provenance manifest | `data/raw/aai2026/` holds only a README | A01-HIST (all); HIST leakage/provenance checks stay NOT APPLICABLE, not passed |

### B. Domain decisions (D05.1 DV01–DV11): all open
Vessel envelope, area/horizon, mandatory evidence, authoritative restrictions, vessel-specific thresholds, freshness/coverage, uncertainty/missing-data policy, graduated scope, fallback, independent assessors, utility rubric. These block **A01-DOM and any domain-grounded claim**. They do not block A01-SYN if synthetic fixtures are approved.

### C. Specification decisions needed for upcoming phases
| ID | Unresolved requirement | Source | Blocks |
|---|---|---|---|
| UR01 | Explicit composition and version of SC-SYN-01…04 for a single case (CF06) | D05.2, D05.3 | P3.1 |
| UR02 | Evidence-status enums at three levels and the record→scenario mapping (CF03) | D04 §4.1, D05.1–3 | P3.1 |
| UR03 | Synthetic freshness/expiry rule for S06 ("expired synthetic policy") and snapshot expiry semantics. Must be an artificial parameter, not a maritime τ_j. | D05.1, D05.2 | P3.1 (CT07, schema), P3.5 (VT03) |
| UR04 | Schema technology: Pydantic models as source of truth with exported JSON Schema, or hand-written `schemas/*.schema.json` (with a `jsonschema` dependency); schema version string (D05.2 gives `A01-1.1`) | D05.2, D05.3 | P3.1 |
| UR05 | Which shared schema module the reference oracle may import, and how the import/process boundary is enforced (DR25) | D05.3, LK02 | P3.1 design, P3.2 |
| UR06 | Synthetic utility rubric: weights w_j, fuel-burden score mapping ("specify actual fuel score mapping before testing"), return/departure-time component mappings. Provisional fixed-point scale 10000, τ_use=8000, δ_use=300 need explicit approval as **artificial** fixture values. | D05.3, DR07 | P3.2 (hand-worked fixture Y={A}; DT06) |
| UR07 | Split interpretation (CF01) and group/split sizes | D04 §11, D05.2 | P3.2 |
| UR08 | Complexity counting rules: branching measure b ("fix definition"), tokenizer for l | D04 §8, D05.2 | P3.2 (K profiles), P3.4 |
| UR09 | Interpretation of USEFUL vs ACCEPTABLE labels | DECISION_REGISTER open issues, D05.2 | P3.2 |
| UR10 | Controlled Malay/English grammar, am/pm context rule, ambiguity and fallback policy | D05.1, D05.3 | P3.3 |
| UR11 | Explicit predicate for every reason code, including comparative codes (e.g. PREFERRED_FUEL_BURDEN) | D05.1 | P3.5 |
| UR12 | Peak-memory method on target hardware (process tree, unified memory) | D05.3 | P3.6 |
| UR13 | D05 Pass 4: model families/quantization/runtime, target device, τQ, εs, τA, B, Lmax, cost objective, ΔC_min, statistical design | D04 §§9, 11; DR12 | Pass 4 / any held-out evaluation |
| UR14 | Version-control policy for `data/` and `results/` (DR20); initial git commit (DR21) | P3.0 | P3.2 (manifests need commit hashes) |

### D. Environment findings
- EF01: the host's Homebrew Python 3.12.15 and 3.14 have a broken `pyexpat`/libexpat link. The project uses a uv-managed CPython (DR18). Other projects on this machine that use Homebrew Python and need `xml`/`plistlib` will hit the same failure. Not repaired here.
- EF02: the development machine is an Apple M3 Pro with 36 GiB RAM, running macOS 26.2 (25C56). Observed, but **not** declared as the target device; target hardware is pending (UR13).

## P3.1 update (11 December 2026)

Status changes only; P3.0 rows above are not edited.

| ID | New status | Basis |
|---|---|---|
| UR01 | RESOLVED: A001/DR-003, implemented as `SC-SYN-COMPOSE/1` | Amendment 001 |
| UR02 | RESOLVED: A001/DR-002. Record→scenario precedence is proposal P-01, pending review | Amendment 001 |
| UR03 | RESOLVED for P3.1: A001/DR-004 (fixture timestamps, half-open validity, injected clock). No forecast-age limit or uncertainty-growth model was introduced. S06 "expired synthetic policy" generation remains P3.2 | Amendment 001 |
| UR04 | RESOLVED: A001/DR-005 (Pydantic canonical, generated JSON Schema). Case schema version `A01-1.1` | Amendment 001 |
| UR14 | PARTIAL: initial commit made (DR21-A1). The `data/`/`results/` policy (DR20) is still OPEN and needed before P3.2 | P3.0 review |
| UR05 | OPEN: oracle import boundary. P3.1 provides the solver-facing/administrative/annotation module split and AST boundary tests; the oracle process boundary is P3.2 | |
| **RD-01** | **NEW, OPEN (blocks complete S11b bypass prevention):** semantic types derived from candidate content. See DR27 | `P3_1_IMPLEMENTATION_PLAN.md` §9 |
| RD-02 | NEW, proposed: composed fixture contract file layout (DR28) | |
| UR06, UR07, UR08, UR09, UR10, UR11, UR12, UR13 | Unchanged, OPEN (later phases) | |

## P3.1-R1 update (11 December 2026)

Status changes only; earlier rows are not edited.

| ID | New status | Basis |
|---|---|---|
| RD-01 | **RESOLVED.** Derived semantic scope `SCOPE-DERIVE/1` relative to `ReferenceTrip` | A002/SR-01…03; A003 |
| RD-02 | **RESOLVED.** One composed file per contract version | A002/SR-05 |
| UR14 | **RESOLVED for policy** (DR20 decided; documentation and ignore rules). Hash and manifest formats for external artifacts are decided in P3.2 | A002/SR-06 |
| UR05 | OPEN. Reference isolation is a run-harness responsibility (P3.2+); `.gitignore` is explicitly not isolation | A002/SR-06 |
| UR06 | OPEN, extended. No utility for Delay (A003/OD-3) | A003 |
| UR11 | OPEN, extended. Predicate for the reserved `POSTPONEMENT_NO_EXPOSURE_AUTHORIZED` | A003/OD-3 |
| NQ-1 | **NEW, OPEN** (not blocking R1). Time reallocation along an unchanged route signature | A003 |
| NQ-2 | **NEW, OPEN** (P3.2). CAUTION family composition when unscheduled Delay is supported | A003; OD-9 |
| CF04, UR07–UR10, UR12, UR13 | Unchanged, OPEN (later phases) | |

## P3.2 update (11 December 2026)

Status changes only; earlier rows are not edited.

| ID | New status | Basis |
|---|---|---|
| NQ-1 | **RESOLVED for the pilot** (single continuous segment). Multi-segment equivalence is deferred | A004/DS-01 |
| NQ-2 | **RESOLVED** (CAUTION composition; compatibility matrix) | A004/DS-03 |
| UR05 | **PARTIAL.** Static and data-level foundations are implemented. Runtime isolation and access-denial tests remain **OPEN and blocking held-out evaluation** | A004/DS-07; `REFERENCE_ISOLATION_DESIGN.md` §3 |
| UR06 | **RESOLVED for synthetic smoke** (rubric A01-RUBRIC-1.0, artificial). Mixed-action numerical utility stays undefined by design | A004/DS-04 |
| UR14 | **RESOLVED** (manifest format A01-ARTIFACT-1.0) | A004/DS-06 |
| UR10 | OPEN. Malay and mixed templates are not reviewed by native speakers | A004/DS-04 |
| UR11 | OPEN. Acceptable patterns cover status and plan only; reason codes are deferred | A004 |
| NQ-3 | **NEW, OPEN.** Unspecified postponement with an admitted Delay: oracle INDETERMINATE, never generated | A004 |
| NQ-4 | **NEW, OPEN.** Acceptable patterns for V OUT_OF_DOMAIN: undefined, never generated | A004 |
| NQ-5 | **NEW, OPEN (reported).** The K3 clause target 7–10 is unattainable with the frozen contract (measured maximum 5) | A004 |
| NQ-6 | **NEW, OPEN (reported).** Utility granularity versus τ_use: S02 and S03 have a useful alternative only in K3 | A004 |
| MI04 / HIST, DOM | Unchanged, **BLOCKED** until the original source data and domain validation are supplied | A004/DS-09 |
| CF04, UR07–UR09, UR12, UR13 | Unchanged, OPEN (later phases) | |

## P3.3 update (December 2026)

| ID | Status | Basis |
|---|---|---|
| NQ-3 | **RESOLVED** (alternative (c)) | A005 §1 |
| NQ-4 | **RESOLVED** (ABSTAIN or VERIFIED_FALLBACK, reason OUT_OF_DOMAIN) | A005 §2 |
| NQ-5 | **ACCEPTED** (measured shortfall; W_clause proposed for Pass 4) | A005 §3 |
| NQ-6 | **ACCEPTED** (wording corrected; S02a/b and S03a/b required for Pass 4) | A005 §4 |
| UR10 | **PARTIAL.** Controlled grammar, phrase table and limitations documented; semantic correspondence reviewed by the implementer only. Native-speaker validation remains OPEN and is not claimed | A005/BD-02; `B0_SUPPORTED_GRAMMAR.md` §5 |
| UR05 | **OPEN and blocking held-out evaluation.** P3.3 adds B0 static checks only | A005 §6.D; `REFERENCE_ISOLATION_DESIGN.md` |
| UR11 | OPEN. B0 reason codes are provisional; predicates and verification are P3.5 | A005/BD-05 |
| Pass 4 readiness | OPEN: population-label refinement (A), independent template groups (B), grouped stratification (C), S02a/b and S03a/b, W_clause and the unmeasured n_e, n_o, d, b, l | A005 §§3, 4, 6 |
| HIST/DOM | Still BLOCKED pending source data and domain validation | unchanged |

## P3.4 update (December 2026)

| ID | Status | Basis |
|---|---|---|
| UR10 | **PARTIAL, OPEN.** The phrase table is accepted with qualifications by the researcher (A006 §2). Six template variants are proposed (not applied). The parser boundary is corrected. Native-speaker validation remains open and is not claimed | A006 §§2–3 |
| UR11 | OPEN (P3.5). Final common output schema, reason-code predicates and delivery verifier | A006 §4 |
| UR11-A | **NEW, mandatory for P3.5.** Rendering is bounded by ρ(a) and the permission set; existing facts are distinguished from new recommendations; an unscheduled Delay never authorizes a replacement time | A006 §4 |
| UR05 | **OPEN and blocking held-out evaluation.** P3.4 adds static representation isolation and LK08 only | A006 §14 |
| Pass 4 | OPEN: invocation policy for empty sets (forced vs short-circuit); tokenizer selection for token counts; metric separation of correct response vs useful advisory availability; earlier A005 readiness items | A006 §§1, 12, 13 |
| HIST/DOM | Still BLOCKED pending source data and domain validation | unchanged |

## P3.5 update (December 2026)

| ID | Status | Basis |
|---|---|---|
| UR11 | **IMPLEMENTED for the synthetic track** (common schema, register, predicates, verifier, suppression). Semantic correctness of explanations not verifiable at delivery | A007 §6 |
| UR11-A | **IMPLEMENTED** (7 templates, scope equality and permission checks, EN/MS) | A007 §7 |
| UR10 | **PARTIAL, OPEN.** Unchanged; B0 parser not expanded; Malay rendering text unreviewed | A007 §1 |
| T0-SEM | **NEW, OPEN, required before any experiment.** Relation-sensitive T0 narrative tests and semantic review (clarification A) | A007 §1 |
| UR05 | **OPEN and blocking held-out evaluation.** P3.5 adds static verification isolation and in-process negative controls only | A007 §9 |
| Pass 4 | OPEN: invocation policy choice (FORCED_SOLVER vs CONTRACT_SHORT_CIRCUIT); per-model tokenizer; population-label refinement and earlier A005/A006 items | A007 §16 |
| P3.6 | OPEN: memory, energy and token instrumentation (fields exist with NOT_MEASURED/NOT_APPLICABLE status) | A007 §15 |
| HIST/DOM | Still BLOCKED pending source data and domain validation | unchanged |

## P3.6 update (December 2026)

| ID | Status | Basis |
|---|---|---|
| T0-SEM | **Software IMPLEMENTED** (`A01-T0-SEM-1.0`, 863/863 systematic and 41/41 hand-written mutants detected). **Human review OPEN and required before any experiment.** | A008 §3; `T0_SEMANTIC_REVIEW.md` §6 |
| P3.6 instrumentation | **IMPLEMENTED for the synthetic track**: tokens (model tokenizer pending), memory and energy (UNAVAILABLE) | A008 §§7–11 |
| UR05 | **OPEN and blocking held-out evaluation.** P3.6 adds static adapter isolation and child-process measurement only | A008 §16 |
| UR10 | **PARTIAL, OPEN.** Unchanged | A007 §1 |
| LM-BIND | **NEW, OPEN.** A versioned binding admitting LANGUAGE_MODEL solvers, with model manifest identity, is required before any model execution | A008 R8-04 |
| PILOT-DEP | **NEW, OPEN (Pass 4).** Pilot generation must make every trip-authorizing candidate depart strictly after the simulated delivery instant. Rerun `A01-DELIVERY-AUDIT-1.0` on the pilot | A008 §2 |
| Pass 4 | OPEN: model selection and manifests; per-model tokenizer and chat template; benchmark host and target edge profile; invocation policy; inference configuration; earlier A005–A007 items | A008 §§6, 12, 13 |
| HIST/DOM | Still BLOCKED pending source data and domain validation | unchanged |

## P3.7 update (December 2026)

| ID | Status | Basis |
|---|---|---|
| UR05 | **Solver isolation IMPLEMENTED and audited on the macOS dev host** (17/17 denied, 3/3 allowed, negative control detected). **OPEN** for OS isolation of the transformation and verifier steps, for a repeat of the audit on the benchmark host, and for any LM backend profile | A009 §5–6 |
| LM-BIND | **Infrastructure IMPLEMENTED** (`A01-BINDING-1.1`, artificial manifests only). Real execution blocked until a researcher approval (Pass 4) | A009 §8 |
| T0-SEM | Software implemented; **human review OPEN** (packet prepared, NOT_REVIEWED) | A009 §13 |
| UR10 | **OPEN** (packet §3–4, §8) | A009 §13 |
| PILOT-DEP | **OPEN (Pass 4)**; the delivery audit must be rerun on the pilot | A009 §1 |
| Pass 4 | OPEN; see `PASS_4_READINESS_REGISTER.md` | A009 §14 |
| HIST/DOM | Still BLOCKED pending source data and domain validation | unchanged |
