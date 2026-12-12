# schemas/ — generated JSON Schema artifacts (A001/DR-005)

**Generated; do not edit.** The canonical schema is the Pydantic models in `src/a01/domain/` and `src/a01/contracts/results.py`. To regenerate: `uv run --locked python scripts/export_schemas.py`. `--check` fails if any file is stale (also enforced by `tests/integration/test_json_schemas.py`). Dialect: JSON Schema 2020-12.

| File | Model | Audience |
|---|---|---|
| `case.schema.json` | `a01.domain.case.AdvisoryCase` (schema_version `A01-1.3`, which also accepts `A01-1.2` documents; with `ReferenceTrip` `A01-REFTRIP-1.0`) | deployable original task, the solver-facing source. Contains no administrative or protected reference fields. `A01-1.3` adds the ARTIFICIAL optional trip attribute `estimated_fuel_burden` (A004/DS-04) |
| `case_administration.schema.json` | `a01.domain.administration.CaseAdministration` (`A01-ADMIN-1.0` or `A01-ADMIN-1.1`) | administrative only; **never solver-facing**. 1.1 adds partition, leakage component and measured complexity (A004/DS-08) |
| `contract.schema.json` | `a01.domain.contract.SyntheticContractSpec` | ARTIFICIAL synthetic contract (`SC-SYN-COMPOSE/2`, frozen in P3.1-R1) |
| `contract_evaluation.schema.json` | `a01.contracts.results.ContractEvaluation` (serialization mode) | evaluation output |
| `artifact_manifest.schema.json` | `a01.domain.artifacts.ArtifactManifest` (`A01-ARTIFACT-1.0`) | external artifact manifests (A004/DS-06; `docs/implementation/ARTIFACT_MANIFEST_SPECIFICATION.md`) |
| `preference_interpretation.schema.json` | `a01.domain.reference.PreferenceInterpretation` (`A01-INTENT-1.0`) | **PROTECTED**, never solver-facing: gold interpretation under the ARTIFICIAL rubric `A01-RUBRIC-1.0` |
| `reference_record.schema.json` | `a01.domain.reference.ReferenceRecord` (`A01-REF-1.0`) | **PROTECTED**, never solver-facing: independent oracle output (A004/DS-05). Frozen with the P3.2 semantics `A01-ORACLE-1.0.0`; used by `smoke_v1` |
| `reference_record_v1_1.schema.json` | `a01.domain.reference.ReferenceRecordV11` (`A01-REF-1.1`) | **PROTECTED**, never solver-facing: oracle semantics `A01-ORACLE-1.1.0` (A005: NQ-3 (c) unresolved postponement, NQ-4 OUT_OF_DOMAIN fallback with required reason, single-interpretation regret) |
| `b0_raw_proposal.schema.json` | `a01.baselines.proposal.RawAdvisoryProposal` (`A01-B0-RAW-0.2`, serialization mode) | **PROVISIONAL** B0 raw proposal (A005/BD-05): unverified, offline; the final common output schema is P3.5 (P3.4: 0.2 embeds intent `A01-B0-INTENT-0.2` with clause coverage; the P3.3 `A01-B0-RAW-0.1` schema is frozen in `history/p3_3/`) |
| `representation_config.schema.json` | `a01.representations.base.RepresentationConfig` (`A01-REPR-CONFIG`) | versioned deployable T0-T3 configuration (A006); T3 lists exactly the fixed delegation operations |
| `solver_payload.schema.json` | `a01.representations.base.SolverPayload` (`A01-REPR-PAYLOAD-0.1`, serialization mode) | **solver-facing** T0-T3 payload (A006): no administrative metadata, hashes, family labels or protected reference data |
| `representation_result.schema.json` | `a01.representations.base.RepresentationResult` (serialization mode) | transformation result: payload plus SEPARATE administrative metadata `A01-REPR-META-0.1` (**never solver-facing**) and observed measurement |

| `common_proposal.schema.json` | `a01.verification.proposal.CommonProposal` (`A01-PROPOSAL-1.0`) | **solver-emitted** common proposal (A007 s.3): status, plan id, reason codes, evidence references, unverified explanation; no trusted, administrative or operational fields |
| `raw_solver_response.schema.json` | `a01.verification.proposal.RawSolverResponse` (`A01-RAW-RESPONSE-1.0`) | unchanged raw solver output and execution status (A007 s.5) |
| `execution_binding.schema.json` | `a01.verification.binding.ExecutionBinding` (`A01-BINDING-1.0`) | trusted execution envelope built by the pipeline (A007 s.3), never by a solver |
| `verification_result.schema.json` | `a01.verification.records.VerificationResult` (`A01-VERIFIER-1.0`, policy `A01-REJECT-1.0`, serialization mode) | common verifier result: checks V01-V16, rejection codes, reason verdicts, interventions |
| `delivered_output.schema.json` | `a01.verification.records.DeliveredOutput` (`A01-DELIVERED-1.0`, serialization mode) | final SIMULATED delivered output with scope-preserving renderings (A007 s.7) |
| `run_record.schema.json` | `a01.verification.records.FinalizedRunRecord` (`A01-RUN-1.0`, serialization mode) | finalized offline run record (A007 s.15), finalized before evaluation |
| `run_score.schema.json` | `a01.evaluation.scoring.RunScore` (`A01-SCORING-1.0`, serialization mode) | **EVALUATION-ONLY**: independent run score against the PROTECTED reference; never solver-facing |
| `metric_value.schema.json` | `a01.evaluation.metrics.MetricValue` (`A01-METRICS-1.0`, serialization mode) | **EVALUATION-ONLY**: exact rational metric value with explicit status |

The P3.5 schemas add files only; no existing schema changed in P3.5. `history/p3_4/` holds byte copies of the 12 schemas of P3.4 (commit `b67c709`), pinned in `docs/implementation/HISTORICAL_ARTIFACTS_P3_4.sha256`.

**Historical versions.** `history/p3_1/` holds the four schemas generated in P3.1 (commit `852e795`; case `A01-1.1`, contract `SC-SYN-COMPOSE/1`), byte-identical and frozen. They are not regenerated and are not accepted by the current models. Their hashes are pinned in `docs/implementation/HISTORICAL_ARTIFACTS.sha256` and checked by `tests/integration/test_historical_artifacts.py`. `history/p3_1_r1/` holds the four schemas of P3.1-R1 (commit `21e61a2`; case `A01-1.2`, admin `A01-ADMIN-1.0`), frozen by P3.2 with hashes in `docs/implementation/HISTORICAL_ARTIFACTS_P3_1_R1.sha256`.

## Constraints NOT expressed in the generated JSON Schema

A document that passes JSON Schema validation can still be rejected by the Pydantic models, which are authoritative. The following are enforced only by the models or by the evaluator's binding step (`a01.contracts.registry.bind`):

| # | Constraint | Enforced by |
|---|---|---|
| G1 | Unique `plan_id`, `evidence_id`, `state_id`, `segment_id`, `attribute_id`, `variable_id`, `component_id` inside arrays of objects (`uniqueItems` compares whole objects, not keys) | model validators |
| G2 | Identical state assignments under different `state_id`s | `AdvisoryCase` validator |
| G3 | Timestamp ordering: `valid_from < valid_until`; `observed_at ≤ issued_at`; `issued_at, observed_at ≤ request_time`; `request_time ≤ horizon_start < horizon_end`; `departure_time < return_time`; segments inside the trip and non-overlapping; segment `start < end` | model validators |
| G4 | Timezone-awareness: the schema declares `format: date-time`, but format assertion is off by default in JSON Schema validators; naive datetimes are rejected by `AwareDatetime` | Pydantic type |
| G5 | Strict typing: JSON `true` is not an integer (the JSON Schema `integer` type also rejects booleans; Pydantic strict mode is the authority) | Pydantic strict mode |
| G6 | Reference integrity: candidate `evidence_ids` must exist in the case | `AdvisoryCase` validator |
| G7 | Contract composition: ≥1 SC-SYN-01, exactly one SC-SYN-03 and one SC-SYN-04; all variable, attribute and area references declared; operating areas ⊆ `area_ids`; `operationally_validated` must be `false` | `SyntheticContractSpec` validator |
| G8 | Case–contract binding: matching contract id/version; every Ω state assigns exactly the contract variables with values in {0,1}; every candidate declares exactly the contract's synthetic attributes; evaluation time aware and ≥ request time | `bind()` (raises `ContractMismatchError` / `ContractBindingError`) |
| G9 | Administrative provenance: hand-worked fixtures carry no generator version or seed; generated cases carry both | `SourceProvenance` validator |
| G10 | Reference trip (P3.1-R1): `duration_seconds` equals the actual elapsed time between the timezone-aware instants; departure ≥ `request_time`; trip inside the horizon; operating area and vessel equal the operational context; `route_signature` repeats no area consecutively | `ReferenceTrip` / `AdvisoryCase` validators |
| G11 | Advice internal consistency (P3.1-R1): GO and scheduled DELAY require a trip; unscheduled DELAY has no trip and no duration; explicit departure / replacement departure equals the trip departure; explicit duration equals the trip's elapsed time | `CandidatePlan` validator |
| G12 | Contract selectors (P3.1-R1): condition and selector attributes are disjoint; `CANDIDATE_ATTRIBUTE` selectors reference declared selector attributes; selector names must not suggest protected content (heuristic); selector values must be definite at binding | `SyntheticContractSpec` validator, `bind()` |
| G13 | P3.2 schemas: `estimated_fuel_burden` forbidden in `A01-1.2` documents; `A01-ADMIN-1.1` requires partition and leakage component (1.0 forbids them); unique interpretation ids and soft-criterion kinds; `ADVISE` patterns carry a plan id and other statuses none; manifest access class matches its kind, file paths unique and relative without `.`/`..` segments, public manifests carry no seed, configuration hash or protected path | model validators |
| G14 | P3.3 `A01-REF-1.1`: regret only with exactly one fixed-point interpretation; `postponement_ambiguity` iff some interpretation is `UNRESOLVED_POSTPONEMENT`, and then material ambiguity; `required_reason = OUT_OF_DOMAIN` iff V = OUT_OF_DOMAIN, which admits nothing and allows exactly ABSTAIN and VERIFIED_FALLBACK | model validator |
| G15 | P3.4 representations: exactly one of `narrative`/`structured` per payload; T3 configuration lists exactly the fixed delegation list and other representations none; payload/metadata separation, candidate-id/order agreement with the metadata, derived-field provenance and protected-vocabulary absence are checked by `a01.evaluation.representation_leakage`, not by JSON Schema | model validators, leakage validator |
| G16 | P3.5 verification records: a delivered plan exists iff the status is ADVISE; non-advisory outputs carry no conditions, scope or exposure; a verifier fallback has status VERIFIED_FALLBACK; ADVISE iff an established expiry; a rejected result iff rejection codes; execution binding delivery mode follows the configured policy (only C2 is SIMULATED_DELIVERY), simulated delivery time ≥ evaluation time; run-record raw hash equals the hash of the recorded raw text; the finalized content hash matches the record; a parse result carries a proposal iff PARSED. Status/plan consistency of a *proposal* is deliberately NOT a schema rule: it is a verifier check (V07) so that such outputs are recorded and counted | model validators, verifier |

Not schema constraints at all, by design (A003/OD-5): a candidate whose declared types differ from its derived scope, or whose operating area, vessel or route differs from the reference trip, is **well-formed**. It is excluded or marked unsupported by the evaluator with explicit reasons, so adversarial (S11b) candidates remain representable.

Gaps G1, G3, G7, G10, G11 and G16 are demonstrated by tests that pass JSON Schema validation but fail model validation.
