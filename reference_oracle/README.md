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
