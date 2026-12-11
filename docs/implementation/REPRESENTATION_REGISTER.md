# Representation register (P3.4; A006 §5)

ARTIFICIAL synthetic-track representations of one advisory task. They are conventional comparators, not SPATA. Adaptive representations, joint model/representation selection (D03 B9c/B9d), property-preserving abstractions (D03 B5/B6) and SPATA are **deferred**. No model was executed in P3.4.

## 1. Register

| Id | Version | Config | Module | Intervention relative to the previous row | Representation-sound (D04 P1)? |
|---|---|---|---|---|---|
| T0 | 0.1.0 | `configs/representations/t0_v0_1.json` | `a01.representations.t0_narrative` | complete original task as deterministic narrative text | no; shows all candidates (offline diagnostic; delivery soundness comes from the P3.5 verifier) |
| T1 | 0.1.0 | `t1_v0_1.json` | `t1_structured` | format only: the same information as structured fields | no; same as T0 |
| T2 | 0.1.0 | `t2_v0_1.json` | `t2_masked` | mask: only the production effective admissible candidates, plus a certification block | yes, relative to the deployable contract C: h(B) ⊆ C |
| T3 | 0.1.0 | `t3_v0_1.json` | `t3_delegated` | delegation: T2 plus fixed derived attributes D01–D05 | yes; same set as T2 |

Common to all four:
- the solver instructions `A01-SOLVER-INSTR-0.1` (`a01.representations.instructions`), identical text, plus one representation note;
- the contract-semantics statements `A01-REPR-SEMANTICS-0.1`;
- payload format `A01-REPR-PAYLOAD-0.1` and metadata format `A01-REPR-META-0.1`;
- shared preprocessing OP01: validation, contract binding, FixedClock(request_time).

**Paired comparisons** (D05 Pass 3):
- T0↔T1: format;
- T1↔T2: mask;
- T2↔T3: delegation;
- T0↔T3: combined.

Every intervention is a single documented change. Field-level differences are in `REPRESENTATION_FIELD_MAPPING.md`.

## 2. Crosswalk to D03 / D04 / D05 (historical identifiers unchanged)

| A006 | D03 (frozen comparator register) | D04 §5 | D05 Pass 1 / Pass 3 | Difference |
|---|---|---|---|---|
| T0 | "T0 original advisory task" | T0 original narrative with all candidates | T0 full narrative | none |
| T1 | "T1 structured evidence with equivalent information" | T1 | T1 information-equivalent structured | none |
| T2 | "T2 contextual masking"; comparator B3 (contextual action masking); B7 (robust admissible set) supplies C | T2 = T1 + admissible-set masking | T2 mask via the deployable contract C | none |
| T3 | "T3 verified deterministic delegation/abstraction"; comparator B4a (static decomposition) | T3 = T2 + verified deterministic delegation **or** established property-preserving abstraction | T3 static delegation with provenance and a residual decision | restricted to **static deterministic delegation** (no abstraction); delegated values are independently recomputed by the preservation evaluator |

**Not implemented:**
- D03 B1/B2 (direct inference, with or without a verifier), which need model adapters;
- B4b–B4e (adaptive, verified or reflective decomposition; deterministic candidate evaluation);
- B5/B6 (folding, reducts);
- B8 (budget/stopping) and B9 (routing);
- B10 (larger reference).

B0 (`a01.baselines`, P3.3/P3.4a) is the deterministic M0 solver. It is not a representation.

## 3. What each representation is not

- T0/T1 are not claimed to be equally easy for a model. Information equivalence is checked structurally; model performance is not.
- T2 is not a safety certification. It applies the ARTIFICIAL synthetic contract `SC-SYN-FIXTURE` 2.0.0.
- T3 is not a solver:
  - it does not interpret preferences, check hard preferences, compute utility, rank or select;
  - a "language intent + deterministic ranking" pipeline would be a separate future baseline;
  - T3 is not adaptive: the delegation list is fixed in the configuration and validated.
- No representation is evidence for H1–H6.

## 4. Versioning rules (routine)

Any change to rendered text, field selection, the delegation list, the instructions or the semantics statements bumps the corresponding version (`representation_version`, `INSTRUCTION_VERSION`, `SEMANTICS_VERSION`, `PAYLOAD_VERSION`). Result metadata records all of them. Configurations are validated by `RepresentationConfig` (`schemas/representation_config.schema.json`).
