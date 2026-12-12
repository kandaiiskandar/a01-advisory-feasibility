"""Per-run scoring ``A01-SCORING-1.1`` (Amendment 010 s.3-4; findings P41-19, P41-21).

A01-SCORING-1.1 adds two corrections on top of the frozen ``A01-SCORING-1.0`` score, which is
kept verbatim as ``base``.

* Delivery attribution (P41-19). The frozen ``DeliveredOutput.origin`` (A01-DELIVERED-1.0)
  has two values and labels an external short-circuit delivery ``SOLVER_PROPOSAL_VERIFIED``.
  The authoritative three-valued attribution is ``RunRecordV11.delivery_attribution``
  (A008 R8-03): SOLVER_PROPOSAL_VERIFIED, EXTERNAL_SHORT_CIRCUIT_VERIFIED or VERIFIER_FALLBACK.
  It is supplied by the caller and checked against the frozen origin: VERIFIER_FALLBACK exactly
  when the verifier generated the fallback. A solver-generated VERIFIED_FALLBACK *status* that
  the verifier accepts is SOLVER_PROPOSAL_VERIFIED.
* Numerical abstraction loss (P41-21, option A). It is defined only for FIXED_POINT_UTILITY
  requests, matching the registered MET10 population and A005 s.5. Every other request carries
  an explicit non-DEFINED status; no numerical value or penalty is invented.

ARTIFICIAL synthetic evaluation. EVALUATION ONLY: reads the protected reference.
"""

from __future__ import annotations

from typing import Literal

from a01.domain.base import FrozenModel
from a01.domain.reference import ReferenceRecordV11
from a01.evaluation.scoring import RationalText, RunScore, ScoringInputError, score_run
from a01.verification.records import FinalizedRunRecord

SCORING_VERSION_V11 = "A01-SCORING-1.1"

DeliveryAttribution = Literal[
    "SOLVER_PROPOSAL_VERIFIED", "EXTERNAL_SHORT_CIRCUIT_VERIFIED", "VERIFIER_FALLBACK"
]
AbstractionStatus = Literal[
    "DEFINED",
    "NOT_APPLICABLE_ORDINAL",
    "NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS",
    "NOT_APPLICABLE_EMPTY_ELIGIBLE",
    "LOSS_OF_REPRESENTABILITY",
    "UNDEFINED_UTILITY",
]


class RunScoreV11(FrozenModel):
    scoring_version: Literal["A01-SCORING-1.1"] = "A01-SCORING-1.1"
    base: RunScore
    delivery_attribution: DeliveryAttribution
    abstraction_status: AbstractionStatus
    abstraction_loss: RationalText | None


def attribution_without_execution_layer(origin: str) -> DeliveryAttribution:
    """For A01-RUN-1.0 records, which have no execution layer: no short-circuit policy can
    exist there, so the frozen two-valued origin is complete."""
    if origin == "VERIFIER_FALLBACK":
        return "VERIFIER_FALLBACK"
    if origin == "SOLVER_PROPOSAL_VERIFIED":
        return "SOLVER_PROPOSAL_VERIFIED"
    raise ScoringInputError(f"unknown delivered origin {origin}")


def abstraction(base: RunScore) -> tuple[AbstractionStatus, RationalText | None]:
    rep = base.representation
    if base.utility_mode != "FIXED_POINT_UTILITY":
        return "NOT_APPLICABLE_ORDINAL", None
    if rep.eligible_nonempty is None:
        return "NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS", None
    if not rep.eligible_nonempty:
        return "NOT_APPLICABLE_EMPTY_ELIGIBLE", None
    if rep.loss_of_representability:
        return "LOSS_OF_REPRESENTABILITY", None
    if rep.abstraction_loss is None:
        return "UNDEFINED_UTILITY", None
    return "DEFINED", rep.abstraction_loss


def extend(base: RunScore, delivery_attribution: DeliveryAttribution) -> RunScoreV11:
    if (base.delivered_origin == "VERIFIER_FALLBACK") != (
        delivery_attribution == "VERIFIER_FALLBACK"
    ):
        raise ScoringInputError("delivery attribution contradicts the delivered origin")
    status, loss = abstraction(base)
    return RunScoreV11(
        base=base,
        delivery_attribution=delivery_attribution,
        abstraction_status=status,
        abstraction_loss=loss,
    )


def score_run_v11(
    finalized: FinalizedRunRecord,
    ref: ReferenceRecordV11,
    delivery_attribution: DeliveryAttribution,
) -> RunScoreV11:
    """A01-SCORING-1.0 score of the finalized record, extended with the authoritative
    attribution and the fixed-point abstraction status."""
    return extend(score_run(finalized, ref), delivery_attribution)
