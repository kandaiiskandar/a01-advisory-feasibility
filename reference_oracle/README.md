# reference_oracle: independent exhaustive reference (A004/DS-05)

Conventional evaluation infrastructure for A01-SYN. Not SPATA, not deployable, not in the `a01` wheel.

| Module | Determines |
|---|---|
| `contract_reference.py` | Evidence validity; plausible states; candidate-specific support; applicable clauses; Strong Kleene results; robust trip admission; non-exposure admission; derived scope; declaration consistency; governance permission; effective admissibility |
| `preference_reference.py` | Hard requirements; exact utilities; useful sets (fixed-point or ordinal) |
| `outputs.py` | Acceptable output patterns; protected population class |
| `family_invariants.py` | S01–S12 behavioural invariants, over oracle results only |
| `exhaustive.py` | Entry point `evaluate_reference(case, contract, intent)` |

**Independence rules:**
- No `a01` import at all. This is stricter than A004, which allows the shared schemas.
- Inputs are schema-validated JSON documents.
- Semantics come from the written specification: D04 §§4–6, D05.1, D05.2, A001–A004, and the P3.1 plan §5.
- Production results are never copied in. Disagreements are recorded by `scripts/compare_production_oracle.py` and investigated, never patched over.

**Validation order:**
1. Hand-worked fixtures: `tests/regression/test_oracle_hand_worked.py`.
2. Only after that, the production comparison: `tests/integration/test_production_oracle_agreement.py`.

All values are ARTIFICIAL. Synthetic references establish contract-relative conformance only, never maritime safety.

## Versioned reference semantics (A005, P3.3)

| Version | Use | Differences |
|---|---|---|
| `A01-ORACLE-1.1.0` (current, default) | every new reference; B0 scoring | NQ-3 (c): unspecified postponement with an admitted Delay gives robust Y = G_use and material ambiguity (`UNRESOLVED_POSTPONEMENT`). NQ-4: V = OUT_OF_DOMAIN gives {ABSTAIN, VERIFIED_FALLBACK} with required reason `OUT_OF_DOMAIN`. Regret only for exactly one fixed-point interpretation. Records `A01-REF-1.1` |
| `A01-ORACLE-1.0.0` (legacy) | only to reproduce the frozen `smoke_v1` (pinned in `scripts/build_smoke_dataset.py`) | NQ-3 INDETERMINATE, NQ-4 UNDEFINED, regret also for several non-materially-ambiguous interpretations. Records `A01-REF-1.0` |

Select with `evaluate_reference(case, contract, intent, semantics=...)`. The A005 changes are validated by the oracle's own hand-worked fixtures (`tests/regression/test_oracle_a005_semantics.py`) and mutation checks, independently of B0.
