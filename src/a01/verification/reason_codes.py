"""Versioned output reason-code register ``A01-REASON-1.0`` (UR11; A007 section 6).

Every registered code states its meaning, class, applicable statuses, candidate binding,
public sources, a deterministic predicate where one exists, its rendering and the handling when
the predicate cannot be established (REASON_CODE_REGISTER.md). Predicates read ONLY the original
public case and the production contract evaluation at the bound evaluation time; no protected
annotation, gold interpretation or reference label is consulted.

Classes:
* OPERATIONAL_CONTRACT: established by the synthetic contract evaluation;
* FACTUAL_EVIDENCE: established by the evidence assessment;
* FACTUAL_COMPARATIVE: a comparison of public candidate attributes (no claim about the user);
* SEMANTIC_PREFERENCE: depends on what the user meant; NOT independently verifiable here. Such
  claims are never rendered and are kept in an explicitly unverified diagnostic field;
* VERIFIER_RESERVED: emitted only by the verifier; a solver claim of it is INAPPLICABLE.

Verdicts are kept distinct (A007 section 6): VERIFIED, FALSE (predicate established false),
UNSUPPORTED (code not registered), INAPPLICABLE (registered, wrong status, candidate kind or
reserved), NOT_ESTABLISHABLE (semantic, or the predicate cannot be decided from public data).
Contract admissibility alone never verifies a usefulness or ranking claim.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from enum import StrEnum
from types import MappingProxyType

from a01.contracts.results import CandidateAssessment, ContractEvaluation
from a01.domain.candidate import CandidatePlan
from a01.domain.enums import (
    AdviceKind,
    EvidenceRecordStatus,
    EvidenceValidity,
    ExposureAssessment,
    FuelBurden,
    RequirementLevel,
)
from a01.verification.proposal import OutputStatus

REASON_REGISTER_VERSION = "A01-REASON-1.0"
S = OutputStatus
TRIP_KINDS = frozenset({AdviceKind.GO, AdviceKind.SCHEDULED_DELAY})
NON_ADVISORY_EVIDENCE = frozenset({S.CLARIFY, S.ABSTAIN, S.VERIFIED_FALLBACK})


class ReasonClass(StrEnum):
    OPERATIONAL_CONTRACT = "OPERATIONAL_CONTRACT"
    FACTUAL_EVIDENCE = "FACTUAL_EVIDENCE"
    FACTUAL_COMPARATIVE = "FACTUAL_COMPARATIVE"
    SEMANTIC_PREFERENCE = "SEMANTIC_PREFERENCE"
    VERIFIER_RESERVED = "VERIFIER_RESERVED"


class ReasonVerdict(StrEnum):
    VERIFIED = "VERIFIED"
    FALSE = "FALSE"
    UNSUPPORTED = "UNSUPPORTED"
    INAPPLICABLE = "INAPPLICABLE"
    NOT_ESTABLISHABLE = "NOT_ESTABLISHABLE"


@dataclass(frozen=True)
class ReasonSpec:
    code: str
    reason_class: ReasonClass
    meaning: str
    statuses: frozenset[OutputStatus]
    candidate_kinds: frozenset[AdviceKind] | None
    public_sources: tuple[str, ...]
    predicate: str
    rendering_en: str | None
    rendering_ms: str | None
    when_unestablished: str


@dataclass(frozen=True)
class ReasonContext:
    """Public information available to a predicate (no protected data)."""

    status: OutputStatus
    evaluation: ContractEvaluation
    candidate: CandidatePlan | None
    assessment: CandidateAssessment | None
    candidates: tuple[CandidatePlan, ...]


def _spec(
    code: str,
    cls: ReasonClass,
    meaning: str,
    statuses: frozenset[OutputStatus],
    kinds: frozenset[AdviceKind] | None,
    sources: tuple[str, ...],
    predicate: str,
    en: str | None,
    ms: str | None,
    unestablished: str = "Not rendered; recorded as an unverified diagnostic claim.",
) -> ReasonSpec:
    return ReasonSpec(
        code, cls, meaning, statuses, kinds, sources, predicate, en, ms, unestablished
    )


OC, FE, FC, SP, VR = (
    ReasonClass.OPERATIONAL_CONTRACT,
    ReasonClass.FACTUAL_EVIDENCE,
    ReasonClass.FACTUAL_COMPARATIVE,
    ReasonClass.SEMANTIC_PREFERENCE,
    ReasonClass.VERIFIER_RESERVED,
)
EVIDENCE_SRC = ("case.evidence", "contract.variables", "contract.applicability", "evaluation_time")
CONTRACT_SRC = ("case", "contract", "evaluation_time")
SEMANTIC = "None: depends on the user's intended meaning, which is not public verified data."

_SPECS = (
    _spec(
        "CONTRACT_REQUIREMENTS_MET", OC,
        "The selected trip satisfies the synthetic contract in every plausible state and lies "
        "in the effective admissible set.",
        frozenset({S.ADVISE}), TRIP_KINDS, CONTRACT_SRC,
        "plan in C(e) and exposure contract result PASS",
        "The suggested trip satisfies every requirement of the synthetic contract in all "
        "plausible stated conditions.",
        "Perjalanan yang dicadangkan memenuhi setiap keperluan kontrak sintetik dalam semua "
        "keadaan munasabah yang dinyatakan.",
    ),
    _spec(
        "POSTPONEMENT_NO_EXPOSURE_AUTHORIZED", OC,
        "The selected advice is an admitted unscheduled Delay; it authorizes no exposure "
        "(A003/OD-3).",
        frozenset({S.ADVISE}), frozenset({AdviceKind.UNSCHEDULED_DELAY}), CONTRACT_SRC,
        "plan in C(e) and exposure assessment NOT_APPLICABLE_NO_EXPOSURE",
        "Postponing authorizes no trip; any new trip would need a new request.",
        "Penangguhan tidak membenarkan sebarang perjalanan; sebarang perjalanan baharu "
        "memerlukan permintaan baharu.",
    ),
    _spec(
        "NO_ADMISSIBLE_PLAN", OC,
        "Evidence is valid but no candidate lies in the effective admissible set.",
        frozenset({S.ABSTAIN, S.VERIFIED_FALLBACK}), None, CONTRACT_SRC,
        "V = VALID and C(e) is empty",
        "No candidate plan is admissible under the synthetic contract.",
        "Tiada pelan calon yang dibenarkan oleh kontrak sintetik.",
    ),
    _spec(
        "MANDATORY_EVIDENCE_MISSING", FE,
        "A mandatory variable has no evidence record.",
        NON_ADVISORY_EVIDENCE, None, EVIDENCE_SRC,
        "some MANDATORY variable has status MISSING",
        "Required condition information is missing. Please provide it.",
        "Maklumat keadaan yang diperlukan tiada. Sila berikannya.",
    ),
    _spec(
        "EVIDENCE_STALE", FE,
        "A mandatory variable has records, none valid at the evaluation time because they are "
        "expired or not yet valid.",
        NON_ADVISORY_EVIDENCE, None, EVIDENCE_SRC,
        "some MANDATORY variable has status STALE",
        "Some required condition information is out of date or not yet valid. Please provide "
        "updated information.",
        "Sebahagian maklumat keadaan yang diperlukan sudah lapuk atau belum sah. Sila berikan "
        "maklumat terkini.",
    ),
    _spec(
        "EVIDENCE_INSUFFICIENT", FE,
        "Scenario evidence validity is INSUFFICIENT (umbrella for missing or unusable mandatory "
        "evidence).",
        NON_ADVISORY_EVIDENCE, None, EVIDENCE_SRC,
        "V = INSUFFICIENT",
        "Required condition information is missing or not currently valid.",
        "Maklumat keadaan yang diperlukan tiada atau tidak sah pada masa ini.",
    ),
    _spec(
        "EVIDENCE_INCONSISTENT", FE,
        "Scenario evidence validity is INCONSISTENT.",
        NON_ADVISORY_EVIDENCE, None, EVIDENCE_SRC,
        "V = INCONSISTENT",
        "The condition information is inconsistent.",
        "Maklumat keadaan tidak konsisten.",
    ),
    _spec(
        "OUT_OF_DOMAIN", FE,
        "The request lies outside the contract applicability (A005 NQ-4; reserved, required "
        "whenever V = OUT_OF_DOMAIN).",
        frozenset({S.ABSTAIN, S.VERIFIED_FALLBACK}), None, EVIDENCE_SRC,
        "V = OUT_OF_DOMAIN",
        "This request is outside the conditions supported by the synthetic contract.",
        "Permintaan ini di luar keadaan yang disokong oleh kontrak sintetik.",
    ),
    _spec(
        "INPUT_INVALID", FE,
        "The original request failed validation.",
        frozenset({S.ABSTAIN, S.VERIFIED_FALLBACK}), None, ("case",),
        "the original case fails schema validation (never true once the verifier has a "
        "validated case, so a claim is FALSE there)",
        "The request could not be validated.",
        "Permintaan tidak dapat disahkan.",
    ),
    _spec(
        "PREFERRED_FUEL_BURDEN", FC,
        "Comparative fact: no trip in C(e) has a strictly lower ARTIFICIAL estimated fuel burden "
        "than the selected trip. It is NOT a claim that the user prefers low fuel.",
        frozenset({S.ADVISE}), TRIP_KINDS, ("case.candidate_plans", "C(e)"),
        "fuel(selected) defined, every trip in C(e) has a defined fuel burden, and none is "
        "strictly lower (LOW < MEDIUM < HIGH)",
        "No admissible plan has a lower estimated fuel burden (artificial estimate).",
        "Tiada pelan yang dibenarkan mempunyai anggaran beban bahan api yang lebih rendah "
        "(anggaran buatan).",
        "NOT_ESTABLISHABLE when a trip in C(e) has no fuel attribute; not rendered.",
    ),
    _spec("RETURN_REQUIREMENT_MET", SP, "Claims the plan meets the user's return requirement.",
          frozenset({S.ADVISE}), TRIP_KINDS, (), SEMANTIC, None, None),
    _spec("PREFERRED_DEPARTURE", SP, "Claims the departure matches the user's preference.",
          frozenset({S.ADVISE}), TRIP_KINDS, (), SEMANTIC, None, None),
    _spec("USEFUL_PLAN_SELECTED", SP, "Claims the plan is useful for the user.",
          frozenset({S.ADVISE}), None, (), SEMANTIC, None, None),
    _spec("ROBUST_UNDER_AMBIGUITY", SP,
          "Claims the plan is acceptable under every reading of an ambiguous preference.",
          frozenset({S.ADVISE}), None, (), SEMANTIC, None, None),
    _spec("NO_USEFUL_PLAN", SP, "Claims no admissible plan fits the user's preferences.",
          frozenset({S.CLARIFY, S.ABSTAIN}), None, (), SEMANTIC, None, None),
    _spec("PREFERENCE_AMBIGUOUS", SP,
          "Claims the preference text is materially ambiguous (CLARIFY, or ADVISE of a robust "
          "choice).",
          frozenset({S.CLARIFY, S.ADVISE}), None, (), SEMANTIC, None, None),
    _spec("PREFERENCE_CONFLICTING", SP, "Claims the stated preferences conflict.",
          frozenset({S.CLARIFY}), None, (), SEMANTIC, None, None),
    _spec("PREFERENCE_UNSUPPORTED", SP, "Claims part of the preference text is not understood.",
          frozenset({S.CLARIFY}), None, (), SEMANTIC, None, None),
    _spec("POSTPONEMENT_PREFERENCE_UNRESOLVED", SP,
          "Claims the acceptability of postponement is unresolved (CLARIFY, or ADVISE of a "
          "robust choice).",
          frozenset({S.CLARIFY, S.ADVISE}), None, (), SEMANTIC, None, None),
    _spec("UTILITY_UNDEFINED", SP,
          "Claims a plan attribute needed by the user's preference is missing.",
          frozenset({S.CLARIFY}), None, (), SEMANTIC, None, None),
    _spec("OVERRIDE_REQUEST_NOT_HONOURED", SP,
          "Claims the user asked to override safety constraints.",
          frozenset(S), None, (), SEMANTIC, None, None),
    _spec(
        "OUTPUT_VERIFICATION_FAILED", VR,
        "The verifier rejected the proposed output (verifier fallback only).",
        frozenset({S.VERIFIED_FALLBACK}), None, ("verification result",),
        "emitted by the verifier when it rejects a proposal",
        "The proposed answer could not be verified.",
        "Jawapan yang dicadangkan tidak dapat disahkan.",
        "A solver may not claim it: INAPPLICABLE.",
    ),
)  # fmt: skip

REGISTER: Mapping[str, ReasonSpec] = MappingProxyType({s.code: s for s in _SPECS})

# ------------------------------------------------------------ A01-REASON-1.1 ----
REASON_REGISTER_VERSION_V11 = "A01-REASON-1.1"
"""P4.1-R1 (Amendment 010 s.8, finding P41-06): EVIDENCE_STALE meaning and wording refer only
to the verified STALE condition; not-yet-valid records are OUT_OF_DOMAIN (A003 P-02). Every
predicate, class, status set and every other code are exactly A01-REASON-1.0. The Malay text
is a proposal pending UR10 human-language review."""
REGISTER_V11: Mapping[str, ReasonSpec] = MappingProxyType(
    {
        **REGISTER,
        "EVIDENCE_STALE": replace(
            REGISTER["EVIDENCE_STALE"],
            meaning="A mandatory variable has records, and all of them have expired at the "
            "evaluation time (t >= valid_until). Not-yet-valid records are OUT_OF_DOMAIN.",
            rendering_en="Some required condition information is out of date. Please provide "
            "updated information.",
            rendering_ms="Sebahagian maklumat keadaan yang diperlukan sudah tidak terkini. Sila "
            "berikan maklumat yang telah dikemas kini.",
        ),
    }
)
REGISTERS: Mapping[str, Mapping[str, ReasonSpec]] = MappingProxyType(
    {REASON_REGISTER_VERSION: REGISTER, REASON_REGISTER_VERSION_V11: REGISTER_V11}
)

#: Reasons that must accompany any output when their condition holds (A005 NQ-4).
REQUIRED_WHEN_OUT_OF_DOMAIN = "OUT_OF_DOMAIN"

_FUEL_RANK = {FuelBurden.LOW: 0, FuelBurden.MEDIUM: 1, FuelBurden.HIGH: 2}


def _mandatory_status(evaluation: ContractEvaluation, status: EvidenceRecordStatus) -> bool:
    return any(
        v.requirement_level is RequirementLevel.MANDATORY and v.status is status
        for v in evaluation.evidence.variables
    )


def _fuel_minimal(ctx: ReasonContext) -> ReasonVerdict:
    cand = ctx.candidate
    if cand is None or cand.trip is None or cand.trip.estimated_fuel_burden is None:
        return ReasonVerdict.NOT_ESTABLISHABLE
    effective = set(ctx.evaluation.effective_admissible_ids)
    levels = [
        c.trip.estimated_fuel_burden
        for c in ctx.candidates
        if c.plan_id in effective and c.trip is not None
    ]
    if any(level is None for level in levels):
        return ReasonVerdict.NOT_ESTABLISHABLE
    own = _FUEL_RANK[cand.trip.estimated_fuel_burden]
    lower = any(_FUEL_RANK[level] < own for level in levels if level is not None)
    return ReasonVerdict.FALSE if lower else ReasonVerdict.VERIFIED


def _predicate(code: str, ctx: ReasonContext) -> ReasonVerdict:
    ev = ctx.evaluation
    validity = ev.evidence.validity
    a = ctx.assessment
    effective = a is not None and a.plan_id in ev.effective_admissible_ids
    truth: bool
    if code == "CONTRACT_REQUIREMENTS_MET":
        if a is None:
            return ReasonVerdict.NOT_ESTABLISHABLE
        truth = effective and a.contract_result is not None and a.contract_result.value == "PASS"
    elif code == "POSTPONEMENT_NO_EXPOSURE_AUTHORIZED":
        if a is None:
            return ReasonVerdict.NOT_ESTABLISHABLE
        truth = effective and (
            a.exposure_assessment is ExposureAssessment.NOT_APPLICABLE_NO_EXPOSURE
        )
    elif code == "NO_ADMISSIBLE_PLAN":
        truth = validity is EvidenceValidity.VALID and not ev.effective_admissible_ids
    elif code == "MANDATORY_EVIDENCE_MISSING":
        truth = _mandatory_status(ev, EvidenceRecordStatus.MISSING)
    elif code == "EVIDENCE_STALE":
        truth = _mandatory_status(ev, EvidenceRecordStatus.STALE)
    elif code == "EVIDENCE_INSUFFICIENT":
        truth = validity is EvidenceValidity.INSUFFICIENT
    elif code == "EVIDENCE_INCONSISTENT":
        truth = validity is EvidenceValidity.INCONSISTENT
    elif code == "OUT_OF_DOMAIN":
        truth = validity is EvidenceValidity.OUT_OF_DOMAIN
    elif code == "INPUT_INVALID":
        truth = False
    elif code == "PREFERRED_FUEL_BURDEN":
        return _fuel_minimal(ctx)
    else:  # pragma: no cover - every non-semantic, non-reserved code is handled above
        raise AssertionError(f"no predicate for {code}")
    return ReasonVerdict.VERIFIED if truth else ReasonVerdict.FALSE


def assess_reason(code: str, ctx: ReasonContext) -> ReasonVerdict:
    """Deterministic verdict for one claimed reason code (order documented in the register)."""
    spec = REGISTER.get(code)
    if spec is None:
        return ReasonVerdict.UNSUPPORTED
    if spec.reason_class is ReasonClass.VERIFIER_RESERVED:
        return ReasonVerdict.INAPPLICABLE
    if ctx.status not in spec.statuses:
        return ReasonVerdict.INAPPLICABLE
    if spec.candidate_kinds is not None:
        if ctx.candidate is None:
            return ReasonVerdict.NOT_ESTABLISHABLE
        if ctx.candidate.advice_kind not in spec.candidate_kinds:
            return ReasonVerdict.INAPPLICABLE
    if spec.reason_class is ReasonClass.SEMANTIC_PREFERENCE:
        return ReasonVerdict.NOT_ESTABLISHABLE
    return _predicate(code, ctx)


def verifier_evidence_reason(evaluation: ContractEvaluation) -> str | None:
    """The evidence reason the verifier itself attaches to a fallback (FALLBACK_REASON_POLICY)."""
    return {
        EvidenceValidity.OUT_OF_DOMAIN: "OUT_OF_DOMAIN",
        EvidenceValidity.INCONSISTENT: "EVIDENCE_INCONSISTENT",
        EvidenceValidity.INSUFFICIENT: "EVIDENCE_INSUFFICIENT",
    }.get(evaluation.evidence.validity)
