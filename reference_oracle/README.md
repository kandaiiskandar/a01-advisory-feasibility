# Reference oracle — boundary statement (P3.0 placeholder)

**Status: NOT IMPLEMENTED.** Scheduled for P3.2 (IMPLEMENTATION_PLAN.md); requires explicit researcher authorization.

Planned modules: `exhaustive.py`, `preference_reference.py`, `utility_reference.py`, `validate_fixtures.py`.

## Independence rules (AGENTS.md; D04 §10; D05 Pass 2–3)
- The oracle independently evaluates the **original** case by exhaustive enumeration over the finite plausible-state set and candidate set.
- It may share immutable schemas and the written/declarative specification only. It must **not** import the tested contract evaluator, preference parser, ranker, transformations or output verifier (`a01.contracts`, `a01.baselines`, `a01.representations`, `a01.verification`, and anything that depends on them).
- Its outputs (`data/protected_references/`) are never readable through solver interfaces; access control is by allowlist and process separation, not by directory naming alone (LK02).
- Synthetic oracle results establish conformance to an artificial rule set only. They are not operational safety labels (`independent_operational_reference = NOT_APPLICABLE` for A01-SYN).

## Open decisions (recorded in docs/implementation/DECISION_REGISTER.md)
- Exactly which shared schema module the oracle may import, and how the import boundary is enforced in tests (P3.1/P3.2).
- Whether the oracle runs as a separate process / separate installable distribution (P3.2).
