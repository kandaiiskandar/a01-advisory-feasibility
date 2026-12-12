# P4.1 findings: disposition after P4.1-R1 (Amendment 010)

This register is updated after P4.1-R1. It complements the frozen `P4_1_CONSOLIDATED_FINDINGS.md` and does not replace it. Each finding's evidence, classification and original proposal stay there.

**Dispositions:**
- **CORRECTED (versioned)**: a new versioned path implements the authorized correction. Historical versions are unchanged.
- **CLARIFIED**: documented in A010 §8 (or §5/§6). No code change.
- **NO CHANGE**: confirmed as correct; no action needed.
- **HUMAN REVIEW**: still awaits UR10 or IND-REV.
- **DEFERRED**: assigned to the experimental protocol (P4.3–P4.5).

No finding is closed by human approval. All review decisions remain NOT_REVIEWED.

| ID | Topic | Disposition | Where |
|---|---|---|---|
| P41-01 | Non-vacuity; R-QNT-01 abbreviated | CLARIFIED | A010 §8; code unchanged |
| P41-02 | Status precedence; R-QNT-05 abbreviated | CLARIFIED | A010 §8; code unchanged |
| P41-03 | R-MIS-03 versus A003 rules 4–5 | CORRECTED (versioned) + CLARIFIED | `A01-REPR-SEMANTICS-0.2` (A010 §2); A010 §8 |
| P41-04 | Postponement text when no Delay is advisable; rule precedence | CLARIFIED (researcher clarification of A005) + CORRECTED (versioned public text) | A010 §5; `A01-SOLVER-INSTR-0.2`; targeted fixture test |
| P41-05 | Language label of `FX-GOVERNANCE-CAUTION-V2`; labelling rule | CLARIFIED (researcher decision); fixture unchanged; population audit DEFERRED (P4.3) | A010 §6 |
| P41-06 | EVIDENCE_STALE meaning and wording | CORRECTED (versioned); Malay wording HUMAN REVIEW | `A01-REASON-1.1`, `A01-RENDER-1.1` (A010 §9) |
| P41-07 | Malay strings | HUMAN REVIEW (UR10); only EVIDENCE_STALE changed, as authorized | A010 §9 |
| P41-08 | MET07 denominator wording | CLARIFIED | A010 §8 |
| P41-09 | MET13a/b stratification by representation | CLARIFIED; reporting rule DEFERRED (P4.4/P4.5) | A010 §8 |
| P41-10 | Public SEM-PLAUSIBLE-STATES wording (**confirmed defect**) | CORRECTED (versioned) | `A01-REPR-SEMANTICS-0.2`, representation 0.2.0 (A010 §2); boundary regression |
| P41-11 | Reason codes given as names only | CORRECTED (versioned); text HUMAN REVIEW | `A01-OUTPUT-INSTR-1.1` (A010 §7) |
| P41-12 | Population-wide preservation and leakage audit | DEFERRED (P4.3) | readiness register P41-PROTO |
| P41-13 | INPUT_INVALID offered to the solver | CORRECTED (versioned) + CLARIFIED | `A01-OUTPUT-INSTR-1.1` (removed from the solver list; register unchanged) |
| P41-14 | PREFERRED_FUEL_BURDEN meaning and name | CLARIFIED; explained in the prompt; identifier kept; name HUMAN REVIEW | A010 §7–8 |
| P41-15 | Clarification usefulness unmeasured | CLARIFIED (accepted limitation) | A010 §8 |
| P41-16 | RETURN_TIME as a Duration consequence | CLARIFIED; NO CHANGE to code | A010 §8 |
| P41-17 | No operational directive in non-advisory texts | CLARIFIED; ABSTAIN parity sentence HUMAN REVIEW | A010 §8 |
| P41-18 | Bilingual delivery evidence | NO CHANGE; supplemented (examples 21–24, `mixed` check) | `P4_1_R1_REVIEW_SUPPLEMENT.md` |
| P41-19 | MET05S counted external short-circuit deliveries (**confirmed defect**) | CORRECTED (versioned); the 12 historical records documented; runner uses 1.1 | `A01-SCORING-1.1`/`A01-METRICS-1.1` (A010 §3); rescoring outputs |
| P41-20 | MET06T/N opportunity-specific rates | DEFERRED (P4.4) | readiness register P41-PROTO |
| P41-21 | MET10 included ORDINAL requests (**confirmed defect**) | CORRECTED (versioned; option A); per-status coverage reported | `A01-METRICS-1.1` MET10, `numerical_coverage` (A010 §4) |
| P41-22 | Zero denominators undefined | NO CHANGE (re-verified for 1.1) | regression test |
| P41-23 | Invalid/unmappable outputs are not safe outputs | CLARIFIED (reporting rule) | A010 §8 |
| P41-24 | Fixed simulated delivery time | DEFERRED (P4.4) | readiness register P41-PROTO |
| P41-25 | "Excluded under both policies" terminology | CLARIFIED; historical identifier kept; no alias | A010 §8 |
| P41-26 | C1-generation counterfactual | DEFERRED (P4.4) | readiness register P41-PROTO |
| P41-27 | Failure-aware resource reporting | DEFERRED (P4.4); instrumentation largely present | readiness register P41-PROTO |
| P41-28 | Objective, thresholds, Pareto procedure | DEFERRED (P4.4/P4.5) | readiness register P41-PROTO |
