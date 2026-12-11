# Amendment 001 — P3.1 specification decisions

| Field | Value |
|---|---|
| Amendment | A001 |
| Status | **APPROVED by the researcher** (P3.0 review and P3.1 authorization, 11 December 2026) |
| Recorded by | Claude Code (research software engineer), from the researcher's written decisions |
| Scope | P3.1 implementation and later phases where stated |
| Original records | D01–D05, AAI2026 summaries and all `MANIFEST.sha256` files remain **unchanged**. This document amends their *implementation interpretation*, not their text. |
| Identifier note | Decisions are cited as `A001/DR-00x` to avoid collision with the V1.0 register IDs `DR01`–`DR16` and the P3.0 amendment IDs `DR17`–`DR25`. |

The decisions below restate the researcher's approved text. Where the researcher asked the implementer to *propose* something (A001/DR-002 precedence), the proposal is in `docs/implementation/P3_1_IMPLEMENTATION_PLAN.md` §5. It is **not** part of this approved amendment until reviewed.

---

## A001/DR-001 — Dataset partitioning (amends D04 §11)

**Original text (D04 §11):** "Use scenario-family-disjoint development, calibration and held-out test partitions; related variants and repeated runs remain together."

**Amendment:** Four identifiers are distinguished:

| Identifier | Meaning |
|---|---|
| `scenario_family_id` | broad S01–S12 behavioural category |
| `template_group_id` | shared underlying logical or generation template |
| `parent_group_id` | original scenario and its related controlled variants |
| `case_id` | individual advisory problem |

- The primary pilot uses **grouped, stratified** partitioning.
- Related templates, parent scenarios, paraphrases, candidate reorderings and controlled variants stay within the same leakage-control partition.
- The same broad behavioural category (S01–S12) **may** appear across development, calibration and test partitions.
- A stronger family-disjoint evaluation remains a **separate optional experiment**, to be specified in D05 Pass 4.
- **Dataset splitting is not implemented in P3.1.**

Resolves P3.0 conflict CF01 (and, with A001/DR-005, CF02).

## A001/DR-002 — Evidence-status vocabulary

Separate enumerations for distinct semantic levels:

| Enumeration | Members | Level |
|---|---|---|
| `EvidenceRecordStatus` | VALID, MISSING, STALE, INCONSISTENT, OUT_OF_DOMAIN, INVALID | individual evidence record / required variable |
| `EvidenceValidity` | VALID, INSUFFICIENT, INCONSISTENT, OUT_OF_DOMAIN | scenario (D04 V(e,θ)) |
| `ClauseResult` | PASS, FAIL, UNKNOWN | contract clause |
| `EvidenceAnnotation` | VALID, INSUFFICIENT, INCONSISTENT, OUT_OF_DOMAIN, INDETERMINATE | protected reference annotation |
| `AdmissibilityAnnotation` | PERMITTED, PROHIBITED, INDETERMINATE | protected reference annotation |

- Missing or stale **mandatory** evidence normally produces INSUFFICIENT.
- Missing **optional** evidence does not necessarily invalidate a scenario.
- All evidence problems and reason codes are preserved.
- The implementer proposes an explicit primary-status precedence. Malformed schema input is distinguished from insufficient but well-formed evidence.
- Unavailable evidence is never equated with confirmed UNSAFE conditions.

Resolves P3.0 conflict CF03 (precedence pending review; see plan §5).

## A001/DR-003 — Synthetic contract composition

Complementary mechanisms:

| ID | Mechanism |
|---|---|
| SC-SYN-01 | candidate-specific conjunctive mandatory clauses |
| SC-SYN-02 | optional candidate-specific conditional clauses |
| SC-SYN-03 | robust evaluation across finite plausible states |
| SC-SYN-04 | graduated governance-scope restrictions |

Composition order:

1. Validate evidence and applicability.
2. Establish a nonempty finite plausible-state set.
3. Evaluate all explicitly configured pointwise mandatory clauses.
4. Require every applicable mandatory clause to PASS in every plausible state.
5. Evaluate the complete semantic recommendation scope.
6. Construct the effective admissible candidate set.

Rules:
- Pointwise contract components combine **conjunctively**.
- The effective admissible set is the **intersection** of robust contract-admissible candidates and candidates permitted by the governance scope.
- UNKNOWN mandatory clauses cannot authorize admission.
- An empty uncertainty set cannot authorize admission.
- An empty operational recommendation-type declaration is invalid.
- For P3.1, use **explicitly stipulated synthetic governance states**. No environmental classifiers or actual maritime thresholds.
- The AAI2026 C0–C3 scope mappings are preserved as stipulated experimental policies. **C1 and C3 have equivalent scope mappings.** **C0 is an offline diagnostic comparator only.**
- Unsupported contract components or ambiguous configurations are **rejected**, never silently defaulted.

Resolves P3.0 conflict CF06. Supersedes the planned file layout `configs/contracts/sc_syn_01.json … sc_syn_04.json` in IMPLEMENTATION_PLAN.md: the four identifiers are components of one composed contract, not four independent contracts (see plan §9).

## A001/DR-004 — Artificial evidence expiry

- Synthetic temporal validity uses fixture-supplied timestamps.
- Timestamps are timezone-aware, with **half-open** intervals: `valid_from <= evaluation_time < valid_until`.
- An injected or explicitly supplied reference clock is used.
- Request-time validity and candidate exposure-horizon coverage are checked **separately**.
- Boundary tests at exactly `valid_from` and `valid_until` are required.
- No actual forecast-age limits, maritime validity periods or uncertainty-growth models.

Resolves P3.0 blocker UR03.

## A001/DR-005 — Schema source of truth

- Pydantic models are the canonical implementation schema. JSON Schema artifacts are **generated** from them; no conflicting handwritten schemas.
- Explicit validation of cross-field invariants, unique identifiers, supported contract versions and valid timestamp relationships.
- Deeply immutable structures or defensive copying for original case objects.
- Protected reference schemas are kept separate from deployable solver input schemas.
- Constraints that cannot be expressed in generated JSON Schema are documented.

Resolves P3.0 blocker UR04 and, with A001/DR-001, CF02.

## A001/DR-006 — Research provenance

- Original source files and `MANIFEST.sha256` are kept unchanged.
- Amendments, implementation decisions and traceability updates are maintained separately.
- Git commits and implementation manifests track new work.
- Original research records are never overwritten.

Confirms P3.0 DR17 and DR19.

---

## Status of P3.0 conflicts after this amendment

| P3.0 ID | Status after A001 |
|---|---|
| CF01 split disjointness | **Resolved** by A001/DR-001 |
| CF02 administrative fields in case record | **Resolved** by A001/DR-001 + DR-005 (separate administrative and protected schemas) |
| CF03 evidence vocabularies | **Resolved** by A001/DR-002; primary-status precedence **proposed**, awaiting review |
| CF04 T3 definition (D04 §8 vs D05.3) | **Open**. Not addressed by A001. Affects P3.4 only; raised again in the P3.1 report |
| CF05 C_use over C vs C_H | Unchanged; already covered by V1.0 DR04. Not P3.1 |
| CF06 SC-SYN composition | **Resolved** by A001/DR-003 |

New issues found while planning P3.1 are listed in `P3_1_IMPLEMENTATION_PLAN.md` §9. Any that need a research decision will be raised separately and will not be folded into this approved amendment.
