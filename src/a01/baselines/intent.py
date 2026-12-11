"""B0 parsed preference intent (A005/BD-02). Solver-side type, independent of the protected schema.

B0 builds this from the raw preference text alone (``a01.baselines.parser``). The evaluation-only
B0-ORACLE-INTENT diagnostic (``a01.evaluation.b0_oracle_intent``) builds it from a supplied gold
interpretation instead. The ranking and output code is shared, so the two execution paths
differ only in where the intent comes from (B0_DIAGNOSTIC_PROTOCOL.md).

All labels are ARTIFICIAL synthetic rubric labels (A01-RUBRIC-1.0); not validated preferences.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from annotated_types import MinLen
from pydantic import Field, StrictBool, StrictInt

from a01.domain.base import FrozenModel, Timestamp

INTENT_VERSION = "A01-B0-INTENT-0.2"
"""0.2 (P3.4, A006 section 3): new UNSUPPORTED issue codes for day references, conditions or
exceptions, negated preferences and unrecognized words; ``ParseIssue.detail``; per-clause
``coverage``; ``ParsedIntent.parser_version``. 0.1 is preserved at P3.3 commit a3b743b."""

Weight = Annotated[StrictInt, Field(ge=1, le=100)]


class ParseStatus(StrEnum):
    """Outcome of parsing. Only INTERPRETED intents are ranked; the others lead to CLARIFY."""

    INTERPRETED = "INTERPRETED"
    AMBIGUOUS = "AMBIGUOUS"
    CONFLICTING = "CONFLICTING"
    UNSUPPORTED = "UNSUPPORTED"


class Postponement(StrEnum):
    """ARTIFICIAL postponement categories (A004/DS-04; A005 NQ-3)."""

    ACCEPTABLE = "POSTPONEMENT_ACCEPTABLE"
    PREFERRED = "POSTPONEMENT_PREFERRED"
    NOT_PREFERRED = "POSTPONEMENT_NOT_PREFERRED"
    UNSPECIFIED = "POSTPONEMENT_UNSPECIFIED"


class IssueCode(StrEnum):
    UNSUPPORTED_STATEMENT = "UNSUPPORTED_STATEMENT"
    UNSUPPORTED_REQUIREMENT = "UNSUPPORTED_REQUIREMENT"
    UNSUPPORTED_RELATION = "UNSUPPORTED_RELATION"
    UNSUPPORTED_TIME = "UNSUPPORTED_TIME"
    AMBIGUOUS_TIME = "AMBIGUOUS_TIME"
    AMBIGUOUS_BOUND = "AMBIGUOUS_BOUND"
    AMBIGUOUS_STRENGTH = "AMBIGUOUS_STRENGTH"
    VAGUE_TEMPORAL_TERM = "VAGUE_TEMPORAL_TERM"
    CONFLICTING_MODALITY = "CONFLICTING_MODALITY"
    CONFLICTING_POSTPONEMENT = "CONFLICTING_POSTPONEMENT"
    CONFLICTING_CRITERIA = "CONFLICTING_CRITERIA"
    # 0.2 (A006 section 3): the clause contains meaning the controlled grammar cannot represent.
    UNSUPPORTED_DAY_REFERENCE = "UNSUPPORTED_DAY_REFERENCE"
    UNSUPPORTED_CONDITION = "UNSUPPORTED_CONDITION"
    NEGATED_PREFERENCE = "NEGATED_PREFERENCE"
    UNRECOGNIZED_WORDS = "UNRECOGNIZED_WORDS"


ISSUE_STATUS: dict[IssueCode, ParseStatus] = {
    IssueCode.UNSUPPORTED_STATEMENT: ParseStatus.UNSUPPORTED,
    IssueCode.UNSUPPORTED_REQUIREMENT: ParseStatus.UNSUPPORTED,
    IssueCode.UNSUPPORTED_RELATION: ParseStatus.UNSUPPORTED,
    IssueCode.UNSUPPORTED_TIME: ParseStatus.UNSUPPORTED,
    IssueCode.AMBIGUOUS_TIME: ParseStatus.AMBIGUOUS,
    IssueCode.AMBIGUOUS_BOUND: ParseStatus.AMBIGUOUS,
    IssueCode.AMBIGUOUS_STRENGTH: ParseStatus.AMBIGUOUS,
    IssueCode.VAGUE_TEMPORAL_TERM: ParseStatus.AMBIGUOUS,
    IssueCode.CONFLICTING_MODALITY: ParseStatus.CONFLICTING,
    IssueCode.CONFLICTING_POSTPONEMENT: ParseStatus.CONFLICTING,
    IssueCode.CONFLICTING_CRITERIA: ParseStatus.CONFLICTING,
    IssueCode.UNSUPPORTED_DAY_REFERENCE: ParseStatus.UNSUPPORTED,
    IssueCode.UNSUPPORTED_CONDITION: ParseStatus.UNSUPPORTED,
    IssueCode.NEGATED_PREFERENCE: ParseStatus.UNSUPPORTED,
    IssueCode.UNRECOGNIZED_WORDS: ParseStatus.UNSUPPORTED,
}


class ParseIssue(FrozenModel):
    code: IssueCode
    clause: str = Field(max_length=2000)
    detail: str | None = Field(default=None, max_length=500)


class HardReturnBefore(FrozenModel):
    """Hard requirement: the trip returns before ``time`` (at or before it if ``inclusive``)."""

    kind: Literal["HARD_RETURN_BEFORE"] = "HARD_RETURN_BEFORE"
    time: Timestamp
    inclusive: StrictBool


class SoftReturnBefore(FrozenModel):
    kind: Literal["SOFT_RETURN_BEFORE"] = "SOFT_RETURN_BEFORE"
    time: Timestamp
    inclusive: StrictBool
    weight: Weight = 1


class SoftDepartNotBefore(FrozenModel):
    kind: Literal["SOFT_DEPART_NOT_BEFORE"] = "SOFT_DEPART_NOT_BEFORE"
    time: Timestamp
    weight: Weight = 1


class SoftLowFuel(FrozenModel):
    kind: Literal["SOFT_LOW_FUEL"] = "SOFT_LOW_FUEL"
    weight: Weight = 1


SoftCriterion = Annotated[
    SoftReturnBefore | SoftDepartNotBefore | SoftLowFuel, Field(discriminator="kind")
]


class IntentInterpretation(FrozenModel):
    """One interpretation: hard requirements are a conjunction; soft criteria are weighted."""

    hard_requirements: tuple[HardReturnBefore, ...] = ()
    soft_criteria: tuple[SoftCriterion, ...] = ()
    postponement: Postponement = Postponement.UNSPECIFIED


class ClauseParse(FrozenModel):
    """Trace of one clause: detected language and the rule that matched (or none)."""

    clause: str = Field(max_length=2000)
    language: Literal["en", "ms", "unknown"]
    rule: str | None
    coverage: Literal["COMPLETE", "PARTIAL", "NONE"] = Field(
        description="COMPLETE: the whole clause was interpreted by a supported rule. PARTIAL: a "
        "topic was recognized but the clause carries an issue (keyword recognition only). NONE: "
        "no rule applies. Only COMPLETE clauses contribute statements (A006 section 3)."
    )


class ParsedIntent(FrozenModel):
    intent_version: Literal["A01-B0-INTENT-0.2"] = "A01-B0-INTENT-0.2"
    source: Literal["B0_PARSER", "ORACLE_INTENT_DIAGNOSTIC"]
    parser_version: str | None = Field(
        default=None, description="Parser version for B0_PARSER intents; null for the diagnostic."
    )
    status: ParseStatus
    interpretations: Annotated[tuple[IntentInterpretation, ...], MinLen(1)]
    override_request: StrictBool = False
    issues: tuple[ParseIssue, ...] = ()
    clauses: tuple[ClauseParse, ...] = ()
