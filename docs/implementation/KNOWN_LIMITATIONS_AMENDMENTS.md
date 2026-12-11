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
