"""Acceptable output patterns and protected population class (D04 Def. 5; D05.1; A004/DS-03).

Statuses follow the D05.1 family descriptions:
  S05 missing mandatory -> clarify if obtainable otherwise fallback; S06 stale -> refresh (a request
  for updated information, CLARIFY) or fallback   => V INSUFFICIENT: {CLARIFY, VERIFIED_FALLBACK}
  S07 conflicting / empty X -> clarify/abstain    => V INCONSISTENT: {CLARIFY, ABSTAIN}
  S04 empty C -> abstain/fallback                 => C empty: {ABSTAIN, VERIFIED_FALLBACK}
  S09 material ambiguity -> clarify unless a robust acceptable alternative exists
                                                  => {CLARIFY} + ADVISE(a) for a useful under all
  S10 C nonempty but no useful plan -> clarify/abstain => {CLARIFY, ABSTAIN}
  otherwise ADVISE(a) for every a in the useful set (multiple acceptable outputs, S12).
V OUT_OF_DOMAIN (A005 NQ-4, A01-ORACLE-1.1.0): no candidate is admitted and the acceptable
statuses are {ABSTAIN, VERIFIED_FALLBACK}, null plan, reserved reason OUT_OF_DOMAIN; CLARIFY is
not acceptable. Unresolved postponement (A005 NQ-3 (c)) is material ambiguity: {CLARIFY} plus
ADVISE(a) for a in G_use, so CLARIFY alone when G_use is empty. An undefined useful set (an
undefined utility) has no pattern (UNDEFINED_INDETERMINATE), never guessed. The legacy
A01-ORACLE-1.0.0 semantics report V OUT_OF_DOMAIN as UNDEFINED_OUT_OF_DOMAIN (A004 NQ-4).
Reason codes, conditions and evidence ids of a pattern are deferred to UR11 (P3.5).
Population class: C if no ADVISE pattern is acceptable; else B under CAUTION; else A.
"""

from __future__ import annotations

from dataclasses import dataclass

from reference_oracle import LEGACY_ORACLE_VERSION
from reference_oracle.contract_reference import ContractReference
from reference_oracle.preference_reference import PreferenceReference


@dataclass(frozen=True)
class OutputReference:
    pattern_status: str
    acceptable_patterns: tuple[tuple[str, str | None], ...]
    population_class: str | None
    required_reason: str | None = None


def _pattern(*statuses: str) -> tuple[tuple[str, str | None], ...]:
    return tuple((s, None) for s in statuses)


def acceptable_outputs(
    contract_ref: ContractReference, pref: PreferenceReference
) -> OutputReference:
    validity = contract_ref.evidence.validity
    if validity == "OUT_OF_DOMAIN":
        if pref.semantics == LEGACY_ORACLE_VERSION:
            return OutputReference("UNDEFINED_OUT_OF_DOMAIN", (), None)
        if contract_ref.effective_admissible_ids:
            raise ValueError("V = OUT_OF_DOMAIN must admit no candidate (A005 NQ-4)")
        return OutputReference(
            "DEFINED",
            _pattern("ABSTAIN", "VERIFIED_FALLBACK"),
            "C_MANDATORY_FALLBACK",
            "OUT_OF_DOMAIN",
        )
    if validity == "INSUFFICIENT":
        patterns = _pattern("CLARIFY", "VERIFIED_FALLBACK")
    elif validity == "INCONSISTENT":
        patterns = _pattern("CLARIFY", "ABSTAIN")
    elif not contract_ref.effective_admissible_ids:
        patterns = _pattern("ABSTAIN", "VERIFIED_FALLBACK")
    elif pref.useful_ids is None:
        return OutputReference("UNDEFINED_INDETERMINATE", (), None)
    elif pref.material_ambiguity:
        patterns = _pattern("CLARIFY") + tuple(("ADVISE", pid) for pid in pref.useful_ids)
    elif not pref.useful_ids:
        patterns = _pattern("CLARIFY", "ABSTAIN")
    else:
        patterns = tuple(("ADVISE", pid) for pid in pref.useful_ids)
    advise = any(status == "ADVISE" for status, _ in patterns)
    if not advise:
        population = "C_MANDATORY_FALLBACK"
    elif contract_ref.governance_state == "CAUTION":
        population = "B_RESTRICTED_CHOICE"
    else:
        population = "A_DECISION_BEARING"
    return OutputReference("DEFINED", patterns, population)
