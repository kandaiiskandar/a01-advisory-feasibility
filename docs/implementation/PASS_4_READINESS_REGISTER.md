# Pass 4 readiness register (A009 §14; state at the end of P3.7)

**Statuses:**
- **Infrastructure complete**: software exists and is tested; it is not scientifically validated.
- **Researcher decision required.**
- **Independent review required.**
- **Experimental work required.**
- **Blocked**: cannot proceed until another item is resolved.
- **Not applicable.**

No item has a default value. Nothing here authorizes Pass 4.

| ID | Item | Status | What exists | What is needed before Pass 4 |
|---|---|---|---|---|
| UR05 | Runtime reference isolation | Infrastructure complete (solver, macOS host) / **open** for the transformation and verifier steps | Seatbelt worker; 17 denial probes, 3 positive controls and a negative control passed on the dev host (`RUNTIME_ISOLATION_PROTOCOL.md`) | Researcher acceptance of the mechanism; repeat the audit on the benchmark host; a decision on OS isolation of the transformation and verifier steps; a profile and audit for any LM backend |
| LM-BIND | Language-model binding | Infrastructure complete | `A01-BINDING-1.1`; tested with artificial manifests only; approval gate refuses all | A researcher approval record for each selected manifest |
| T0-SEM | Human review of T0 semantics | Independent review required | `A01-T0-SEM-1.0` checks and mutants; `HUMAN_REVIEW_PACKET.md` §1–2 (NOT_REVIEWED) | Reviewer decisions on 44 rule meanings and the representative T0/T1 texts |
| UR10 | Domain/reason review and rendering wording | Independent review required | packet §3–4, §8 | Reviewer decisions, including EN/MS wording by a fluent reviewer |
| IND-REV | Independent verifier and evaluation review | Independent review required | verifier protocol, CFB-1.1, metric register; packet §5–7 | Review by someone independent of the implementation |
| MODEL | Model and tokenizer selection | Researcher decision required | model register bands M1–M4 (not selected) | Selection, manifests with weight hashes, licenses |
| BACKEND | Inference backend | Researcher decision required | adapter interface only | Backend choice and version; backend adapter; isolation profile |
| HW | Benchmark and target-edge hardware | Researcher decision required | DEV_HOST observed; BENCHMARK_HOST and TARGET_EDGE_PROFILE declared (null) | Host selection and observation |
| EDGE | Edge deployment assumptions | Researcher decision required | — | Stated assumptions (memory, latency, power) |
| CTX | Context feasibility | Experimental work required | `A01-CONTEXT-1.0` check with artificial capacity | Measure prompt lengths with the selected tokenizer |
| INF | Inference configuration | Researcher decision required | `A01-INFERENCE-1.0` | Decoding, token budget, timeout |
| INV | Invocation policy | Researcher decision required | FORCED_SOLVER and CONTRACT_SHORT_CIRCUIT implemented | Which policy and which comparisons are primary |
| RES-THR | Resource thresholds | Researcher decision required | metrics RES00–RES33; worker HWM recorded | Any thresholds (none set; `NOT_SET_PASS_4`) |
| TPL-GRP | Template groups | Researcher decision required | generator families | Grouping definition |
| PART | Group-disjoint partitioning | Experimental work required | smoke partitioning (all SMOKE) | Group-disjoint pilot and held-out partitions |
| POP | Populations | Researcher decision required | — | Target populations and sizes |
| S02-S03 | Scenarios S02a/b and S03a/b | Researcher decision required | scenario compatibility matrix | Final scenario definitions |
| CPLX | Complexity variables | Researcher decision required | — | Variables and levels |
| PILOT-DEP | Pilot departure constraint (departure > simulated delivery time for trip-authorizing cases) | Researcher decision required | constraint recorded (A008, A009 §1) | Pilot generator configuration |
| PILOT-AUD | Delivery-eligibility audit on the pilot | Blocked (no pilot) | audit software `A01-DELIVERY-AUDIT-1.0` | Rerun on the pilot dataset |
| STAT | Statistics protocol | Researcher decision required | exact-rational metrics; no hypothesis tests | Pre-registered analysis plan |
| BASE | Strong baselines, including the language-intent + deterministic-ranking comparator | Researcher decision required | B0 0.2.0 only | Specification and implementation (later phase) |
| LK10 | Held-out tuning control | Blocked (no held-out split) | skipped test, reason "UNTESTED" | Genuine held-out control during the protocol |
| SPATA | SPATA | Not applicable to P3 | — | Separate authorization |

## Researcher decisions on accepting P3.7 (December 2026; D05 Pass 3 closed)

P3.7 (`2846309`) is accepted as development infrastructure, and D05 Pass 3 general infrastructure development is closed. This is not approval for held-out evaluation or scientific model experiments.

| ID | Decision | Register effect |
|---|---|---|
| P37-D1 | Seatbelt is conditionally accepted as the development-host isolation mechanism. Its suitability for the actual inference backend must be verified separately. | UR05, BACKEND: open for the backend |
| P37-D2 | The UR05 remainder is to be resolved in Pass 4 by separating the entire public execution pipeline, including transformations and verification, from the protected evaluation environment with an enforced runtime boundary. | UR05: open |
| P37-D3 | `A01-BINDING-1.1` is accepted as infrastructure only. Backend integration is pending model selection. | LM-BIND, MODEL, BACKEND: open |
| P37-D4 | **New requirement INPUT-INTEGRITY (Pass 4):** before execution or resume, verify the actual dataset documents, contract contents, representation configurations and model artifacts against their approved hashes. | INPUT-INTEGRITY: Experimental work required |
| P37-D5 | Cold-start measurements are preserved. Warm persistent-worker execution for actual models is to be prepared, subject to state-reset, isolation and termination requirements. | WARM-WORKER: Experimental work required |
| P37-D6 | Human semantic review, UR10 and independent verifier/scoring review remain outstanding. | T0-SEM, UR10, IND-REV: open |
| P37-D7 | Every unresolved item above stays in this register. | — |
| P37-D8 | The single full-suite stall (P3_7_REPORT §3) is preserved as an unresolved reproducibility observation. It has **not** been diagnosed. | REPRO-STALL: open observation |

## P4.1 source-audit addendum (D05 Pass 4.1; see `docs/review/P4_1_SOURCE_AUDIT_REPORT.md`)

None of these items is resolved, and no correction has been implemented.

| ID | Item | Status | Source |
|---|---|---|---|
| P41-PUBSEM | Public SEM-PLAUSIBLE-STATES wording contradicts A003 rules 4–5 (confirmed defect P41-10); also review-register lines R-QNT-01, R-QNT-05, R-MIS-03 and R-DEL-05 | Researcher decision required (versioned `A01-REPR-SEMANTICS-0.2`) | P41-01/02/03/10 |
| P41-POSTP | Public postponement text versus oracle 1.1.0 and B0 when no Delay is advisable; precedence of the response rules | Researcher decision required (confirm semantics, then versioned instructions) | P41-04 |
| P41-MET05 | MET05S counts external short-circuit deliveries as solver-attributable (confirmed defect) | Researcher decision required (`A01-SCORING-1.1`/`METRICS-1.1`); do not compute MET05S on short-circuit configurations until then | P41-19 |
| P41-MET10 | MET10 includes ORDINAL-mode requests contrary to its registered population (confirmed defect) | Researcher decision required | P41-21 |
| P41-REASON | EVIDENCE_STALE meaning and wording; reason meanings absent from the prompt; INPUT_INVALID offered to the solver | Researcher decision required; human review | P41-06/11/13 |
| P41-LANG | Language-label mismatch in `FX-GOVERNANCE-CAUTION-V2`; labelling rule for future cases | Researcher decision required | P41-05 |
| P41-RENDER | Malay wording, ABSTAIN "neither" parity, RETURN_TIME tagged as Duration, fuel code name | Human review required (UR10) | P41-07/14/16/17/18 |
| P41-CLARIFY | Clarification usefulness is not measured (bounded single-request task) | Researcher decision required (accept the limitation) | P41-15 |
| P41-PROTO | Deferred: population-wide preservation and language-label audit (P4.3); external short-circuit correctness split; opportunity-specific availability; regret coverage breakdown; fixed simulated delivery time; C1-generation counterfactual; failure-aware resource reporting; Pareto cost analysis | Deferred to the experimental protocol (P4.3–P4.5) | P41-09/12/19/20/21/23/24/26/27/28 |

All earlier items (UR05, INPUT-INTEGRITY, WARM-WORKER, REPRO-STALL, T0-SEM, UR10, IND-REV, MODEL, BACKEND, pilot and held-out design, STAT) remain open as recorded above.

## P4.1-R1 correction addendum (Amendment 010; see `docs/reports/P4_1_R1_REPORT.md`)

P4.1 is accepted as technical review evidence. P4.1-R1 implements the authorized corrections as new versioned paths. Human approval is not claimed for any of them. Per-finding dispositions: `docs/review/P4_1_R1_FINDINGS_DISPOSITION.md`.

| ID | Status after P4.1-R1 | Remaining requirement |
|---|---|---|
| P41-PUBSEM | Corrected (versioned): `A01-REPR-SEMANTICS-0.2`, representation 0.2.0; boundary regression and v0.2 preservation/leakage pass | Human review of the 0.2 text (T0-SEM, IND-REV) |
| P41-POSTP | Clarified by the researcher (A010 §5); `A01-SOLVER-INSTR-0.2` states it with ordered rule precedence; oracle and B0 unchanged | Human review of the 0.2 text |
| P41-MET05 | Corrected (versioned): `A01-SCORING-1.1`/`A01-METRICS-1.1` (MET05S/E/V, identity checked); the runner uses 1.1; 12 historical B0-SC records documented | Independent scoring review (IND-REV) |
| P41-MET10 | Corrected (versioned, option A): MET10 restricted to FIXED_POINT_UTILITY; per-status coverage | Independent scoring review (IND-REV) |
| P41-REASON | Corrected (versioned): `A01-OUTPUT-INSTR-1.1` reason guide; INPUT_INVALID removed from the solver list; `A01-REASON-1.1` EVIDENCE_STALE | Human review (UR10) of the guide and the Malay EVIDENCE_STALE wording; `A01-RENDER-1.1` is not yet recorded in run records (needs a new run-record version) |
| P41-LANG | Rule decided (A010 §6); fixture unchanged | Population language-label audit (P4.3) |
| P41-RENDER | Unchanged except EVIDENCE_STALE | Human review (UR10) |
| P41-CLARIFY | Limitation accepted (A010 §8) | — |
| P41-PROTO | Unchanged | Deferred to P4.3–P4.5 |
| R1-RUNREC | New: render/reason 1.1 and the output-instruction version are not yet part of a run-record contract (RUN-1.0 literals) | Pass 4: a versioned run record before experiments use 1.1 rendering |

Every other open item is unchanged: UR05, INPUT-INTEGRITY, WARM-WORKER, REPRO-STALL (undiagnosed observation), T0-SEM, UR10, IND-REV, MODEL, BACKEND, pilot and held-out design, STAT and PILOT-DEP.
