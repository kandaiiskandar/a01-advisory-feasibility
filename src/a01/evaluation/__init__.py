"""Evaluation-only infrastructure. Partially implemented.

Implemented (P3.3, A005/BD-06): ``b0_oracle_intent``, the B0-ORACLE-INTENT diagnostic that runs
the B0 decision core on a supplied gold interpretation. It is evaluation-only and is never part
of deployable B0 execution or of B0 performance or cost claims.

Implemented (P3.4, A006): ``preservation`` (independent structural preservation of T0-T3 results
against the production evaluator and a caller-supplied view of the independent oracle),
``representation_leakage`` (static payload leakage validation) and ``representation_accounting``
(external structural counts). They run after a transformation; nothing feeds back into it.

Advisory metrics, counterfactual binding, the common delivery verifier and full resource
accounting are not implemented yet: scheduled for P3.5 (verifier, metrics) / P3.6 (resources);
requires explicit researcher authorization.
"""
