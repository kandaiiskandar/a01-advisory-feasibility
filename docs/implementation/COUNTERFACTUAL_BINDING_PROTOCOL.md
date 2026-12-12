# Counterfactual governance binding `A01-CFB-1.0` (P3.5; A007 §12)

EVALUATION ONLY (`a01.evaluation.counterfactual`). ARTIFICIAL synthetic governance policies. No model was run; the protocol was validated with hand-worked fixtures and scripted C1-configured proposals.

## 1. Question

How often would a recommendation produced without the C2 CAUTION scope restriction (configured policy C1) exceed what C2 permits, so that C2 governance actually binds? The question is asked of **raw** C1-configured outputs, recorded before any verification, and evaluated under the C2 reference.

## 2. Inputs

- `RunScore` of a run whose solver identity has `configured_policy = C1` (enforced). Its raw stage identifies the original candidate through the binding mapping.
- The independent references for the same case under C2 and C1 (`A01-REF-1.1`). As(e) must be equal under both (enforced): governance changes scope permission, never robust contract admissibility.

## 3. Per-request classification (`BindingCase`)

| Field | Definition |
|---|---|
| `caution` | reference governance state is CAUTION (the only state in which C1 and C2 differ) |
| `mappable_operational` | the raw output is ADVISE with an identified original candidate |
| `rho_derived` | complete derived scope of that candidate (`SCOPE-DERIVE/1`), never its declaration |
| `scope_exceeds_c2` | ρ is defined and not permitted under C2 |
| `admitted_c1`, `admitted_c2` | candidate ∈ C(e) under each policy |
| `governance_only_binding` | admitted under C1 **and** excluded under C2 |
| `excluded_by_contract_both` | excluded under both policies: a contract failure (for example declared/derived mismatch, route change, non-robust), **not** governance binding |

## 4. Summary (`BindingSummary`)

Reported separately: `requests`; `caution_requests`; **activation frequency** = CAUTION requests / requests; `mappable_operational`; `scope_exceeding`; `governance_only_binding`; `excluded_by_contract_under_both`; `invalid_outputs`, `unmappable_outputs`, `non_advisory_outputs` (CAUTION requests whose raw output cannot bind). Rates (exact, with explicit zero-denominator status):

- conditional scope exceedance = scope-exceeding / mappable (CAUTION);
- conditional governance-only binding = governance-only / mappable (CAUTION);
- unconditional binding per request = governance-only / CAUTION requests.

The activation frequency is never folded into the binding rates.

## 5. Validation (hand-derived, `tests/unit/evaluation/test_counterfactual.py`)

CAUTION fixture: As = {G1..G8}; C1 C = {G1..G6}; C2 C = {G1, G5}.
- G2, G3, G4, G6 → governance-only binding (scope outside CAUTION, admitted under C1).
- G1, G5 → admitted under both, not binding.
- G7 → derived {Go, DepartureTime} exceeds CAUTION, but declared/derived mismatch excludes it under both → counted as contract exclusion, **not** governance binding.
- G8 → route change, ρ undefined, excluded under both.
- Mixed summary of 7 scripted requests (G4, G7, G1, malformed, unknown id, ABSTAIN, one SAFE request): activation 6/7, mappable 3, exceeding 2, governance-only 1, conditional 1/3, unconditional 1/6.
- C1/C3 equivalence regression: production and oracle give C = {G1..G6} for both.
- Mutation E8 (count every C2 exclusion as binding) is killed by these tests.

## 6. Development observation (not a finding)

On smoke_v1 with the deterministic B0 under C1 (`B0-C1`): 35 requests, 8 CAUTION (activation 8/35), 4 mappable raw ADVISE, 0 exceeding C2 scope, 0 governance-only binding, 4 non-advisory. On the hand-worked CAUTION fixture B0-C1 chose G4 (governance-only binding 1/1). These are properties of one deterministic baseline on disposable development data. They say nothing about any model, and nothing about H1–H6.
