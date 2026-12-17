# R1-B reconciliation notes — proposed review items

Basis: current AM01–AM04 Markdown snapshots, B1–B6 digests, Pass 1 discovery report. No repository code inspected independently; no amendment or closure.

| Item | Evidence and required disposition |
|---|---|
| Partition | AM01 §12, AM02 §7, AM03 MCB02/APR02 and Pass 1 AC-07: D04 family-disjoint versus proposed construction-disjoint. Prepare formal amendment and delimit generalization. |
| Binding | AM01 §23, AM02 §4, Pass 1 AC-06 and §7: RUN-1.1 carries BINDING-1.0; BINDING-1.1 is LM approval. Do not implement proposed BINDING-1.2 until exact compatibility reconciled. |
| R1-RUNREC | AM04 §4 and Pass 1 §7: open run-record requirement for corrected versions, not itself a reset schema. Preserve distinct warm-reset evidence contract. |
| T0–T3 and baseline | AM01 §§6–8, AM02 §2; Pass 1 §8: existing representation code and OP register. B0-F proposed freeze of B0 0.2.0 subject to binding; LM-INTENT schema pending. T2/T3 exact retention not proof of real-world safety. |
| Runtime policy | AM02 §3 and Pass 1 AC-10: candidate MLX-LM conflicts with committed dependency policy. Explicit amendment required. |
| Failure-aware time | AM01 §16, AM02 §11 and AM03 MCB21 propose infinity for no valid completion with missing timing separate. B5 digest proposes deadline-capped duration. These are different estimands; capped time cannot silently replace failure-aware p95. |
| Eligibility/weighting | AM02 §§9,12 and AM03 MCB25 specify proposed case-weighted primary, group-weighted supporting estimates; failed eligible attempts retained. Final inference remains unapproved; reconcile B5 neutrality with existing working proposal. |
| Readiness | AM04 §§1,7: source readiness register authoritative. Map B6 blockers to repository IDs; do not close by documentation. |
| Phase naming | AM04 §5 describes P4.6-C technical characterization after implementation; B6 proposes C0–C6 implementation roadmap. Reconcile phase naming rather than silently supersede. Distinguish C1 diagnostic from C1 infrastructure package. |
| Statistical artifacts | AM02 §14 reports preliminary simulation, source and outputs unrecovered; no inferential method approved. Recover R1-C evidence. |

Preserve full original drafts and source approval wording as open recovery items. Source registration does not authorize changes to original artifacts or execution.
