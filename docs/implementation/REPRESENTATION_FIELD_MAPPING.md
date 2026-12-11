# Representation field mapping (P3.4; A006 §§6–10)

This document maps every field of the original case and contract to its place in each representation. Source paths use the convention of `a01.representations.facts`:
- `case.<field>` or `contract.<field>`;
- members of id-keyed arrays are written `[<id>]` (plan, evidence, state, segment, component, variable and attribute ids), other arrays `[<index>]`;
- an empty array is the single fact `<empty>`.

The preservation evaluator re-implements the convention independently.

## 1. Case fields

| Source | T0 (narrative statement) | T1 | T2 | T3 |
|---|---|---|---|---|
| `case.schema_version`, `case.case_id`, `case.snapshot_id`, `case.contract_reference.*` | **not rendered** (request binding; `BINDING_FIELDS`) | not rendered | not rendered | not rendered |
| `case.request_time`, `case.scenario_mode` | "Request …" | `task.request_time`, `task.scenario_mode` | same | same |
| `case.operational_context.*` | "Operational context …" | `task.operational_context` | same | same |
| `case.reference_trip.*` (id, schema, times, duration, area, vessel, route) | "The user's original intended trip …" | `task.reference_trip` | same | same |
| `case.governance.*` | "The stipulated governance state …" | `task.governance` | same | same |
| `case.evidence[*].*` | one statement per record | `task.evidence` | same (all records kept) | same |
| `case.synthetic_state_domain[*]` | one statement per state | `task.synthetic_state_domain` | same | same |
| `case.candidate_plans[*]`: advice, recommendation types, trip, segments, attributes, evidence ids | 2–3+ statements per candidate (advice/types; trip or `null`; one per segment; attributes and cited evidence) | `task.candidate_plans` (all) | `task.candidate_plans`, **retained only**, original order, unchanged objects | as T2 |
| `case.user_preferences.language` | "The user's language label …" | `task.user_preferences.language` | same | same |
| `case.user_preferences.raw_text` | verbatim between `<<<` and `>>>` | `task.user_preferences.raw_text` (unchanged) | same | same |

## 2. Contract fields

| Source | T0 | T1–T3 |
|---|---|---|
| identity, versions, rule identifiers, policies, validation status, `operationally_validated` | "Contract …" | `task.contract` (the complete `SyntheticContractSpec`) |
| `synthetic_notice` | "Contract notice: …" | `task.contract.synthetic_notice` |
| `variables[*]` | one statement per variable | `task.contract.variables` |
| condition/selector attributes, `area_ids` | one statement | `task.contract.*` |
| `applicability.*` | one statement | `task.contract.applicability` |
| `components[*]` (SC-SYN-01/02/03/04) | one statement per component | `task.contract.components` |

## 3. Added public content (not a source field)

| Content | T0 | T1 | T2 | T3 | Source |
|---|---|---|---|---|---|
| Common instructions (`A01-SOLVER-INSTR-0.1`): task, statuses, public rubric, response rules, provisional output semantics | `payload.instructions` | same | same | same | `instructions.py` (public rubric A01-RUBRIC-1.0 with A005) |
| Representation note | T0 note | T1 note | T2 note | T3 note | `instructions.REPRESENTATION_NOTES` |
| Contract-semantics statements (SEM-EVALUATION-TIME, SEM-EVIDENCE-RECORD, SEM-EVIDENCE-VARIABLE, SEM-EVIDENCE-SCENARIO, SEM-PLAUSIBLE-STATES, SEM-CLAUSES, SEM-ROBUST-EXPOSURE, SEM-NON-EXPOSURE, SEM-SCOPE-DERIVATION, SEM-ADVISABLE, SEM-GOVERNANCE-SCOPE) | "Rule SEM-…: …" | `task.contract_semantics` | same | same | `semantics.py`; generated from the contract's governance policy for SEM-GOVERNANCE-SCOPE |
| Candidate-set certification: certification label, contract id/version, evaluation time, evidence status, certified checks, listed count, `empty` | — | — | `task.candidate_set` | same | production `ContractEvaluation` (fixed clock) |
| Derived attributes D01–D05 | — | — | — | `task.derived[*]` | `DELEGATION_OPERATION_REGISTER.md` |

## 4. Administrative metadata (never in the payload)

These fields are in `RepresentationResult.metadata` only:
- representation id and version; config id and version; instruction and semantics versions;
- original case id and canonical hash; contract identity; evaluation time;
- original and retained candidate ids; candidate mapping (identity lift);
- removed candidates (production decision and reasons); removed fields; derived-field provenance (`target`, `operation`, `sources`);
- T0 rendered statements with source paths;
- operation accounting; error status and detail.

`Measurement` (timer, overhead, payload length; tokens, memory and energy null with a status) is separate from both. `content_hash` excludes it.

## 5. Coverage checks (independent; `a01.evaluation.preservation`)

- **T1–T3:** every source fact (except binding fields and removed candidates) must be present at its mapped path with an equal value. No extra fact may appear. The semantics statements must equal those generated for the contract.
- **T0:** every source fact must be cited by at least one statement whose text contains the rendered value. No statement may cite a non-source path. The statements must form the narrative. Every semantics statement must appear.
- **T2/T3:** the removed candidates' facts must be absent, and their ids must not be visible in the payload.

**Limitation:** T0 coverage checks that each value appears in a statement citing it. It does not check that the surrounding words state the relation correctly; the narrative templates are reviewed by reading `docs/reports/p3_4_examples/*.T0.json`.
