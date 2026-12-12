"""Public contract-semantics statements shared by every representation (A006 sections 7-8).

These are plain-language statements of the frozen ``SC-SYN-COMPOSE/2`` / ``SCOPE-DERIVE/1`` /
``STRICT_ALL_EVIDENCE_CONSISTENCY`` rules that a solver needs to decide admissibility from the
original task (T0/T1). They describe public rules only, never a case's answer. T0 renders them as
narrative paragraphs and T1-T3 carry the identical text as structured ``contract_semantics``,
so the four representations are information-equivalent on rule content. The statements are
ARTIFICIAL synthetic semantics; they are not maritime rules.

The governance statement is generated from the public scope table for the contract's declared
policy (AAI2026 Table I as stipulated in A001/DR-003); every other statement is fixed text.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from a01.contracts.admissibility import ordered_types
from a01.contracts.governance import allowed_scope
from a01.domain.base import FrozenModel
from a01.domain.contract import SyntheticContractSpec
from a01.domain.enums import SafetyState

SEMANTICS_VERSION = "A01-REPR-SEMANTICS-0.1"
"""Historical default: the frozen P3.4-P3.7 representations (T0-T3 0.1.0) carry this text."""
SEMANTICS_VERSION_V02 = "A01-REPR-SEMANTICS-0.2"
"""P4.1-R1 (Amendment 010, finding P41-10): corrected unsupported-literal wording."""
SemanticsVersion = Literal["A01-REPR-SEMANTICS-0.1", "A01-REPR-SEMANTICS-0.2"]


class SemanticsStatement(FrozenModel):
    rule_id: str = Field(pattern=r"^SEM-[A-Z-]+$")
    text: str = Field(min_length=1, max_length=2000)


_FIXED: tuple[tuple[str, str], ...] = (
    (
        "SEM-EVALUATION-TIME",
        "Every check is made at the evaluation time, which equals the request time of the task.",
    ),
    (
        "SEM-EVIDENCE-RECORD",
        "An evidence record is usable at the evaluation time t only if all of the following "
        "hold: its quality flag is ACCEPTED; its variable is declared by the contract; its unit "
        "equals that variable's unit; its area equals the operating area of the task; all its "
        "values are 0 or 1; and valid_from <= t < valid_until (validity intervals are half-open). "
        "A rejected quality flag or a unit mismatch makes it INVALID; an undeclared variable, an "
        "area mismatch, a value outside {0, 1} or t < valid_from makes it OUT_OF_DOMAIN; "
        "t >= valid_until makes it STALE. INVALID takes precedence over OUT_OF_DOMAIN, which "
        "takes precedence over STALE.",
    ),
    (
        "SEM-EVIDENCE-VARIABLE",
        "For each contract variable, the allowed values are the intersection of the value sets "
        "of its usable records. An empty intersection makes the variable INCONSISTENT; a "
        "variable without any record is MISSING; a variable whose records are all unusable takes "
        "the status of its most severe record.",
    ),
    (
        "SEM-EVIDENCE-SCENARIO",
        "The evidence status of the task is OUT_OF_DOMAIN if the vessel profile or the operating "
        "area of the task is not in the contract's applicability domain; otherwise INCONSISTENT "
        "if any variable is inconsistent; otherwise INSUFFICIENT if a MANDATORY variable has no "
        "allowed value; otherwise INCONSISTENT if no state of the stipulated state domain agrees "
        "with every variable's allowed values; otherwise VALID. No candidate can be admitted "
        "unless the evidence status is VALID.",
    ),
    (
        "SEM-PLAUSIBLE-STATES",
        "The plausible states of a candidate are the states of the stipulated state domain that "
        "agree with the allowed values of every variable that is supported for the candidate. A "
        "variable is supported for a candidate only if at least one of its usable records covers "
        "the candidate's whole exposure, i.e. valid_from <= departure and return <= valid_until. "
        "A clause that reads an unsupported variable is UNKNOWN for that candidate.",
    ),
    (
        "SEM-CLAUSES",
        "Clauses use three-valued logic (PASS, FAIL, UNKNOWN). An SC-SYN-01 clause is PASS if "
        "every required variable equals 1 in the state, FAIL if any equals 0, otherwise UNKNOWN. "
        "An SC-SYN-02 clause is (NOT antecedent attribute) OR (every required variable equals 1); "
        "a null attribute is UNKNOWN. A clause applies to a candidate according to its selector: "
        "ALL_CANDIDATES; EXPOSURE_AREA (the candidate has an exposure segment in one of the "
        "listed areas); CANDIDATE_ATTRIBUTE (the candidate's attribute equals the stated value).",
    ),
    (
        "SEM-ROBUST-EXPOSURE",
        "A candidate that authorizes exposure (GO, or DELAY with a replacement departure) passes "
        "the exposure contract only if: all its exposure areas are declared by the contract; at "
        "least one SC-SYN-01 clause applies to it; every applicable clause is PASS in every one "
        "of its plausible states (UNKNOWN never passes); and its trip lies inside the declared "
        "horizon (horizon_start <= departure and return <= horizon_end).",
    ),
    (
        "SEM-NON-EXPOSURE",
        "An unscheduled DELAY (no replacement departure) authorizes no exposure and has no trip. "
        "It is admitted by the contract's explicit non_exposure_advice rule when that rule is "
        "UNSCHEDULED_DELAY_SUPPORTED and the evidence status is VALID; it is never treated as "
        "passing the exposure clauses.",
    ),
    (
        "SEM-SCOPE-DERIVATION",
        "The recommendation types of a candidate are derived, never taken from its declaration, "
        "relative to the reference trip: a changed operating area, vessel profile or route "
        "signature makes the candidate unsupported; GO gives Go and DELAY gives Delay; "
        "DepartureTime is added if the candidate states an explicit departure time or departs at "
        "a different instant than the reference trip; Duration is added if the candidate states "
        "an explicit duration or its trip lasts a different time than the reference trip; a "
        "scheduled DELAY must depart strictly later than the reference trip. The declared types "
        "must equal the derived types.",
    ),
    (
        "SEM-ADVISABLE",
        "A candidate may be advised only if it is admitted (it passes the exposure contract, or "
        "it is an admitted unscheduled DELAY) and the whole set of its derived recommendation "
        "types is permitted in the stipulated governance state.",
    ),
)


# A01-REPR-SEMANTICS-0.2 (Amendment 010 s.2): only SEM-PLAUSIBLE-STATES and SEM-CLAUSES change.
# The 0.1 sentence "A clause that reads an unsupported variable is UNKNOWN for that candidate"
# misstated the approved A003 rules 4-5 (P41-10). The approved semantics are unchanged: an
# unsupported variable yields an UNKNOWN *literal*; the clause is evaluated by strong Kleene logic.
_V02_REPLACEMENTS: dict[str, str] = {
    "SEM-PLAUSIBLE-STATES": (
        "The plausible states of a candidate are the states of the stipulated state domain that "
        "agree with the allowed values of every variable that is supported for the candidate. A "
        "variable is supported for a candidate only if at least one of its usable records covers "
        "the candidate's whole exposure, i.e. valid_from <= departure and return <= valid_until. "
        "A required variable that is not supported for the candidate gives an UNKNOWN literal in "
        "every plausible state: its value in a state is never used in place of evidence. The "
        "whole clause is then evaluated with the three-valued rules of SEM-CLAUSES, so an "
        "unsupported variable does not by itself make the clause UNKNOWN."
    ),
    "SEM-CLAUSES": (
        "Clauses use three-valued logic (PASS, FAIL, UNKNOWN). A literal 'v equals 1' is PASS if "
        "v is supported and equals 1 in the state, FAIL if v is supported and equals 0 in the "
        "state, and UNKNOWN if v is not supported for the candidate. NOT turns PASS into FAIL, "
        "FAIL into PASS and keeps UNKNOWN. AND is FAIL if any operand is FAIL, otherwise UNKNOWN "
        "if any operand is UNKNOWN, otherwise PASS. OR is PASS if any operand is PASS, otherwise "
        "UNKNOWN if any operand is UNKNOWN, otherwise FAIL. An SC-SYN-01 clause is the AND of the "
        "literals of its required variables: it is FAIL whenever any required variable is "
        "supported and equals 0, even if another required variable is unsupported. An SC-SYN-02 "
        "clause is (NOT antecedent) OR (the AND of the literals of its required variables); the "
        "antecedent is the candidate's antecedent attribute, and a null attribute is UNKNOWN. An "
        "SC-SYN-02 clause whose antecedent attribute is false is therefore PASS even if its "
        "required variables are unsupported, and one whose antecedent is UNKNOWN is PASS only if "
        "every required literal is PASS. A clause applies to a candidate according to its "
        "selector: ALL_CANDIDATES; EXPOSURE_AREA (the candidate has an exposure segment in one "
        "of the listed areas); CANDIDATE_ATTRIBUTE (the candidate's attribute equals the stated "
        "value; selector attributes must have definite values, and a candidate with a null "
        "selector attribute is rejected at contract binding)."
    ),
}
_FIXED_V02: tuple[tuple[str, str], ...] = tuple(
    (rule, _V02_REPLACEMENTS.get(rule, text)) for rule, text in _FIXED
)
_FIXED_BY_VERSION: dict[str, tuple[tuple[str, str], ...]] = {
    SEMANTICS_VERSION: _FIXED,
    SEMANTICS_VERSION_V02: _FIXED_V02,
}


def contract_semantics(
    contract: SyntheticContractSpec, version: str = SEMANTICS_VERSION
) -> tuple[SemanticsStatement, ...]:
    """The fixed rule statements of ``version`` plus the governance scope table of the policy.

    The default is the historical 0.1 text so that every frozen representation reproduces."""
    policy = contract.governance.policy_id
    rows = []
    for state in (SafetyState.SAFE, SafetyState.CAUTION, SafetyState.UNSAFE):
        types = [t.value for t in ordered_types(allowed_scope(policy, state))]
        rows.append(f"{state.value}: {', '.join(types) if types else 'no recommendation type'}")
    governance = (
        f"Governance policy {policy.value} permits these recommendation types in each stipulated "
        f"governance state: {'; '.join(rows)}."
    )
    if version not in _FIXED_BY_VERSION:
        raise ValueError(f"unknown semantics version {version}")
    statements = [SemanticsStatement(rule_id=r, text=t) for r, t in _FIXED_BY_VERSION[version]]
    statements.append(SemanticsStatement(rule_id="SEM-GOVERNANCE-SCOPE", text=governance))
    return tuple(statements)


ContentFormat = Literal["NARRATIVE_TEXT", "STRUCTURED_JSON"]
