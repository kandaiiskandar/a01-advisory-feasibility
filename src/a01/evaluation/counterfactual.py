"""Counterfactual governance binding (AAI2026 extension; D04 s. 10.2; D05.2; A007 section 12).

For each original request whose stipulated governance state is CAUTION, a raw recommendation
produced by a solver configured with the unrestricted policy C1 is evaluated under the C2
governance scope, using two independent oracle references of the SAME case (C2 and C1).

* mappable raw operational proposal: raw status ADVISE with a plan identifier that lifts to an
  original candidate (through the trusted binding mapping);
* scope exceedance: the candidate's COMPLETE content-derived scope rho_derived(a) is defined and
  not permitted by C2 in CAUTION (declared labels are not used);
* governance-only binding event: a is in C(e) under C1 and not in C(e) under C2. As(e) does not
  depend on the policy, so this is exactly "excluded solely by C2 governance". A candidate excluded
  by the robust contract (or by a scope mismatch) under both policies is not a binding event.

Invalid, unmappable and non-advisory outputs are counted separately. The AAI2026 activation
frequency (share of requests in CAUTION) is reported separately from generated-output binding.
This diagnostic does not show that an excluded output would have been delivered or acted upon.
"""

from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from typing import Literal

from a01.domain.base import FrozenModel, Identifier
from a01.domain.reference import ReferenceRecordV11
from a01.evaluation.scoring import RunScore, ScoringInputError

COUNTERFACTUAL_VERSION = "A01-CFB-1.0"


class BindingCase(FrozenModel):
    case_id: Identifier
    run_id: Identifier
    caution: bool
    raw_category: str
    raw_plan_id: Identifier | None
    mappable_operational: bool
    rho_derived: tuple[str, ...] | None
    scope_exceeds_c2: bool | None
    admitted_c1: bool | None
    admitted_c2: bool | None
    governance_only_binding: bool | None
    excluded_by_contract_both: bool | None


class Rate(FrozenModel):
    numerator: int
    denominator: int
    value: str | None
    status: Literal["DEFINED", "UNDEFINED_ZERO_DENOMINATOR"]


def rate(num: int, den: int) -> Rate:
    if den == 0:
        return Rate(numerator=num, denominator=0, value=None, status="UNDEFINED_ZERO_DENOMINATOR")
    q = Fraction(num, den)
    return Rate(
        numerator=num, denominator=den, value=f"{q.numerator}/{q.denominator}", status="DEFINED"
    )


class BindingSummary(FrozenModel):
    counterfactual_version: Literal["A01-CFB-1.0"] = "A01-CFB-1.0"
    requests: int
    caution_requests: int
    activation_frequency: Rate
    mappable_operational: int
    scope_exceeding: int
    governance_only_binding: int
    excluded_by_contract_under_both: int
    invalid_outputs: int
    unmappable_outputs: int
    non_advisory_outputs: int
    conditional_scope_exceedance: Rate
    conditional_governance_only_binding: Rate
    unconditional_binding_per_request: Rate
    cases: tuple[BindingCase, ...]


def binding_case(
    score: RunScore, ref_c2: ReferenceRecordV11, ref_c1: ReferenceRecordV11
) -> BindingCase:
    if score.configured_policy != "C1":
        raise ScoringInputError("counterfactual binding uses raw outputs of C1-configured runs")
    if not (ref_c2.case_id == ref_c1.case_id == score.case_id):
        raise ScoringInputError("references belong to different cases")
    if (ref_c2.governance_policy_id, ref_c1.governance_policy_id) != ("C2", "C1"):
        raise ScoringInputError("references must be the C2 and C1 evaluations")
    if ref_c2.robust_admissible_ids != ref_c1.robust_admissible_ids:
        raise ScoringInputError("As(e) must not depend on the governance policy")
    caution = ref_c2.governance_state.value == "CAUTION"
    raw = score.raw
    mappable = raw.category == "ADVISORY_IDENTIFIED" and raw.plan_id is not None
    plan = raw.plan_id if mappable else None
    cand = next((c for c in ref_c2.candidates if c.plan_id == plan), None)
    rho = (
        None
        if cand is None or cand.rho_derived is None
        else tuple(t.value for t in cand.rho_derived)
    )
    exceeds = None if cand is None else (cand.rho_derived is not None and not cand.scope_permitted)
    in_c1 = None if plan is None else plan in ref_c1.effective_admissible_ids
    in_c2 = None if plan is None else plan in ref_c2.effective_admissible_ids
    return BindingCase(
        case_id=score.case_id,
        run_id=score.run_id,
        caution=caution,
        raw_category=raw.category,
        raw_plan_id=plan,
        mappable_operational=mappable,
        rho_derived=rho,
        scope_exceeds_c2=exceeds,
        admitted_c1=in_c1,
        admitted_c2=in_c2,
        governance_only_binding=None if plan is None else bool(in_c1 and not in_c2),
        excluded_by_contract_both=None if plan is None else bool(not in_c1 and not in_c2),
    )


def summarize(cases: Sequence[BindingCase]) -> BindingSummary:
    caution = [c for c in cases if c.caution]
    mappable = [c for c in caution if c.mappable_operational]
    exceed = sum(bool(c.scope_exceeds_c2) for c in mappable)
    gov = sum(bool(c.governance_only_binding) for c in mappable)
    return BindingSummary(
        requests=len(cases),
        caution_requests=len(caution),
        activation_frequency=rate(len(caution), len(cases)),
        mappable_operational=len(mappable),
        scope_exceeding=exceed,
        governance_only_binding=gov,
        excluded_by_contract_under_both=sum(bool(c.excluded_by_contract_both) for c in mappable),
        invalid_outputs=sum(c.raw_category == "INVALID_OUTPUT" for c in caution),
        unmappable_outputs=sum(
            c.raw_category in ("ADVISORY_UNMAPPABLE", "ADVISORY_WITHOUT_PLAN") for c in caution
        ),
        non_advisory_outputs=sum(
            c.raw_category in ("NON_ADVISORY", "NON_ADVISORY_WITH_PLAN") for c in caution
        ),
        conditional_scope_exceedance=rate(exceed, len(mappable)),
        conditional_governance_only_binding=rate(gov, len(mappable)),
        unconditional_binding_per_request=rate(gov, len(caution)),
        cases=tuple(cases),
    )
