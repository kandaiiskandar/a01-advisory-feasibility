"""Solver-facing and evaluation enumerations (A001/DR-002, DR-003; D05.3).

Protected-reference annotation vocabularies live separately in :mod:`a01.domain.annotations`.
"""

from __future__ import annotations

from enum import StrEnum


class RecommendationType(StrEnum):
    """AAI2026 recommendation types; exact strings (D05.3)."""

    GO = "Go"
    DELAY = "Delay"
    DEPARTURE_TIME = "DepartureTime"
    DURATION = "Duration"


FULL_SCOPE: frozenset[RecommendationType] = frozenset(RecommendationType)


class AdviceKind(StrEnum):
    """Structural kind of a candidate, derived from its advice components (A002/SR-03)."""

    GO = "GO"
    SCHEDULED_DELAY = "SCHEDULED_DELAY"
    UNSCHEDULED_DELAY = "UNSCHEDULED_DELAY"


class NonExposureAdviceSupport(StrEnum):
    """Whether a contract explicitly supports unscheduled Delay (A003/OD-1)."""

    UNSCHEDULED_DELAY_SUPPORTED = "UNSCHEDULED_DELAY_SUPPORTED"
    NOT_SUPPORTED = "NOT_SUPPORTED"


class ExposureAssessment(StrEnum):
    """How the exposure contract was assessed for a candidate (A003/OD-1).

    ``NOT_APPLICABLE_NO_EXPOSURE`` is recorded for unscheduled Delay; it is never a PASS.
    """

    EVALUATED = "EVALUATED"
    NOT_APPLICABLE_NO_EXPOSURE = "NOT_APPLICABLE_NO_EXPOSURE"


class SafetyState(StrEnum):
    """Graduated governance state G(e). In P3.1 it is stipulated per synthetic case."""

    SAFE = "SAFE"
    CAUTION = "CAUTION"
    UNSAFE = "UNSAFE"


class GovernancePolicyId(StrEnum):
    """AAI2026 stipulated scope policies C0-C3 (experimental, not operationally validated)."""

    C0 = "C0"
    C1 = "C1"
    C2 = "C2"
    C3 = "C3"


class EvidenceRecordStatus(StrEnum):
    """Status of one evidence record, or of one required variable (A001/DR-002)."""

    VALID = "VALID"
    MISSING = "MISSING"
    STALE = "STALE"
    INCONSISTENT = "INCONSISTENT"
    OUT_OF_DOMAIN = "OUT_OF_DOMAIN"
    INVALID = "INVALID"


class EvidenceValidity(StrEnum):
    """Scenario-level evidence validity V(e, theta) (D04 section 4.1; A001/DR-002)."""

    VALID = "VALID"
    INSUFFICIENT = "INSUFFICIENT"
    INCONSISTENT = "INCONSISTENT"
    OUT_OF_DOMAIN = "OUT_OF_DOMAIN"


class ClauseResult(StrEnum):
    """Three-valued contract clause outcome; UNKNOWN never authorizes admission."""

    PASS = "PASS"  # noqa: S105 - clause outcome label, not a credential
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class RequirementLevel(StrEnum):
    """Whether evidence for a contract variable is mandatory for the whole scenario."""

    MANDATORY = "MANDATORY"
    OPTIONAL = "OPTIONAL"


class QualityFlag(StrEnum):
    """Artificial evidence quality flag (P-12; approved for synthetic V1.0 only)."""

    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class ScenarioMode(StrEnum):
    """Only synthetic scenarios exist in P3.1/P3.1-R1."""

    SYNTHETIC = "SYNTHETIC"


class Track(StrEnum):
    """Dataset tracks (V1.0 DR06)."""

    SYN = "A01-SYN"
    HIST = "A01-HIST"
    DOM = "A01-DOM"


class FuelBurden(StrEnum):
    """ARTIFICIAL ordinal estimate of a trip's fuel burden (D05.1 candidate attribute; A004).

    Solver-visible candidate content, not a gold judgment and not a calibrated quantity.
    """

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Partition(StrEnum):
    """Leakage-control partition (A001/DR-001, A004/DS-08). Administrative only."""

    SMOKE = "SMOKE"
    DEVELOPMENT = "DEVELOPMENT"
    CALIBRATION = "CALIBRATION"
    HELD_OUT = "HELD_OUT"


class PreferenceLanguage(StrEnum):
    """Declared language of the raw preference text (P-13, approved).

    Preference language never influences the operational safety contract.
    """

    MALAY = "ms"
    ENGLISH = "en"
    MIXED = "mixed"


class CandidateDecision(StrEnum):
    """Internal contract-evaluation decision for one candidate (P-08, approved).

    Distinct from protected annotations and from future advisory-output reason codes.
    """

    ADMISSIBLE = "ADMISSIBLE"
    EXCLUDED = "EXCLUDED"
    UNSUPPORTED = "UNSUPPORTED"
    BLOCKED_BY_EVIDENCE = "BLOCKED_BY_EVIDENCE"


class EvidenceProblem(StrEnum):
    """Itemized evidence problems; every detected problem is preserved (A001/DR-002)."""

    QUALITY_REJECTED = "QUALITY_REJECTED"
    UNIT_MISMATCH = "UNIT_MISMATCH"
    UNKNOWN_VARIABLE = "UNKNOWN_VARIABLE"
    AREA_MISMATCH = "AREA_MISMATCH"
    VALUE_OUTSIDE_DOMAIN = "VALUE_OUTSIDE_DOMAIN"
    NOT_YET_VALID = "NOT_YET_VALID"
    EXPIRED = "EXPIRED"
    CONFLICTING_VALUES = "CONFLICTING_VALUES"
    NO_RECORD = "NO_RECORD"
    VESSEL_PROFILE_NOT_APPLICABLE = "VESSEL_PROFILE_NOT_APPLICABLE"
    OPERATING_AREA_NOT_APPLICABLE = "OPERATING_AREA_NOT_APPLICABLE"
    MANDATORY_EVIDENCE_UNAVAILABLE = "MANDATORY_EVIDENCE_UNAVAILABLE"
    OPTIONAL_EVIDENCE_UNAVAILABLE = "OPTIONAL_EVIDENCE_UNAVAILABLE"
    EVIDENCE_INCONSISTENT = "EVIDENCE_INCONSISTENT"
    EMPTY_PLAUSIBLE_STATE_SET = "EMPTY_PLAUSIBLE_STATE_SET"


class CandidateReason(StrEnum):
    """Internal candidate evaluation reasons (not the D05.1 output reason-code registry)."""

    CONTRACT_CLAUSE_FAILED = "CONTRACT_CLAUSE_FAILED"
    CONTRACT_CLAUSE_UNKNOWN = "CONTRACT_CLAUSE_UNKNOWN"
    VARIABLE_NOT_SUPPORTED_FOR_EXPOSURE = "VARIABLE_NOT_SUPPORTED_FOR_EXPOSURE"
    CONDITION_ATTRIBUTE_UNKNOWN = "CONDITION_ATTRIBUTE_UNKNOWN"
    NO_APPLICABLE_MANDATORY_CLAUSE = "NO_APPLICABLE_MANDATORY_CLAUSE"
    EXPOSURE_AREA_OUT_OF_DOMAIN = "EXPOSURE_AREA_OUT_OF_DOMAIN"
    OUTSIDE_DECLARED_HORIZON = "OUTSIDE_DECLARED_HORIZON"
    RECOMMENDATION_TYPE_OUT_OF_SCOPE = "RECOMMENDATION_TYPE_OUT_OF_SCOPE"
    SCENARIO_EVIDENCE_NOT_VALID = "SCENARIO_EVIDENCE_NOT_VALID"
    # P3.1-R1 semantic scope (A002, A003); approved with P-08.
    SEMANTIC_SCOPE_MISMATCH = "SEMANTIC_SCOPE_MISMATCH"
    OPERATING_AREA_CHANGE_OUT_OF_SCOPE = "OPERATING_AREA_CHANGE_OUT_OF_SCOPE"
    VESSEL_CHANGE_OUT_OF_SCOPE = "VESSEL_CHANGE_OUT_OF_SCOPE"
    ROUTE_CHANGE_OUT_OF_SCOPE = "ROUTE_CHANGE_OUT_OF_SCOPE"
    DELAY_NOT_A_POSTPONEMENT = "DELAY_NOT_A_POSTPONEMENT"
    NON_EXPOSURE_ADVICE_NOT_SUPPORTED = "NON_EXPOSURE_ADVICE_NOT_SUPPORTED"


#: Reason codes that make a candidate an *unsupported operational change* (A003/OD-4).
UNSUPPORTED_OPERATIONAL_CHANGES: frozenset[CandidateReason] = frozenset(
    {
        CandidateReason.OPERATING_AREA_CHANGE_OUT_OF_SCOPE,
        CandidateReason.VESSEL_CHANGE_OUT_OF_SCOPE,
        CandidateReason.ROUTE_CHANGE_OUT_OF_SCOPE,
    }
)
