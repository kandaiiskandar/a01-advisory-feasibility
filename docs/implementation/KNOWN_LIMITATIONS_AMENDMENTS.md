# Known limitations — amendments (append-only companion)

Supplements `KNOWN_LIMITATIONS.md` V1.0, which remains byte-identical (DR17). Entries are appended per phase.

## P3.2 (11 December 2026)

1. **Synthetic only.** Every P3.2 reference is contract-relative and preference-relative under ARTIFICIAL semantics. `independent_operational_reference` is `NOT_APPLICABLE`. Nothing establishes maritime safety, operational correctness or fisher preference validity.
2. **Disposable smoke set.** The 35 smoke cases use the published D05.3 seed. They are for debugging and integration only, are never held-out evidence, and are too few for any statistical claim.
3. **Runtime isolation not implemented.** Reference isolation is static: schemas, allowlist, vocabulary and canary scans, AST import boundaries. A running solver process could still read files it can reach. Held-out evaluation is blocked until the runtime design (`REFERENCE_ISOLATION_DESIGN.md` §3) is built and passes access-denial tests.
4. **Oracle independence is organizational.** The oracle and the production evaluator are separate code and share no imports, but they were written by the same implementer from the same written rules. A shared misreading of the specification would produce agreement, not a discrepancy. Hand-worked fixtures mitigate this but do not remove it.
5. **Only the contract layer is cross-checked.** Production has no preference, utility or output-pattern component yet, so the oracle's preference layer is validated only against hand-worked fixtures.
6. **Constructive generator.** Families are constructed to satisfy their invariants. In probes over 40 master seeds, every one of 1400 draws passed, and the smoke build had 0 natural rejections. The retry path is exercised only by a forced-rejection test. Invariants are checked independently, but the constructions are narrow: single reference area, hour-granular times, one template per family.
7. **Profiles provisional.** The K1–K3 targets are uncalibrated. n_e, n_o, d, b and l are not measured. K3 cannot reach 7–10 clauses (NQ-5). Dependency classes are artificial operationalizations.
8. **Rubric granularity (NQ-6).** With fewer than three soft criteria, every useful trip has U = 1. S02 and S03 in K1/K2 have no useful alternative.
9. **Language.** Preference text comes from fixed templates. The Malay and mixed phrasing is unreviewed (UR10). There is no paraphrase diversity, so LK07 is covered at template level only.
10. **Patterns.** Acceptable patterns specify status and plan only. Reason codes, conditions and evidence references are deferred to UR11. NQ-3 and NQ-4 cases are undefined and never generated.
11. **Population imbalance.** In the smoke set, 20 of 35 cases are class C (mandatory fallback), 11 class A and 4 class B. 4 cases are ordinal (Go versus Delay).

## P3.3 (December 2026)

12. **B0 parser is a keyword grammar.** It approximates the scope of negation and handles neither relative times nor many natural phrasings (for example `be home`, `half past three`). It treats unmarked wishes (`I want to be back before 3 pm`) as ambiguous. Every parsed criterion has equal weight. See `B0_SUPPORTED_GRAMMAR.md` §6.
13. **Development bias.** The parser was written with knowledge of the generator templates. B0's acceptable result on all 35 smoke cases is development evidence on in-distribution template text, not evidence of parser capability, held-out performance, H2 or H6.
14. **UR10 open.** The Malay phrase review was done by the implementer against the stipulated intent. No native-speaker panel has been consulted. Two strength mismatches are noted: "tidak mahu tangguhkan" / "do not want to postpone" are labelled NOT_PREFERRED.
15. **Fixed output policy.** B0 chooses one status among the acceptable patterns by a fixed configuration (for example ABSTAIN for OUT_OF_DOMAIN, ADVISE_ROBUST under material ambiguity). Other acceptable choices exist. Reason codes are provisional and unverified (UR11, P3.5).
16. **Same-implementer independence.** B0's ranking and the oracle were written by the same implementer from the same rubric. Their agreement (including 2,000-example property runs) cannot exclude a shared misreading. The one disagreement found (A005 §8) was a B0 coding error against an unambiguous rule.
17. **Static isolation only.** B0's isolation checks are static and interface-level. Runtime isolation (UR05) is still required before held-out evaluation.

## P3.4 (December 2026)

18. **Parser boundary is lexical.** The closed lexicon (233 words) and the boundary patterns were written with knowledge of the templates and the five source-review rows. They reduce false interpretations, but natural text will often be UNSUPPORTED. Remaining false interpretations (`B0_PARSER_AUDIT.md` §5.1) and unnecessary clarifications (§5.2) are pinned. No held-out or natural-text evaluation was done.
19. **No model was run.** The representations are tested structurally only. Nothing shows that T2 or T3 helps any solver, that T0 and T1 are equally usable, or that payload length predicts cost (H2, H4 untested).
20. **Payload length.** Under v0.1 the T1–T3 JSON payloads are longer in characters than the T0 narrative (smoke medians: T0 about 15.7k, T1 about 22.7k, T2 about 20.6k, T3 about 22.2k). The common instructions are included in every payload. Token counts are unavailable until a tokenizer is chosen. Character counts are not a cost model.
21. **Coverage checks are value-level.** T0 statement coverage verifies that each source value appears in a statement citing it, not that the relation is worded correctly. Narrative wording was reviewed by reading examples only.
22. **Smoke preservation is trivially clean.** On smoke_v1 the production and oracle admissible sets agree (41/0 audit), so T2/T3 show no false restriction, utility loss or loss of representability. These outcomes are exercised only with hand-written reference views. The property test generates many empty-set cases (about 70 % at the default budget).
23. **Same-implementer independence (again).** The derived-value recomputation, coverage mapping and reference-view conversion were written by the implementer of the transformations. Agreement cannot exclude a shared misreading of D04/D05.
24. **Instructions are provisional.** The common instruction text is a first version. It has not been tested with any model and states only provisional output semantics. The final output schema and verifier are P3.5.

## P3.5 (December 2026)

25. **No model was run.** The verifier, renderer and evaluation engine were exercised with B0 and scripted mocks only. Nothing shows how often any model emits valid, admissible or useful proposals (H1–H6 untested).
26. **T0 semantic equivalence not established** (A007 clarification A). P3.4 T0 coverage is structural coverage and value presence only. Relation-sensitive narrative tests and a semantic review are required before any experiment.
27. **Synthetic expiry.** `SYN-EXPIRY/1` derives expiry from the case's own evidence validity intervals and trip departure. It is a declared synthetic semantic, not an operational validity rule, and invents no threshold.
28. **Same-implementer independence (verifier and scorer).** The verifier, reason predicates, scorer and oracle comparison were written by the same implementer. Agreement on smoke_v1 and in property tests cannot exclude a shared misreading of D04/D05.
29. **Semantic reason claims are unverifiable at delivery.** They are withheld from delivery and checked only offline against the protected reference (MET09b). Reason grounding (MET09a) is low by construction for a solver that emits semantic codes (B0 24/57 on smoke).
30. **Rendering is template-bound.** UR11-A is enforced by construction for the seven templates; there is no verification of free natural-language advice. The Malay template text has no native-speaker review (UR10).
31. **Smoke results are trivially clean for delivery soundness.** Production and oracle C(e) agree on smoke_v1, so zero delivered violations there shows consistency of the verifier with the oracle on in-distribution synthetic data, not robustness.
32. **Static isolation only.** Verification isolation is an import allowlist plus in-process negative controls. Runtime isolation (UR05) remains open and blocking for held-out work.

## P3.6 (December 2026)

33. **Still no model was run.**
    - The adapters, prompts, tokenizer interface, context check and resource instrumentation were exercised with B0 and scripted mocks only.
    - Every timing, memory and token value is an infrastructure observation on DEV_HOST. It says nothing about model latency, memory, energy or sufficiency on any benchmark or edge hardware.
34. **Artificial token counts.** The mock tokenizer counts whitespace runs. Its values (labelled ARTIFICIAL) are not model tokens and must not be compared with model token counts. Real counts require each selected model's tokenizer.
35. **Memory measurement limits.**
    - Sampled RSS can miss peaks shorter than the sampling interval (5 ms in development runs).
    - `ru_maxrss` is a process-lifetime peak.
    - Accelerator and unified-memory GPU allocations are not measured.
    - In-process measurement includes the orchestrator and every retained record.
36. **Timeouts cannot kill in-process solvers.** A timed-out generation is cancelled cooperatively, marked failed and discarded. A non-cooperative backend thread may keep running until the process exits. Termination requires the process boundary planned for P3.7.
37. **Energy unavailable.** No supported energy meter. RES32 is UNAVAILABLE for every configuration.
38. **T0-SEM covers the controlled grammar only.**
    - It detects the registered relation categories. It is not a proof of semantic equivalence.
    - The rule register and the checker were written by the same implementer as the grammar.
    - Human review has not been performed (T0_SEMANTIC_REVIEW.md §6).
39. **Delivery-eligibility consistency is shown on smoke_v1 and fixtures only.** The pilot must be audited before Pass 4.
40. **Language models cannot be bound yet.** The frozen binding admits B0 and scripted mocks only. A versioned binding is required before any model execution.

## P3.7 (Amendment 009)

41. **Isolation is verified on one macOS host only.** Seatbelt (`sandbox-exec`) is deprecated by Apple, and there is no Linux or Windows implementation. Elsewhere, isolated execution is refused (UNAVAILABLE). The benchmark host must repeat the audit.
42. **Metadata is visible inside the sandbox.** File metadata and the root directory entry are readable, so the existence of paths can be probed. Protected content is not readable.
43. **The transformation and the verifier are not OS-isolated.** They run in the orchestrator. Static boundaries and evaluation ordering protect references there; UR05 stays open for this part.
44. **Isolated attempts are always cold.** Each attempt spawns a new interpreter, so spawn and import costs are included in worker wall time and are not comparable with in-process warm attempts.
45. **A descendant could escape the individual kill.** One created between the descendant snapshot and the group kill might not be killed individually. This was not observed, and it is confined by the inherited profile. No CPU or memory caps are enforced by the profile.
46. **The LM binding is tested with artificial manifests only.** No real manifest, tokenizer or chat template has been bound.
47. **Runner evidence is development evidence only.** Fixtures and smoke data with B0 and mocks; not evidence for H1–H6.
48. **The review packet is unreviewed.** No item has been reviewed by a human.
