"""Common delivery verification (P3.5; A007; UR11, UR11-A).

* :mod:`proposal`: common solver-neutral proposal ``A01-PROPOSAL-1.0``, raw responses, parsing;
* :mod:`binding`: trusted execution binding ``A01-BINDING-1.0``;
* :mod:`reason_codes`: reason-code register ``A01-REASON-1.0``;
* :mod:`rendering`: scope-preserving rendering ``A01-RENDER-1.0``;
* :mod:`verifier`: common deterministic verifier ``A01-VERIFIER-1.0`` and policy ``A01-REJECT-1.0``;
* :mod:`records`: verification, delivered-output and run records;
* :mod:`pipeline`: offline run pipeline (FORCED_SOLVER);
* :mod:`b0_adapter`: B0 ``A01-B0-RAW-0.2`` -> common proposal (the only module importing B0).

Delivery enforcement, not an evaluation oracle: no module here reads protected references,
gold interpretations or administrative metadata (tests/leakage/test_verification_isolation.py).
Independent scoring is :mod:`a01.evaluation`. Offline, ARTIFICIAL, not maritime advice.
"""
