# P3 implementation: final summary (P3.0–P3.7)

**Scope:** A01 research software for an ARTIFICIAL synthetic advisory task. No language model has been selected, downloaded or executed, and no experiment has been run. None of the hypotheses H1–H6 is supported or refuted by anything below. All results are software-development evidence on hand-worked fixtures and the disposable smoke_v1 dataset.

## 1. Phases

| Phase | Commit | Delivered | Researcher outcome |
|---|---|---|---|
| P3.0 | `25497f2` | Repository, toolchain, integrity checks | next phase authorized |
| P3.1 | `852e795` | Domain schemas and the synthetic contract | revision P3.1-R1 authorized |
| P3.1-R1 | `21e61a2` | Semantic scope resolution and contract freeze (A003) | accepted as software readiness |
| P3.2 | `d76932e` | Synthetic dataset generator, independent reference oracle, leakage control, smoke_v1 (A004) | accepted as synthetic infrastructure |
| P3.3 | `a3b743b` | B0 deterministic baseline; reference semantics A01-ORACLE-1.1.0 (A005) | accepted as synthetic baseline infrastructure |
| P3.4 | `b67c709` | T0–T3 representations, B0 parser 0.2.0 (A006) | accepted as synthetic infrastructure |
| P3.5 | `043d11a` | Common verifier, reason register, scope-preserving rendering, run records, independent scoring and metrics, counterfactual binding (A007) | accepted |
| P3.6 | `88cfefe` | CFB-1.1, delivery-eligibility audit, T0-SEM software, solver adapters, execution policies, resource instrumentation (A008) | accepted as synthetic infrastructure |
| P3.7 | this phase | OS-enforced solver isolation and its audit, process termination, artifact integrity, LM binding 1.1 (artificial only), experiment runner and manifests, evaluation boundary, human review packet, Pass 4 readiness register (A009) | pending review |

## 2. What the software can do now

**Run a development experiment end to end.** On the fixtures and smoke data, with B0 or scripted mocks, the pipeline goes:
- public case → T0–T3 representation → solver (in-process, or in a Seatbelt-isolated worker) → common verification → scope-preserving delivery → sealed artifact (content hash + full SHA-256) → manifest → independent evaluation against protected references after verified finalization.

**Reproduce and audit a run:**
- deterministic content hashes across runs;
- resume without retry;
- explicit reruns as new attempts;
- duplicate and tampering detection;
- an ordered evaluation audit trail;
- a runtime isolation audit with denial probes, positive controls and a negative control.

**Protect historical integrity:** the V1.0 originals (MANIFEST.sha256) and the frozen records of every phase (HISTORICAL_ARTIFACTS*.sha256, through P3.6) are verified by tests.

## 3. What it cannot do yet (see `PASS_4_READINESS_REGISTER.md`)

- **Language models:** no model, tokenizer, backend or hardware has been selected; real execution is refused by the approval gate.
- **Isolation:** the transformation and verifier steps are not OS-isolated, and isolation is verified on one macOS host only.
- **Data:** there is no pilot or held-out dataset, and no group-disjoint partitioning.
- **Analysis:** no statistics protocol, no resource thresholds, and no strong baselines beyond B0.
- **Review:** human and independent review (T0 semantics, UR10, verifier and evaluation) has not been done; the review packet is entirely NOT_REVIEWED.

## 4. Where to look

- Decisions: `DECISION_REGISTER.md`, `DECISION_REGISTER_AMENDMENTS.md` (DR01–DR107).
- Limitations: `KNOWN_LIMITATIONS_AMENDMENTS.md` (1–48).
- Blockers: `BLOCKERS_AND_MISSING_INPUTS.md`.
- Traceability: `TRACEABILITY_LOG.md`.
- Amendments 001–009.
- Phase reports P3.0–P3.7.
