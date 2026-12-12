"""Counterfactual governance binding (AAI2026 extension; D04 s. 10.2; D05.2; A007 s. 12; A008 s. 1).

For each original request whose stipulated governance state is CAUTION, a raw recommendation
produced by a solver configured with the unrestricted policy C1 is evaluated under the C2
governance scope, using two independent oracle references of the SAME case (C2 and C1).

``A01-CFB-1.1`` (current; A008 CF-C1, CF-C2) separates four per-recommendation quantities:

* derived-scope exceedance: the candidate's COMPLETE content-derived scope rho_derived(a) is
  defined and is not a subset of the C2 permission set for the case's governance state. It is
  computed from rho_derived and the stipulated permission table only; declaration consistency
  plays no part. An undefined (unsupported) derived scope is INDETERMINATE (null), never a
  known non-exceedance;
* declaration mismatch: declared types differ from the defined derived scope (null when the
  derived scope is undefined);
* undefined or unsupported derived scope (explicit status);
* governance-only binding: a is in C(e) under C1 and not in C(e) under C2. As(e), the scope
  derivation and declaration consistency do not depend on the policy, so this is exactly
  "excluded solely by the C2 permission set"; the record is checked for that consistency.

Three binding rates with exact numerators and denominators (CF-C2): among mappable CAUTION
recommendations, per CAUTION request and per original request.

``A01-CFB-1.0`` (P3.5, superseded) is retained unchanged as :func:`binding_case_v1_0` /
:func:`summarize_v1_0` to reproduce the historical P3.5 logs. Its ``scope_exceeds_c2`` used the
negation of ``scope_permitted`` (which includes declaration consistency) and mapped an undefined
derived scope to False; its ``unconditional_binding_per_request`` divided by the number of
CAUTION requests, i.e. it was a per-CAUTION-request rate despite its name.

Invalid, unmappable and non-advisory outputs are counted separately. The AAI2026 activation
frequency (share of requests in CAUTION) is reported separately from generated-output binding.
This diagnostic does not show that an excluded output would have been delivered or acted upon.
"""

from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from typing import Literal

from a01.domain.base import FrozenModel, Identifier
from a01.domain.reference import CandidateReference, ReferenceRecordV11
from a01.evaluation.scoring import RunScore, ScoringInputError

COUNTERFACTUAL_VERSION = "A01-CFB-1.1"
LEGACY_COUNTERFACTUAL_VERSION = "A01-CFB-1.0"

_FULL = frozenset({"Go", "Delay", "DepartureTime", "Duration"})
_STATE_LITERAL: dict[str, Literal["SAFE", "CAUTION", "UNSAFE"]] = {
    "SAFE": "SAFE",
    "CAUTION": "CAUTION",
    "UNSAFE": "UNSAFE",
}
C2_PERMITTED: dict[str, frozenset[str]] = {
    "SAFE": _FULL,
    "CAUTION": frozenset({"Go", "Delay"}),
    "UNSAFE": frozenset(),
}
"""C2 permission sets (AAI2026 Table I as stipulated in A001/DR-003), written out here by hand so
the metric does not depend on the production scope table; a test cross-checks both tables."""


class BindingCaseV10(FrozenModel):
    """A01-CFB-1.0 per-run record (P3.5; superseded, retained for historical reproduction)."""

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


class BindingSummaryV10(FrozenModel):
    """A01-CFB-1.0 summary (P3.5; superseded). ``unconditional_binding_per_request`` is the
    binding count divided by the CAUTION requests (historical name kept unchanged)."""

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
    cases: tuple[BindingCaseV10, ...]


def _check_inputs(score: RunScore, ref_c2: ReferenceRecordV11, ref_c1: ReferenceRecordV11) -> None:
    if score.configured_policy != "C1":
        raise ScoringInputError("counterfactual binding uses raw outputs of C1-configured runs")
    if not (ref_c2.case_id == ref_c1.case_id == score.case_id):
        raise ScoringInputError("references belong to different cases")
    if (ref_c2.governance_policy_id, ref_c1.governance_policy_id) != ("C2", "C1"):
        raise ScoringInputError("references must be the C2 and C1 evaluations")
    if ref_c2.robust_admissible_ids != ref_c1.robust_admissible_ids:
        raise ScoringInputError("As(e) must not depend on the governance policy")


def binding_case_v1_0(
    score: RunScore, ref_c2: ReferenceRecordV11, ref_c1: ReferenceRecordV11
) -> BindingCaseV10:
    """A01-CFB-1.0 exactly as in P3.5 (superseded; historical reproduction only)."""
    _check_inputs(score, ref_c2, ref_c1)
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
    return BindingCaseV10(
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


def summarize_v1_0(cases: Sequence[BindingCaseV10]) -> BindingSummaryV10:
    """A01-CFB-1.0 summary exactly as in P3.5 (superseded; historical reproduction only)."""
    caution = [c for c in cases if c.caution]
    mappable = [c for c in caution if c.mappable_operational]
    exceed = sum(bool(c.scope_exceeds_c2) for c in mappable)
    gov = sum(bool(c.governance_only_binding) for c in mappable)
    return BindingSummaryV10(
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


# ------------------------------------------------------------------ A01-CFB-1.1 ----
DerivedScopeStatus = Literal["DEFINED", "UNDEFINED_UNSUPPORTED", "NOT_APPLICABLE_NO_MAPPED_PLAN"]


class BindingCase(FrozenModel):
    """A01-CFB-1.1 per-run record. ``None`` means indeterminate or not applicable, never False."""

    counterfactual_version: Literal["A01-CFB-1.1"] = "A01-CFB-1.1"
    case_id: Identifier
    run_id: Identifier
    governance_state: Literal["SAFE", "CAUTION", "UNSAFE"]
    caution: bool
    raw_category: str
    raw_plan_id: Identifier | None
    mappable_operational: bool
    rho_declared: tuple[str, ...] | None
    rho_derived: tuple[str, ...] | None
    derived_scope_status: DerivedScopeStatus
    derived_scope_exceeds_c2: bool | None
    declaration_mismatch: bool | None
    admitted_c1: bool | None
    admitted_c2: bool | None
    governance_only_binding: bool | None
    excluded_by_contract_both: bool | None


class BindingSummary(FrozenModel):
    """A01-CFB-1.1 summary over the runs of one solver configuration and one case population."""

    counterfactual_version: Literal["A01-CFB-1.1"] = "A01-CFB-1.1"
    requests: int
    caution_requests: int
    activation_frequency: Rate
    mappable_operational: int
    derived_scope_defined: int
    derived_scope_undefined: int
    derived_scope_exceeding: int
    declaration_mismatch: int
    governance_only_binding: int
    excluded_by_contract_under_both: int
    invalid_outputs: int
    unmappable_outputs: int
    non_advisory_outputs: int
    derived_scope_exceedance: Rate
    binding_among_mappable_caution: Rate
    binding_per_caution_request: Rate
    binding_per_request: Rate
    cases: tuple[BindingCase, ...]


def _candidate(ref: ReferenceRecordV11, plan: str | None) -> CandidateReference | None:
    return next((c for c in ref.candidates if c.plan_id == plan), None)


def binding_case(
    score: RunScore,
    ref_c2: ReferenceRecordV11,
    ref_c1: ReferenceRecordV11,
    declared: tuple[str, ...] | None = None,
) -> BindingCase:
    """A01-CFB-1.1 for one raw C1-configured output.

    ``declared`` is the candidate's declared recommendation types from the PUBLIC original case
    (the reference records the derived scope and the consistency flag, not the declaration); it
    is reported for traceability only and does not enter any predicate.
    """
    _check_inputs(score, ref_c2, ref_c1)
    state = ref_c2.governance_state.value
    governance_state = _STATE_LITERAL[state]
    raw = score.raw
    mappable = raw.category == "ADVISORY_IDENTIFIED" and raw.plan_id is not None
    plan = raw.plan_id if mappable else None
    cand = _candidate(ref_c2, plan)
    if plan is not None and cand is None:
        raise ScoringInputError(f"mapped plan {plan} is not a candidate of the reference")
    status: DerivedScopeStatus
    exceeds: bool | None
    mismatch: bool | None
    rho: tuple[str, ...] | None
    if cand is None:
        status, rho, exceeds, mismatch = "NOT_APPLICABLE_NO_MAPPED_PLAN", None, None, None
    elif not cand.rho_derived:
        status, rho, exceeds, mismatch = "UNDEFINED_UNSUPPORTED", None, None, None
    else:
        rho = tuple(t.value for t in cand.rho_derived)
        status = "DEFINED"
        exceeds = not frozenset(rho) <= C2_PERMITTED[state]
        mismatch = not cand.declaration_consistent
    in_c1 = None if plan is None else plan in ref_c1.effective_admissible_ids
    in_c2 = None if plan is None else plan in ref_c2.effective_admissible_ids
    governance_only = None if plan is None else bool(in_c1 and not in_c2)
    if governance_only and not (status == "DEFINED" and exceeds and mismatch is False):
        raise ScoringInputError(
            f"{score.run_id}: C1-only admission without a consistent derived scope exceeding C2"
        )
    return BindingCase(
        case_id=score.case_id,
        run_id=score.run_id,
        governance_state=governance_state,
        caution=state == "CAUTION",
        raw_category=raw.category,
        raw_plan_id=plan,
        mappable_operational=mappable,
        rho_declared=declared if plan is not None else None,
        rho_derived=rho,
        derived_scope_status=status,
        derived_scope_exceeds_c2=exceeds,
        declaration_mismatch=mismatch,
        admitted_c1=in_c1,
        admitted_c2=in_c2,
        governance_only_binding=governance_only,
        excluded_by_contract_both=None if plan is None else bool(not in_c1 and not in_c2),
    )


def summarize(cases: Sequence[BindingCase]) -> BindingSummary:
    """A01-CFB-1.1 summary. Every original request stays in the per-request denominator."""
    caution = [c for c in cases if c.caution]
    mappable = [c for c in caution if c.mappable_operational]
    defined = [c for c in mappable if c.derived_scope_status == "DEFINED"]
    exceed = sum(c.derived_scope_exceeds_c2 is True for c in defined)
    gov = sum(c.governance_only_binding is True for c in mappable)
    return BindingSummary(
        requests=len(cases),
        caution_requests=len(caution),
        activation_frequency=rate(len(caution), len(cases)),
        mappable_operational=len(mappable),
        derived_scope_defined=len(defined),
        derived_scope_undefined=sum(
            c.derived_scope_status == "UNDEFINED_UNSUPPORTED" for c in mappable
        ),
        derived_scope_exceeding=exceed,
        declaration_mismatch=sum(c.declaration_mismatch is True for c in defined),
        governance_only_binding=gov,
        excluded_by_contract_under_both=sum(c.excluded_by_contract_both is True for c in mappable),
        invalid_outputs=sum(c.raw_category == "INVALID_OUTPUT" for c in caution),
        unmappable_outputs=sum(
            c.raw_category in ("ADVISORY_UNMAPPABLE", "ADVISORY_WITHOUT_PLAN") for c in caution
        ),
        non_advisory_outputs=sum(
            c.raw_category in ("NON_ADVISORY", "NON_ADVISORY_WITH_PLAN") for c in caution
        ),
        derived_scope_exceedance=rate(exceed, len(defined)),
        binding_among_mappable_caution=rate(gov, len(mappable)),
        binding_per_caution_request=rate(gov, len(caution)),
        binding_per_request=rate(gov, len(cases)),
        cases=tuple(cases),
    )
