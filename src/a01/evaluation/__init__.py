"""Evaluation-only infrastructure. Partially implemented.

Implemented (P3.3, A005/BD-06): ``b0_oracle_intent``, the B0-ORACLE-INTENT diagnostic that runs
the B0 decision core on a supplied gold interpretation. It is evaluation-only and is never part
of deployable B0 execution or of B0 performance or cost claims.

Metrics, preservation, counterfactual binding and resource accounting are not implemented yet:
scheduled for P3.5 (metrics) / P3.6 (resources); requires explicit researcher authorization.
"""
