# P3.7 implementation plan (Amendment 009)

The milestones were committed separately so that work could resume safely after a usage limit.

| Step | Scope | Commit |
|---|---|---|
| P3.7a–b | Seatbelt isolation, isolation audit, worker process lifecycle and termination | `c809938` |
| P3.7c | `A01-EXEC-ARTIFACT-1.0` (R8-05) and `A01-BINDING-1.1` (LM-BIND) | `ff8f86e` (with checkpoint) |
| P3.7d | Runner, manifests, evaluation boundary, integration scenarios | `c27778a` |
| P3.7c–d | JSON schemas; artifact version renamed to avoid the A004 label clash | `f095174` |
| P3.7e | P3.6 freeze (`HISTORICAL_ARTIFACTS_P3_6.sha256`) | `aa88202` |
| P3.7f | Human review packet; documents, registers, verification, report, bundle | `951a27a`, `cd9324b` and the final report commit |

**Reuse:**
- `execute_attempt` and `RunRecordV11` (P3.6) are unchanged;
- the frozen `score_run` is used through a scoring view;
- the existing representation, verifier and B0 code is unchanged.

**Explicitly not done:** see A009 §5.
