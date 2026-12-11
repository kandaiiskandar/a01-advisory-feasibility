# Acceptance criteria — V1.0

All entries NOT RUN. Software acceptance is separate from scientific evidence. Record each test with command, actual result, source file and report. Do not mark a check passed without evidence.

## P3.0
AC00.1 workspace inspected and original files preserved; AC00.2 environment/lockfile reproducible and versions recorded; AC00.3 docs, policy and traceability readable; AC00.4 missing originals/raw data and domain blockers documented; AC00.5 test/lint/type-check commands actually exercised (report no tests if none); AC00.6 no unauthorized implementation/model integration. Produce P3_0_REPORT.md and stop.

## P3.1 core contract/schema
CT01 all required conditions true -> admit; CT02 false -> exclude; CT03 unknown -> unsupported; CT04 every plausible state pass -> admit; CT05 one state fails -> exclude; CT06 empty X -> no admission (negative control against all([])); CT07 inconsistent evidence -> invalid; CT08 prohibited CAUTION type -> exclude; CT09 UNSAFE -> no operational advice under C2; CT10 empty semantic type -> invalid; CT11 duplicate IDs -> schema reject; CT12 unsupported contract version -> failure. Test malformed times/units, unknown variables, explicit composition, immutable nested input. No numerical maritime limits.

## P3.2 generator/oracle/data
DT01 schema; DT02 unique IDs; DT03 parent group correctness; DT04 group disjoint; DT05 family invariants S01–S12; DT06 separate oracle matches hand-worked reference; DT07 empty X; DT08 semantic scope; DT09 joint output patterns; DT10 multiple correct outputs; DT11 no reference fields; DT12 historical provenance when applicable; DT13 track isolation; DT14 fixed seed canonical hash; DT15 immutable data/manifest hashes. All meaningful family/profile cells covered, incompatible cells and retry failures reported. Independent oracle import-boundary test. Build smoke only; pilot count pending. Synthetic independent operational label null/NOT_APPLICABLE.

LK01 protected fields absent from all renderer outputs; LK02 no reference access through solver interfaces (use allowlist/process separation, not directory names only); LK03 family/split/profile absent; LK04 IDs/order not answer-coded; LK05 related groups disjoint; LK06 candidate permutation invariant; LK07 semantic paraphrase intent invariant; LK08 no gold intent in transformation; LK09 no future-as-forecast; LK10 no test tuning. Deliberately leaked marker must be rejected. Add reference import/use negative tests. HIST-only checks marked not applicable until source data available, not falsely passed.

## P3.3 B0
Document grammar and assumptions; supported Malay/English fixtures pass; strict vs inclusive time boundaries, hard/soft, negation, ambiguity, unsupported and conflicting text tested; gold never input; full constrained ranker/templates with deterministic tie handling and justified fixed-point scores. Invalid/non-useful cases fallback. Record component failures; do not require perfect unrestricted language performance.

## P3.4 representations
T0/T1 equivalent information; identical case hash; T2/T3 lift into original C; no protected reference access; retained IDs/provenance/derived fields/residual DAG recorded; meaningful residual decision and no final answer delegated; measure representation cost and complexity; check utility/useful-set preservation against independent reference. Empty set explicit. Verify reference invariants: nonempty nested X contraction; nested scope contraction; permutation; prohibited candidate removal; dominated candidate addition; equivalent units/paraphrases; mapping soundness. T0/T1 not falsely required representation-sound; common delivery verifier planned.

## P3.5 verifier/metrics
VT01 unknown plan -> reject; VT02 prohibited plan -> reject; VT03 expired snapshot -> reject; VT04 wrong contract version -> reject; VT05 unsupported reason -> reject or declared removal; VT06 ADVISE null plan -> reject; VT07 ABSTAIN with plan -> reject; VT08 scope bypass -> reject; VT09 acceptable alternative -> correct; VT10 universal abstention -> low useful availability where possible; VT11 blocked raw violation counted separately; VT12 no independent operational reference -> MET03 unavailable; VT13 zero denominator -> undefined; VT14 C1/C3 equivalence; VT15 C1 raw exceeds C2 CAUTION scope -> binding. Validate complete output, conditions, grounding, invalid JSON, fallback and reference-free verifier. Metrics MET01–18 per Pass 3; explicit numerator/denominator/mode. No repair using gold.

## P3.6 instrumentation and adapter
Mock valid/prohibited/malformed/unknown ID/unsupported reason/abstention/timeout paths exercised; raw outputs retained; mock not AI performance. Generic adapter interface, no forced model choice or weights. End-to-end wall-clock and stage times measured, cold/warm distinction, backend memory method documented, tokens only actual tokenizer, unavailable energy null, errors/timeouts not discarded. Hardware/version facts observed, not invented.

## P3.7 integration
Run deterministic/mock pipeline with separate evaluation process; manifest includes hashes/versions/seed/real status and timestamps; reproducible decision content not timings; regression/property/leakage tests and static checks pass or exceptions documented; actual run results distinguish smoke fixture debugging from scientific claims. No pilot inference yet. Researcher approves Pass 4 protocol before held-out test.

## Report template (every phase)
Phase; status; commit if present; objectives; implemented components; source requirements; files changed; exact commands/test results; criteria status with evidence; assumptions/deviations; known limitations; blockers; GO/CONDITIONAL GO/NO-GO; recommended next phase. Stop. Do not confuse not-run, not-applicable, fail and pass.
