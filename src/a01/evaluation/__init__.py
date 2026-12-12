"""Evaluation-only infrastructure. Partially implemented.

Implemented (P3.3, A005/BD-06): ``b0_oracle_intent``, the B0-ORACLE-INTENT diagnostic that runs
the B0 decision core on a supplied gold interpretation. It is evaluation-only and is never part
of deployable B0 execution or of B0 performance or cost claims.

Implemented (P3.4, A006): ``preservation`` (independent structural preservation of T0-T3 results
against the production evaluator and a caller-supplied view of the independent oracle),
``representation_leakage`` (static payload leakage validation) and ``representation_accounting``
(external structural counts). They run after a transformation; nothing feeds back into it.

Implemented (P3.5, A007): ``scoring`` (independent per-run scoring of FINALIZED run records
against the protected A01-ORACLE-1.1.0 reference: raw and delivered correctness, usefulness,
reason truth, regret applicability and decomposition), ``counterfactual`` (governance binding of
raw C1 recommendations under C2 scope) and ``metrics`` (the versioned metric register with exact
rational values). Protected references are read only here and only after finalization.

Experiment analysis, hypothesis tests and resource instrumentation (memory, energy, tokens) are
not implemented yet: scheduled for P3.6 and later phases; requires explicit researcher
authorization.
"""
