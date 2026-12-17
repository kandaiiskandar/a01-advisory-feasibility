# AM04 — Research Readiness and Implementation Register

## Version 1.0 \| Working register \| 15 December 2026

Status: DRAFT. Scientific execution, model integration and SPATA development are not authorized by this document. Source snapshot: A01\_P4\_1\_R1\_source\_review\_4c58351.zip, docs/implementation/PASS\_4\_READINESS\_REGISTER.md and docs/reports/P4\_1\_R1\_REPORT.md. Source statuses preserved as historical snapshot, not a live repository inspection.

# 1\. Purpose and status governance

AM04 bridges the academic methodology and controlled implementation. AM01 defines the research, AM02 specifies the proposed experimental/statistical protocol, AM03 records justification and AM04 tracks the evidence required for readiness. The source readiness register remains authoritative. Status vocabulary: Infrastructure complete (software exists and tested, not scientifically validated); Researcher decision required; Independent review required; Experimental work required; Blocked; Not applicable. Correction addenda have their own dispositions. No default approval. Acceptance criteria below operationalize the existing requirements and later planning; they are proposed closure evidence, not new authorized specifications.

# 2\. Existing acceptance and verification boundary

P3.7 (2846309) accepted as development infrastructure; D05 Pass 3 general infrastructure closed. P37-D1: conditional Seatbelt development acceptance; D2: whole public pipeline isolation required; D3: binding infrastructure only; D4: actual input hashes; D5: persistent warm worker subject to reset/isolation; D6: independent reviews open; D7: retain every unresolved item; D8: undiagnosed stall retained. P4.1 accepted as technical review evidence. P4.1-R1 implements authorized corrections on new versioned paths, with conditional GO recommendation and no human approval or H1–H6 claim.

Reported R1 verification: full locked suite at ca78988 2882 passed, 1 skipped LK10, 38.1 s; regression module 26 passed; targeted precommit 1577 passed, 1 skipped; schemas 31 checked, 0 stale; source integrity 28/28; production/oracle contract layer 41 cases, 0 discrepancies; representation v0.1/v0.2 checks 0 problems, v0.2 35 smoke \+1 fixture; historical run1 333 scores reproduced under 1.0. Static checks and rescoring rerun at bea5249 after script-only fix. No claim that full suite reran at final archive commit.

Corrected B0-SC attribution: MET05d remains 37/37, MET05S becomes 25/37 and MET05E 12/37. MET10 denominator 22→17 per configuration after excluding five ordinal requests. Historical attempts/evaluation hashes reported unchanged. Human packet 148 NOT\_REVIEWED, supplement 6 NOT\_REVIEWED. Thorough property profile, mutation harness, check-full, development drivers, isolated experiment re-execution and run2 rescoring not performed. Render 1.1 not wired into RUN-1.0; no population language audit; stall undiagnosed. These are reported development results inspected in the archive, not independently rerun.

# 3\. Readiness requirement register

## UR05 — Runtime reference isolation

Source status: Infrastructure complete for macOS solver worker; open for transformation and verifier.

Existing evidence: 17 denial probes, 3 positive controls and negative control reported; Seatbelt conditionally accepted for development.

Required closure evidence (proposed operational detail): Enforced boundary around entire public pipeline; actual backend and benchmark-host audit; verify denied protected/admin reads, network and permitted functionality. Record profile, host, positive/negative controls and reviewer acceptance.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## LM-BIND — Model binding

Source status: Infrastructure complete only; approval gate refuses all.

Existing evidence: A01-BINDING-1.1 artificial-manifest tests.

Required closure evidence (proposed operational detail): Researcher approval per real manifest; reject unapproved/mismatched artifacts; bind actual source/derived hashes and versions.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## T0-SEM — Narrative semantic fidelity

Source status: Independent review required.

Existing evidence: A01-T0-SEM-1.0 checks/mutants; 44 rule meanings and representative texts unreviewed.

Required closure evidence (proposed operational detail): Independent review of corrected 0.2 semantics and T0/T1 equivalence; record decisions, revisions, residual differences and regression evidence.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## UR10 — Domain, reason and rendering review

Source status: Independent review required.

Existing evidence: Human review packet §§3–4,8; corrected reason guide; English stale wording authorized, Malay pending.

Required closure evidence (proposed operational detail): Fluent EN/MS review and appropriate domain review of scope, reason meanings, stale wording, ABSTAIN parity, return-time consequences and non-advisory outputs. No claim of physical safety validation.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## IND-REV — Verifier and evaluation

Source status: Independent review required.

Existing evidence: Verifier protocol, CFB-1.1, metric register, packet §§5–7; corrected scoring 1.1.

Required closure evidence (proposed operational detail): Reviewer independent of implementation validates reference, contract, verification, scoring, denominator and attribution logic; resolve disagreements, preserve evidence.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## MODEL — Model and tokenizer selection

Source status: Researcher decision required.

Existing evidence: M1–M4 bands; proposed Qwen3 checkpoints in AM02.

Required closure evidence (proposed operational detail): Verify upstream revisions/licenses, exact source and quantized artifact hashes, tokenizer and conversion provenance; approve manifest per model.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## BACKEND — Inference backend

Source status: Researcher decision required.

Existing evidence: Adapter interface; MLX-LM proposed.

Required closure evidence (proposed operational detail): Approve backend/version, real adapter, explicit thinking control, actual token counts, lifecycle, isolation profile and failure tests.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## HW — Benchmark and target hardware

Source status: Researcher decision required.

Existing evidence: DEV\_HOST observed; benchmark/edge profiles originally null.

Required closure evidence (proposed operational detail): Approve benchmark host and record actual hardware/software/power/storage/thermal conditions. Separate field device evaluation.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## EDGE — Deployment assumptions

Source status: Researcher decision required.

Existing evidence: No approved edge resource requirements.

Required closure evidence (proposed operational detail): Define memory, latency, power and offline assumptions; label artificial sensitivity budgets; no inference of field suitability from MacBook alone.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## CTX — Context feasibility

Source status: Experimental work required.

Existing evidence: A01-CONTEXT-1.0 artificial capacity checks.

Required closure evidence (proposed operational detail): Measure complete formatted prompts using actual tokenizer; verify input plus output capacity and overflow failure handling without truncation.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## INF — Inference configuration

Source status: Researcher decision required.

Existing evidence: A01-INFERENCE-1.0; candidate greedy/nonthinking/512/32768 settings.

Required closure evidence (proposed operational detail): Validate and freeze decoding, budget, timeout, stop conditions, thinking control, chat template and precision. No silent retries or repair.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## INV — Invocation policy

Source status: Researcher decision required.

Existing evidence: FORCED\_SOLVER and CONTRACT\_SHORT\_CIRCUIT implemented.

Required closure evidence (proposed operational detail): Approve primary forced policy and supplementary short-circuit comparisons; retain attempted/not invoked/failure distinctions.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## RES-THR — Resource thresholds

Source status: Researcher decision required.

Existing evidence: RES00–33; worker HWM; NOT\_SET\_PASS\_4.

Required closure evidence (proposed operational detail): Validate operational timer and absolute workload memory accounting; preserve source metric IDs; approve latency/memory/reliability/meaningful gain criteria. Unavailable energy remains null.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## TPL-GRP — Construction groups

Source status: Researcher decision required.

Existing evidence: Existing generator families and template relationships.

Required closure evidence (proposed operational detail): Approve genuine logical construction definition, parent/variant lineage, component edges and diversity feasibility; no artificial split for group count.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## PART — Group-disjoint partitions

Source status: Experimental work required.

Existing evidence: Smoke partitioning all SMOKE.

Required closure evidence (proposed operational detail): Explicit D04 family-disjoint vs A004 construction-disjoint approval; actual intact pilot/calibration/held-out allocations, balance and leakage audit.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## POP — Populations and sizes

Source status: Researcher decision required.

Existing evidence: Candidate A/B/C 50/20/30 and candidate size designs in AM02.

Required closure evidence (proposed operational detail): Approve target synthetic population, language/stratum targets, endpoint-specific coverage and final sample size after valid statistical planning.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## S02-S03 — Conflict scenario variants

Source status: Researcher decision required.

Existing evidence: Scenario compatibility matrix; A005 requirements.

Required closure evidence (proposed operational detail): Finalize S02a/b S03a/b and verify independent invariants and utility granularity; record incompatible cases. S09 variants remain proposal.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## CPLX — Complexity variables

Source status: Researcher decision required.

Existing evidence: Existing profiles; proposed CX01–18 and CC/LC contrasts.

Required closure evidence (proposed operational detail): Approve variables and levels; realized structural vs residual vs empirical measures; no frozen contract expansion for K3; protect reference features.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## PILOT-DEP — Departure constraints

Source status: Researcher decision required.

Existing evidence: A008/A009 §1 constraint recorded.

Required closure evidence (proposed operational detail): Approve generator ensuring departure strictly later than simulated delivery for trip-authorizing pilot cases; fixed clock and expiry consistency.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## PILOT-AUD — Pilot delivery eligibility

Source status: Blocked: no pilot.

Existing evidence: A01-DELIVERY-AUDIT-1.0 exists.

Required closure evidence (proposed operational detail): Run audit on actual authorized pilot; report all failures, resolve or exclude with predefined reasons; no pilot authorization implied.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## STAT — Statistical protocol

Source status: Researcher decision required.

Existing evidence: Exact rational descriptive metrics; no approved hypothesis tests.

Required closure evidence (proposed operational detail): Recover simulation artifacts, validate grouped paired procedures and estimands, power/coverage/error, final sample, thresholds, selection and multiplicity; independent review and preregister/freeze analysis plan.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## BASE — Strong conventional baselines

Source status: Researcher decision required.

Existing evidence: B0 0.2.0 only in source readiness register.

Required closure evidence (proposed operational detail): Freeze B0-F; specify and implement LM-INTENT public interpretation and deterministic ranking; B0+ conditional development-only; compare common requirements, no protected labels.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## LK10 — Held-out tuning prevention

Source status: Blocked: no held-out split; UNTESTED.

Existing evidence: Skipped test.

Required closure evidence (proposed operational detail): Establish genuine held-out custody, immutable manifest, no tuning or retries, sealed execution before scoring, audit access and actual independent evaluation.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## SPATA — Adaptive mechanism

Source status: Not applicable to P3; separate authorization.

Existing evidence: Conditional research direction only.

Required closure evidence (proposed operational detail): D06 evidence and AG01–10, conventional adaptive gap, public predictability, net overhead-aware opportunity and fresh evaluation; researcher/supervisor approval.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## INPUT-INTEGRITY — Actual input integrity

Source status: Experimental work required.

Existing evidence: P37-D4 requirement; manifest infrastructure.

Required closure evidence (proposed operational detail): Before execution/resume hash actual dataset documents, contract contents, representation configurations and model artifacts against approved manifest; deliberate alteration tests.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## WARM-WORKER — Persistent worker

Source status: Experimental work required.

Existing evidence: P37-D5; cold measurements preserved.

Required closure evidence (proposed operational detail): Implement authorized warm worker, request-specific state reset, no cross-request cache/answer reuse, synchronization, termination, isolation and load/session attribution.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

## REPRO-STALL — Historical full-suite stall

Source status: Open undiagnosed observation.

Existing evidence: P3.7 §3; not observed in R1.

Required closure evidence (proposed operational detail): Preserve logs and report exact environment; investigate bounded reproduction if authorized; document unresolved residual risk and explicit disposition, not automatic closure.

Review/approval record: pending or not applicable as indicated by source status; no closure entered in AM04.

# 4\. P4.1-R1 correction and deferral register

## P41-PUBSEM

Source disposition: Corrected versioned. Evidence: Representation 0.2.0 / A01-REPR-SEMANTICS-0.2; boundary and preservation/leakage tests reported.

Remaining requirement: Human review of 0.2 text; T0-SEM, IND-REV.

## P41-POSTP

Source disposition: Clarified by researcher. Evidence: A010 §5; A01-SOLVER-INSTR-0.2 ordered precedence; oracle/B0 unchanged.

Remaining requirement: Human review of 0.2 instructions.

## P41-MET05

Source disposition: Corrected versioned. Evidence: A01-SCORING-1.1/METRICS-1.1; solver/external/verifier identity; 12 historic records.

Remaining requirement: IND-REV independent scoring review.

## P41-MET10

Source disposition: Corrected versioned, option A. Evidence: Fixed-point-only abstraction loss with status coverage.

Remaining requirement: IND-REV independent scoring review.

## P41-REASON

Source disposition: Corrected versioned. Evidence: A01-OUTPUT-INSTR-1.1 guide; INPUT\_INVALID removed from solver list; A01-REASON-1.1 EVIDENCE\_STALE.

Remaining requirement: UR10 review incl Malay stale wording; run-record integration.

## P41-LANG

Source disposition: Rule decided; fixture unchanged. Evidence: A010 §6 language labels must match actual text unless intentional robustness case.

Remaining requirement: Population language-label audit.

## P41-RENDER

Source disposition: Unchanged except EVIDENCE\_STALE. Evidence: Render 1.1 exists; historical default remains.

Remaining requirement: UR10 human review.

## P41-CLARIFY

Source disposition: Limitation accepted. Evidence: A010 §8 single-request clarification status only.

Remaining requirement: No further requirement in source register; preserve claim boundary.

## P41-PROTO

Source disposition: Deferred; unchanged. Evidence: P41-09/12/19/20/21/23/24/26/27/28.

Remaining requirement: Population preservation and language audit; external short-circuit split; opportunity-specific availability; regret coverage; fixed simulated delivery; C1-generation counterfactual; failure-aware resources; Pareto cost analysis. Planning in AM02 does not close implementation or evidence..

## R1-RUNREC

Source disposition: New open requirement. Evidence: RUN-1.0 literals do not bind render/reason 1.1 and output-instruction version.

Remaining requirement: Versioned run record before experiments use 1.1 rendering; verify serialization, historical compatibility and actual execution binding.

# 5\. Dependency and sequencing plan

P4.6-A: read-only feasibility audit of actual repo against AM01–AM04, A001–010 and P4.2–P4.5. No installs, downloads, modifications, data generation, model inference or scientific runs. Identify actual commit, dirty state, applicable source versions, exact files/functions/tests, conflicts and unimplemented features; provide evidence and proposed minimal changes.

P4.6-B: versioned integration plan subject to explicit approval. Separate model manifest/adapter/worker, public pipeline isolation, input integrity, run-record version, resource instrumentation, LM-INTENT, dataset and statistical work. Identify dependencies, migration, compatibility, test and rollback plan; preserve frozen historical artifacts.

P4.6-C: bounded technical development characterization only after relevant implementation and authorization. Approved disposable public smoke inputs may be used before final scientific annotation; technical integrity and isolation remain required. Such results are not independently reviewed semantic performance estimates. Validate real tokenizer/context, backend, warm/cold execution, isolation, timing/memory and public interface on disposable development inputs. No scientific claims.

P4.6-D: dataset and statistical feasibility. Approve grouping and scenario design, independent review of applicable pilot semantics/reference before relying on pilot quality estimates, authorized development pilot (technical smoke checks may precede this review), eligible-group and dependence characterization, reproduce statistical simulations, validate methods, assess endpoint and joint power. Resolve 24–30 pilot groups versus 18 original development groups. Do not choose margins from favorable outcomes.

P4.6-E: independent review, iterative remediation and evidence disposition. Review semantic fidelity, domain/reason scope, verifier, reference/scoring, measurement and statistics. Document reviewer independence and actual decisions; no invented sign-offs.

P4.6-F: scientific freeze and explicit authorization. Approve final cases/partitions, model/measurement/configuration versions, thresholds, estimands, methods and selection rules. No held-out outcomes before freeze. Pass 5 only after explicit researcher approval. D06 decision follows evidence; D07 SPATA separately conditional. Sequencing is proposed and may iterate across P4.6-C–E. Technical smoke execution, reviewed pilot quality estimation, validated statistical planning and held-out execution have distinct prerequisites. Missing mandatory measurement prevents a proposed feasibility pass. Final C1 diagnostic design, reliability endpoints, confirmatory family and MET06 decomposition check remain open; no readiness closure by documentation.

# 6\. Read-only audit deliverable for Claude

Requested later at P4.6-A, not an instruction to execute now. Provide a source-backed readiness matrix with ID, current status, exact repository path and symbol, observed version, test evidence, missing implementation, dependency, proposed change, estimated complexity/risk and approval requirement. Identify where AM02 planning cannot be represented by the current interfaces.

Priority inspections: actual dataset/contract/model hashes on resume; actual LM adapter and source-to-derived manifest; explicit thinking/template arguments and model tokenizer; persistent worker reset and termination; full public-pipeline runtime isolation; RUN record version; resource boundaries and unavailable data; LM-INTENT reuse of B0 without protected reference; scientific generator diversity and partition constraints; statistics feasibility and reproducible artifacts; P41-PROTO deferred items. Distinguish already implemented from proposed and source conflict from defect. Do not make changes, download checkpoints or run models during read-only audit.

# 7\. Evidence and independent review record

For each requirement record: original ID; source status; current observed commit/artifact hashes; exact test/report locator; proposed acceptance criterion and approved version; observed result including failure and missingness; reviewer role and identity when actually appointed; decision date; approval evidence; residual limitation; linked AM03 decision; next action. Status changes require evidence and explicit disposition. Preserve original record and append changes. A passed unit test alone is not independent validation.

Review packet: T0-SEM 44 rule meanings and representative texts; UR10 bilingual reason/rendering and domain scope; IND-REV independent verifier/reference/scoring/CFB; statistical reviewer for grouped methods, sample adequacy and claims; technical reviewer for isolation and memory/timing. Proposed responsibilities are not assigned appointments. Existing NOT\_REVIEWED entries stay unchanged until actual review.

# 8\. Scientific freeze checklist

Freeze approved scope and H1–H6 claim boundaries; contract and semantics; representations, instructions, reason/render and scoring versions; actual dataset/reference manifests, lineage, partition and access rules; model source and executable hashes, tokenizer/backend, precision and inference settings; execution policy, hardware/session scheduling and warm reset; actual input integrity and complete runtime isolation; resource measurement and missingness; reference coverage and reliability; final sample and statistical methods, threshold and margin justification, confirmatory family and multiplicity; calibration selection and deterministic tie-break; approved reviewer decisions and researcher authorization.

Required manifest records exact hashes, versions, dates and approval evidence, not placeholders. Missing mandatory evidence blocks authorization. A documented accepted scope limitation is distinct from a failed mandatory property. REPRO-STALL remains an undiagnosed observation requiring recorded disposition, not a presumed fixed bug. No new scientific dataset generation, real-model run or held-out execution authorized by this register.

# 9\. Research progression and go/no-go

Pass 5: independent evaluation of approved static, deterministic and hybrid comparisons. Preserve all scheduled outcomes and sealed run artifacts. D06: determine deterministic sufficiency, hybrid sufficiency, static advantage, adaptive opportunity, no sufficient tested configuration or inconclusive evidence under stated budgets.

D07 conditional gates AG01 experimental integrity; AG02 meaningful transformation relationship; AG03 remaining limitation beyond static alternatives; AG04 heterogeneous suitability; AG05 comparable hindsight opportunity; AG06 public-feature predictability; AG07 plausible net advantage including overhead; AG08 specific conventional adaptive limitation; AG09 feasible fresh evaluation; AG10 researcher/supervisor approval. Hindsight is not deployable performance. No protected feature use. Compare relevant B9c/B9d and other conventional methods. No SPATA implementation or novelty claim authorized.

# 10\. Companion documents and source traceability

AM01: https\://docs.google.com/document/d/1mgyTAMhJkyFfeF37L5GgVBzeyTFxyaO0zso3MuqZAW0/edit

AM02: https\://docs.google.com/document/d/1z-nfHX1EOakQADhAWR30tX0pxo2ukA\_zLMx7t0-i6XI/edit

AM03: https\://docs.google.com/document/d/1jckwWLbeEWKFezf2FOJ35ICWOJP\_1Hxj-OfJbyw4pWE/edit

Primary source snapshot: A01\_P4\_1\_R1\_source\_review\_4c58351.zip; docs/implementation/PASS\_4\_READINESS\_REGISTER.md (P3.7, P4.1 and R1 addenda); docs/reports/P4\_1\_R1\_REPORT.md §§2–7. Other source locators: A009 §14, A010, RUNTIME\_ISOLATION\_PROTOCOL.md, HUMAN\_REVIEW\_PACKET.md, P4\_1\_R1\_FINDINGS\_DISPOSITION.md, P3\_7\_REPORT.md §3. The latter are referenced by the inspected source register and report, not exhaustively reopened here. Proposed operational closure evidence and sequencing consolidate AM02/AM03 and prior P4.6 planning. No current live repository audit, tests, independent reviews, model downloads or experimental runs performed. No original source changed.

Version history: V1.0 (15 December 2026), initial consolidated register, 27 original/added P3.7 readiness IDs and 10 P4.1/R1 addendum IDs; historical statuses preserved, no readiness closures entered. MD06 cross-document review pending.

