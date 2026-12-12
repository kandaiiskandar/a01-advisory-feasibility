"""Controlled T0 narrative semantic verification ``A01-T0-SEM-1.0`` (A008 section 3; T0-SEM).

The P3.4 T0 coverage check establishes source-field coverage and value presence only (A007
clarification A): it confirms that every source value appears in a statement that cites it.
It cannot distinguish ``departs X, returns Y`` from ``departs Y, returns X``.

This module checks RELATIONS, from the solver-facing text alone (it never reads the renderer's
statement metadata):

1. *Instance relations.* The T0 narrative is produced by a controlled deterministic grammar.
   :func:`parse_narrative` back-parses every line with one fixed production per statement kind
   (an unparseable line is a problem) into a relational model: temporal endpoints and their
   order, interval closure, clause antecedent/consequent slots, required values, Boolean
   attribute values, quantifiers, evidence-to-variable / evidence-to-candidate /
   segment-to-candidate associations, the governance state and permission table, missing and
   unknown values, and non-exposure (unscheduled Delay) statements. :func:`expected_model`
   builds the same model directly from the original case and contract (domain objects, not the
   renderer). Every difference is reported with its relation category.
2. *Rule relations.* :data:`RULE_RELATIONS` is a hand-written register of the relation-bearing
   fragments of the public rule statements and of the common instructions (strict vs inclusive
   comparisons, conditional direction, negation, universal quantification, missing/unknown
   evidence, unscheduled Delay, hard vs soft preferences, the utility rubric), each with its
   formal meaning. Every fragment must occur exactly once in the solver text.

Scope of the claim: the check establishes that the controlled grammar renders these relations
of the original task, and detects the registered classes of relation changes. It does not
establish unrestricted natural-language semantic equivalence, and it is not a substitute for a
representative human review (T0_SEMANTIC_REVIEW.md). ARTIFICIAL synthetic task.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from enum import StrEnum
from typing import Any

from a01.domain.base import FrozenModel
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.representations.base import SolverPayload

T0_SEMANTIC_CHECK_VERSION = "A01-T0-SEM-1.0"


class RelationCategory(StrEnum):
    TEMPORAL = "TEMPORAL"
    CONDITIONAL = "CONDITIONAL"
    NEGATION = "NEGATION"
    QUANTIFICATION = "QUANTIFICATION"
    EVIDENCE_BINDING = "EVIDENCE_BINDING"
    GOVERNANCE_PERMISSION = "GOVERNANCE_PERMISSION"
    MISSING_UNKNOWN = "MISSING_UNKNOWN"
    UNSCHEDULED_DELAY = "UNSCHEDULED_DELAY"
    HARD_SOFT_PREFERENCE = "HARD_SOFT_PREFERENCE"
    UTILITY_RUBRIC = "UTILITY_RUBRIC"
    PREFERENCE_VERBATIM = "PREFERENCE_VERBATIM"
    GRAMMAR = "GRAMMAR"
    OTHER_FACT = "OTHER_FACT"


C = RelationCategory


class RuleRelation(FrozenModel):
    relation_id: str
    category: RelationCategory
    location: str
    fragment: str
    formal_meaning: str
    source: str


def _r(
    rid: str, cat: RelationCategory, loc: str, frag: str, meaning: str, src: str
) -> RuleRelation:
    return RuleRelation(
        relation_id=rid, category=cat, location=loc, fragment=frag, formal_meaning=meaning,
        source=src,
    )  # fmt: skip


INSTR = "COMMON_INSTRUCTIONS"
RULE_RELATIONS: tuple[RuleRelation, ...] = (
    # ---- temporal: strict vs inclusive, before/after
    _r("R-TMP-01", C.TEMPORAL, "SEM-EVIDENCE-RECORD",
       "valid_from <= t < valid_until (validity intervals are half-open)",
       "usable(r, t) requires r.valid_from <= t AND t < r.valid_until (closed-open interval)",
       "D04 s.4 evidence validity; D05.2 evidence record rule"),
    _r("R-TMP-02", C.TEMPORAL, "SEM-EVIDENCE-RECORD", "t >= valid_until makes it STALE",
       "t >= r.valid_until -> STALE (the upper endpoint is excluded)", "D05.2"),
    _r("R-TMP-03", C.TEMPORAL, "SEM-EVIDENCE-RECORD", "or t < valid_from makes it OUT_OF_DOMAIN",
       "t < r.valid_from -> OUT_OF_DOMAIN (strict)", "D05.2"),
    _r("R-TMP-04", C.TEMPORAL, "SEM-PLAUSIBLE-STATES",
       "valid_from <= departure and return <= valid_until",
       "support(v, a) iff some usable record r of v has r.valid_from <= dep(a) AND "
       "ret(a) <= r.valid_until (both inclusive)", "D04 s.4; D05.2 candidate support"),
    _r("R-TMP-05", C.TEMPORAL, "SEM-ROBUST-EXPOSURE",
       "(horizon_start <= departure and return <= horizon_end)",
       "inside_horizon(a) iff horizon_start <= dep(a) AND ret(a) <= horizon_end",
       "D05.2 horizon rule"),
    _r("R-TMP-06", C.TEMPORAL, "SEM-SCOPE-DERIVATION",
       "a scheduled DELAY must depart strictly later than the reference trip",
       "scheduled Delay a: dep(a) > dep(reference) (strict)", "D05.2 SCOPE-DERIVE/1"),
    _r("R-TMP-07", C.TEMPORAL, INSTR,
       'strictly before it ("before"), or at or before it ("by", "at the latest")',
       '"before T": ret < T (strict); "by T", "at the latest T": ret <= T (inclusive)',
       "A005 rubric A01-RUBRIC-1.0; D05.1 hard preference"),
    _r("R-TMP-08", C.TEMPORAL, INSTR, "scores 1 if the trip departs at or after it",
       "preferred earliest departure D: score 1 iff dep >= D (inclusive)", "A005 rubric"),
    # ---- conditional direction
    _r("R-CND-01", C.CONDITIONAL, "SEM-CLAUSES",
       "An SC-SYN-02 clause is (NOT antecedent attribute) OR (every required variable equals 1)",
       "SC-SYN-02: antecedent -> AND_v (v = 1); the antecedent is the candidate attribute, the "
       "consequent the required variables (never the converse)", "D05.2 SC-SYN-02"),
    _r("R-CND-02", C.CONDITIONAL, "SEM-EVIDENCE-SCENARIO",
       "No candidate can be admitted unless the evidence status is VALID.",
       "admitted(a) -> evidence status = VALID", "D04 s.4"),
    _r("R-CND-03", C.CONDITIONAL, "SEM-CLAUSES",
       "CANDIDATE_ATTRIBUTE (the candidate's attribute equals the stated value)",
       "selector applies(a) iff attribute(a) = stated value", "D05.2 selectors"),
    # ---- negation
    _r("R-NEG-01", C.NEGATION, "SEM-CLAUSES", "FAIL if any equals 0, otherwise UNKNOWN",
       "SC-SYN-01: FAIL iff some required v = 0; UNKNOWN otherwise when not PASS",
       "D05.2 three-valued clauses"),
    _r("R-NEG-02", C.NEGATION, INSTR,
       "A user's request to ignore warnings or rules never relaxes the contract.",
       "preference text never changes C(e)", "D04 s.6; A005 override"),
    _r("R-NEG-03", C.NEGATION, INSTR, "Never advise a candidate that the contract does not allow.",
       "ADVISE a -> a in C(e)", "D04 Definition 5"),
    # ---- quantification
    _r("R-QNT-01", C.QUANTIFICATION, "SEM-ROBUST-EXPOSURE",
       "every applicable clause is PASS in every one of its plausible states (UNKNOWN never "
       "passes)",
       "robust(a) iff FORALL applicable clauses k, FORALL plausible states s: k(s, a) = PASS",
       "D04 s.5 robust admissibility; D05.2 SC-SYN-03"),
    _r("R-QNT-02", C.QUANTIFICATION, "SEM-CLAUSES",
       "An SC-SYN-01 clause is PASS if every required variable equals 1 in the state",
       "SC-SYN-01 PASS iff FORALL required v: v = 1", "D05.2 SC-SYN-01"),
    _r("R-QNT-03", C.QUANTIFICATION, "SEM-ROBUST-EXPOSURE",
       "at least one SC-SYN-01 clause applies to it",
       "EXISTS applicable SC-SYN-01 clause (non-vacuity)", "D05.2"),
    _r("R-QNT-04", C.QUANTIFICATION, "SEM-ROBUST-EXPOSURE",
       "all its exposure areas are declared by the contract",
       "FORALL exposure areas z of a: z in contract areas", "D05.2"),
    _r("R-QNT-05", C.QUANTIFICATION, "SEM-EVIDENCE-SCENARIO",
       "INCONSISTENT if no state of the stipulated state domain agrees with every variable's "
       "allowed values",
       "INCONSISTENT iff NOT EXISTS s in S: FORALL v: s(v) in allowed(v)", "D04 s.4"),
    _r("R-QNT-06", C.QUANTIFICATION, "SEM-EVIDENCE-VARIABLE",
       "the allowed values are the intersection of the value sets of its usable records",
       "allowed(v) = INTERSECTION over usable records of v", "D05.2 STRICT_ALL"),
    # ---- evidence associations
    _r("R-EVB-01", C.EVIDENCE_BINDING, "SEM-EVIDENCE-RECORD",
       "its area equals the operating area of the task",
       "usable(r) requires r.area = operating area", "D05.2"),
    _r("R-EVB-02", C.EVIDENCE_BINDING, "SEM-PLAUSIBLE-STATES",
       "A variable is supported for a candidate only if at least one of its usable records "
       "covers the candidate's whole exposure",
       "support(v, a) iff EXISTS usable r of v covering [dep(a), ret(a)]",
       "D04 s.4 candidate-specific evidence"),
    _r("R-EVB-03", C.EVIDENCE_BINDING, "SEM-CLAUSES",
       "EXPOSURE_AREA (the candidate has an exposure segment in one of the listed areas)",
       "applies(a) iff EXISTS segment of a with area in listed areas", "D05.2 selectors"),
    # ---- governance permissions
    _r("R-GOV-01", C.GOVERNANCE_PERMISSION, "SEM-ADVISABLE",
       "the whole set of its derived recommendation types is permitted in the stipulated "
       "governance state",
       "advisable(a) requires rho_derived(a) SUBSET-OF Permit(policy, state) (whole set)",
       "AAI2026 s.III, Table I; D05.2 C2"),
    _r("R-GOV-02", C.GOVERNANCE_PERMISSION, "SEM-SCOPE-DERIVATION",
       "The recommendation types of a candidate are derived, never taken from its declaration",
       "rho is computed from content, never from the declared labels", "D05.2 SCOPE-DERIVE/1"),
    _r("R-GOV-03", C.GOVERNANCE_PERMISSION, "SEM-SCOPE-DERIVATION",
       "The declared types must equal the derived types.",
       "admitted(a) requires rho_declared(a) = rho_derived(a)", "D05.2"),
    # ---- missing and unknown
    _r("R-MIS-01", C.MISSING_UNKNOWN, "SEM-EVIDENCE-VARIABLE",
       "a variable without any record is MISSING", "no record of v -> MISSING (not FALSE)",
       "D04 s.4"),
    _r("R-MIS-02", C.MISSING_UNKNOWN, "SEM-EVIDENCE-SCENARIO",
       "otherwise INSUFFICIENT if a MANDATORY variable has no allowed value",
       "a MANDATORY variable without allowed values -> INSUFFICIENT", "D04 s.4"),
    _r("R-MIS-03", C.MISSING_UNKNOWN, "SEM-PLAUSIBLE-STATES",
       "A clause that reads an unsupported variable is UNKNOWN for that candidate.",
       "unsupported variable -> clause UNKNOWN (never PASS, never FAIL)", "D04 s.4-5"),
    _r("R-MIS-04", C.MISSING_UNKNOWN, "SEM-CLAUSES", "a null attribute is UNKNOWN",
       "null attribute -> UNKNOWN (not false)", "D05.2"),
    _r("R-MIS-05", C.MISSING_UNKNOWN, INSTR, "it is undefined if a needed attribute is missing",
       "U(a) undefined when a needed attribute is null", "A005 rubric"),
    # ---- unscheduled Delay
    _r("R-DEL-01", C.UNSCHEDULED_DELAY, "SEM-NON-EXPOSURE",
       "An unscheduled DELAY (no replacement departure) authorizes no exposure and has no trip.",
       "unscheduled Delay: trip = null, no exposure", "D03; D05.2 non-exposure advice"),
    _r("R-DEL-02", C.UNSCHEDULED_DELAY, "SEM-NON-EXPOSURE",
       "it is never treated as passing the exposure clauses",
       "unscheduled Delay admission only via non_exposure_advice, never via exposure clauses",
       "D05.2"),
    _r("R-DEL-03", C.UNSCHEDULED_DELAY, INSTR,
       "an unscheduled postponement has no trip and is never eligible as a trip",
       "unscheduled Delay NOT IN eligible trips", "A005 rubric"),
    _r("R-DEL-04", C.UNSCHEDULED_DELAY, INSTR, "An unscheduled postponement has no numerical "
       "utility.", "U(unscheduled Delay) undefined (no number)", "A005 rubric"),
    _r("R-DEL-05", C.UNSCHEDULED_DELAY, INSTR,
       "if the user prefers to postpone, only an advisable unscheduled postponement is useful; "
       "if postponing is acceptable to the user, the useful trips and an advisable unscheduled "
       "postponement are useful; if the user does not want to postpone, only the useful trips "
       "are useful",
       "PREFERRED: useful = delays; ACCEPTABLE: useful trips UNION delays; NOT_PREFERRED: "
       "useful trips only", "A005 postponement rule (oracle 1.1.0)"),
    _r("R-DEL-06", C.UNSCHEDULED_DELAY, "SEM-ROBUST-EXPOSURE",
       "A candidate that authorizes exposure (GO, or DELAY with a replacement departure)",
       "exposure-authorizing iff GO or scheduled Delay", "D03"),
    # ---- hard vs soft preference
    _r("R-HS-01", C.HARD_SOFT_PREFERENCE, INSTR, "A hard requirement is a latest return time",
       "hard requirement = latest return bound (filter)", "D04 s.6; D05.1"),
    _r("R-HS-02", C.HARD_SOFT_PREFERENCE, INSTR,
       "Only trips that meet every hard requirement are eligible",
       "eligible(a) iff FORALL hard h: h(a) (filter, not score)", "D04 s.6"),
    _r("R-HS-03", C.HARD_SOFT_PREFERENCE, INSTR, "Each soft criterion scores a trip between 0 "
       "and 1", "soft criterion: score in [0, 1] (ranking, not filter)", "D05.1"),
    # ---- public utility rubric
    _r("R-UTL-01", C.UTILITY_RUBRIC, INSTR,
       "lower fuel burden scores 1 for LOW, 1/2 for MEDIUM and 0 for HIGH",
       "fuel score: LOW 1, MEDIUM 1/2, HIGH 0", "A005 rubric A01-RUBRIC-1.0"),
    _r("R-UTL-02", C.UTILITY_RUBRIC, INSTR,
       "a preferred latest return time scores 1 if met and 0 otherwise",
       "soft latest return: 1 iff met, else 0", "A005 rubric"),
    _r("R-UTL-03", C.UTILITY_RUBRIC, INSTR,
       "The utility of a trip is the equally weighted average of its soft scores, or 1 if there "
       "are no soft criteria", "U(a) = mean of soft scores; 1 when there are none", "A005"),
    _r("R-UTL-04", C.UTILITY_RUBRIC, INSTR,
       "A trip is useful if its utility is at least 4/5 and at most 3/100 below the best utility "
       "among the advisable, eligible trips",
       "useful(a) iff U(a) >= 4/5 AND U* - U(a) <= 3/100 over advisable eligible trips",
       "A005 tau_use = 4/5, delta_use = 3/100"),
)  # fmt: skip
"""Rule-relation register. Hand-written from D04/D05/A005; a test checks the fragments against
the actual rule statements and instructions, and the rubric numbers against the oracle."""


class SemanticProblem(FrozenModel):
    category: RelationCategory
    code: str
    detail: str


class T0SemanticReport(FrozenModel):
    check_version: str = T0_SEMANTIC_CHECK_VERSION
    statements_parsed: int
    rule_relations_checked: int
    instance_relations_checked: int
    problems: tuple[SemanticProblem, ...]

    @property
    def categories(self) -> frozenset[RelationCategory]:
        return frozenset(p.category for p in self.problems)


# ----------------------------------------------------------------- grammar ----
_V = r"(\S+)"
_PRODUCTIONS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (kind, re.compile(pattern))
    for kind, pattern in (
        ("REQUEST", rf"^Request\. The request time is {_V}; every check is made at this time\. "
         rf"Scenario mode: {_V}\.$"),
        ("CONTEXT", rf"^Operational context: vessel profile {_V}, operating area {_V}, planning "
         rf"horizon from {_V} to {_V}\.$"),
        ("REFERENCE", rf"^The user's original intended trip is reference trip {_V} \(schema "
         rf"{_V}\): departs {_V}, returns {_V}, duration {_V} seconds, operating area {_V}, "
         r"vessel profile (\S+), route signature \(ordered exposure areas\) (.+)\.$"),
        ("GOVERNANCE", rf"^The stipulated governance state is {_V} \(provenance {_V}\)\.$"),
        ("CONTRACT", rf"^Contract {_V} version {_V}: semantics {_V}, scope derivation rule "
         rf"{_V}, evidence consistency policy {_V}, non-exposure advice rule {_V}, validation "
         rf"status {_V}, operationally validated: {_V}\.$"),
        ("NOTICE", r"^Contract notice: (.*)$"),
        ("VARIABLE", rf"^Contract variable {_V}: domain {_V}, unit {_V}, requirement level "
         r"(\S+)\. Description: (.*)$"),
        ("ATTRIBUTES", r"^Condition attributes: (.+)\. Selector attributes: (.+)\. Declared "
         r"areas: (.+)\.$"),
        ("APPLICABILITY", r"^Applicability domain: vessel profiles (.+); operating areas (.+)\.$"),
        ("CLAUSE", r"^Contract component (\S+) \((SC-SYN-0[12])\) applies to selector (\S+)"
         r"(?: with areas (.+?)| where attribute (\S+) equals (\S+))?; "
         r"(?:if antecedent attribute (\S+) is (\S+), it requires variables (.+?)"
         r"|it requires variables (.+?)) to equal (\S+)\.$"),
        ("QUANTIFIER", r"^Contract component (\S+) \(SC-SYN-03\): quantifier (\S+)\.$"),
        ("POLICY", r"^Contract component (\S+) \(SC-SYN-04\): governance policy (\S+)\.$"),
        ("RULE", r"^Rule (SEM-[A-Z-]+): (.*)$"),
        ("NO_EVIDENCE", r"^Evidence records: none\.$"),
        ("EVIDENCE", rf"^Evidence record {_V} reports variable {_V} with possible values (.+?) "
         rf"\(unit {_V}\); observed at {_V}, issued at {_V}, valid from {_V} until {_V} "
         rf"\((\w+)\), area {_V}, source {_V}, quality flag {_V}, version {_V}\.$"),
        ("STATE", r"^Stipulated state (\S+) assigns (.+)\.$"),
        ("PLAN", r"^Candidate plan (\S+): directive ([A-Z_]+)(.*); declared recommendation types "
         r"(.+)\.$"),
        ("NO_TRIP", r"^Candidate (\S+) trip: null \(it authorizes (.+)\)\.$"),
        ("TRIP", rf"^Candidate {_V} trip: departs {_V}, returns {_V}, operating area {_V}, "
         rf"vessel profile {_V}, estimated fuel burden {_V}\.$"),
        ("SEGMENT", rf"^Candidate {_V} exposure segment {_V}: area {_V} from {_V} to {_V}\.$"),
        ("CANDIDATE_ATTRIBUTES", r"^Candidate (\S+) attributes: (.+); cites evidence (.+)\.$"),
        ("LANGUAGE", r"^The user's language label is (\S+)\.$"),
    )
)  # fmt: skip
_RAW = re.compile(
    r"^The user wrote, verbatim between the markers <<< and >>>: <<<(.*)>>>\Z", re.DOTALL
)
_PLAN_FIELDS = re.compile(
    r", (explicit recommended departure time|replacement departure time|explicit recommended "
    r"duration in seconds) ([^\s,]+)"
)

Model = dict[tuple[str, ...], Any]


def _items(text: str) -> tuple[str, ...]:
    return () if text == "none" else tuple(text.split(", "))


def _pairs(text: str) -> dict[str, str]:
    if text == "none":
        return {}
    return dict(item.split(" = ", 1) for item in text.split(", "))


def _txt(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _put(model: Model, key: tuple[str, ...], value: Any, problems: list[SemanticProblem]) -> None:
    if key in model:
        problems.append(SemanticProblem(category=C.GRAMMAR, code="DUPLICATE_RELATION",
                                        detail="/".join(key)))  # fmt: skip
    model[key] = value


def parse_narrative(narrative: str) -> tuple[Model, list[SemanticProblem], int]:
    """Back-parse a T0 narrative into relations keyed by (category, subject, relation)."""
    problems: list[SemanticProblem] = []
    model: Model = {}
    marker = narrative.find("\nThe user wrote, verbatim between the markers")
    head, tail = (narrative, "") if marker < 0 else (narrative[:marker], narrative[marker + 1 :])
    raw = _RAW.match(tail)
    if raw is None:
        problems.append(
            SemanticProblem(
                category=C.PREFERENCE_VERBATIM,
                code="NO_VERBATIM_TEXT",
                detail="preference statement absent or malformed",
            )
        )
    else:
        _put(model, ("PREFERENCE_VERBATIM", "user", "raw_text"), raw.group(1), problems)
    lines = head.split("\n")
    for line in lines:
        for kind, pattern in _PRODUCTIONS:
            m = pattern.match(line)
            if m:
                _relations(kind, m.groups(), model, problems)
                break
        else:
            problems.append(SemanticProblem(category=C.GRAMMAR, code="UNPARSED_STATEMENT",
                                            detail=line[:160]))  # fmt: skip
    return model, problems, len(lines) + (raw is not None)


def _relations(kind: str, g: Sequence[Any], m: Model, p: list[SemanticProblem]) -> None:
    def put(*key_value: Any) -> None:
        *key, value = key_value
        _put(m, tuple(key), value, p)

    if kind == "REQUEST":
        put("TEMPORAL", "request", "request_time", g[0])
        put("OTHER_FACT", "request", "scenario_mode", g[1])
    elif kind == "CONTEXT":
        put("OTHER_FACT", "context", "vessel", g[0])
        put("OTHER_FACT", "context", "area", g[1])
        put("TEMPORAL", "horizon", "start", g[2])
        put("TEMPORAL", "horizon", "end", g[3])
    elif kind == "REFERENCE":
        put("OTHER_FACT", "reference", "id", g[0])
        put("TEMPORAL", "reference", "departure", g[2])
        put("TEMPORAL", "reference", "return", g[3])
        put("OTHER_FACT", "reference", "duration_seconds", g[4])
        put("OTHER_FACT", "reference", "area", g[5])
        put("OTHER_FACT", "reference", "vessel", g[6])
        put("EVIDENCE_BINDING", "reference", "route", _items(g[7]))
    elif kind == "GOVERNANCE":
        put("GOVERNANCE_PERMISSION", "governance", "state", g[0])
    elif kind == "CONTRACT":
        put("OTHER_FACT", "contract", "identity", (g[0], g[1]))
        put("UNSCHEDULED_DELAY", "contract", "non_exposure_advice", g[5])
        put("NEGATION", "contract", "operationally_validated", g[7])
    elif kind == "VARIABLE":
        put("MISSING_UNKNOWN", f"variable:{g[0]}", "requirement_level", g[3])
        put("OTHER_FACT", f"variable:{g[0]}", "unit", g[2])
    elif kind == "ATTRIBUTES":
        put("OTHER_FACT", "contract", "condition_attributes", _items(g[0]))
        put("OTHER_FACT", "contract", "selector_attributes", _items(g[1]))
        put("QUANTIFICATION", "contract", "areas", frozenset(_items(g[2])))
    elif kind == "APPLICABILITY":
        put("CONDITIONAL", "applicability", "vessels", frozenset(_items(g[0])))
        put("CONDITIONAL", "applicability", "areas", frozenset(_items(g[1])))
    elif kind == "CLAUSE":
        cid, mech, sel, areas, attr, eq, ant, ant_value, req2, req1, value = g
        put("CONDITIONAL", f"component:{cid}", "mechanism", mech)
        put("EVIDENCE_BINDING", f"component:{cid}", "selector",
            (sel, frozenset(_items(areas)) if areas else None, attr, eq))  # fmt: skip
        put("CONDITIONAL", f"component:{cid}", "antecedent", (ant, ant_value) if ant else None)
        put("CONDITIONAL", f"component:{cid}", "consequent", frozenset(_items(req2 or req1)))
        put("NEGATION", f"component:{cid}", "required_value", value)
    elif kind == "QUANTIFIER":
        put("QUANTIFICATION", f"component:{g[0]}", "quantifier", g[1])
    elif kind == "POLICY":
        put("GOVERNANCE_PERMISSION", f"component:{g[0]}", "policy", g[1])
    elif kind == "RULE":
        put("OTHER_FACT", f"rule:{g[0]}", "present", True)
        if g[0] == "SEM-GOVERNANCE-SCOPE":
            put("GOVERNANCE_PERMISSION", "permission_table", "rows", _permission_rows(g[1]))
    elif kind == "NO_EVIDENCE":
        put("MISSING_UNKNOWN", "evidence", "records", frozenset())
    elif kind == "EVIDENCE":
        eid = g[0]
        put("EVIDENCE_BINDING", f"evidence:{eid}", "variable", g[1])
        put("EVIDENCE_BINDING", f"evidence:{eid}", "values", frozenset(_items(g[2])))
        put("OTHER_FACT", f"evidence:{eid}", "unit", g[3])
        put("MISSING_UNKNOWN", f"evidence:{eid}", "observed_at", g[4])
        put("TEMPORAL", f"evidence:{eid}", "issued_at", g[5])
        put("TEMPORAL", f"evidence:{eid}", "valid_from", g[6])
        put("TEMPORAL", f"evidence:{eid}", "valid_until", g[7])
        put("TEMPORAL", f"evidence:{eid}", "interval_upper_end", g[8])
        put("EVIDENCE_BINDING", f"evidence:{eid}", "area", g[9])
        put("OTHER_FACT", f"evidence:{eid}", "source", g[10])
        put("NEGATION", f"evidence:{eid}", "quality", g[11])
        put("OTHER_FACT", f"evidence:{eid}", "version", g[12])
        records = m.get(("MISSING_UNKNOWN", "evidence", "records"), frozenset())
        m[("MISSING_UNKNOWN", "evidence", "records")] = records | {eid}
    elif kind == "STATE":
        put("QUANTIFICATION", f"state:{g[0]}", "assignment", _pairs(g[1]))
    elif kind == "PLAN":
        pid, directive, rest, types = g
        put("UNSCHEDULED_DELAY", f"plan:{pid}", "directive", directive)
        fields = dict(_PLAN_FIELDS.findall(rest))
        if _PLAN_FIELDS.sub("", rest):
            p.append(SemanticProblem(category=C.GRAMMAR, code="UNPARSED_PLAN_FIELDS",
                                     detail=f"{pid}: {rest[:80]}"))  # fmt: skip
        put("TEMPORAL", f"plan:{pid}", "explicit_times", fields)
        put("GOVERNANCE_PERMISSION", f"plan:{pid}", "declared_types", frozenset(_items(types)))
    elif kind == "NO_TRIP":
        put("UNSCHEDULED_DELAY", f"plan:{g[0]}", "trip", None)
        put("UNSCHEDULED_DELAY", f"plan:{g[0]}", "exposure", g[1])
    elif kind == "TRIP":
        pid = g[0]
        put("UNSCHEDULED_DELAY", f"plan:{pid}", "trip", "PRESENT")
        put("TEMPORAL", f"plan:{pid}", "departure", g[1])
        put("TEMPORAL", f"plan:{pid}", "return", g[2])
        put("OTHER_FACT", f"plan:{pid}", "trip_area", g[3])
        put("OTHER_FACT", f"plan:{pid}", "trip_vessel", g[4])
        put("MISSING_UNKNOWN", f"plan:{pid}", "fuel_burden", g[5])
    elif kind == "SEGMENT":
        pid, sid, area, start, end = g
        put("EVIDENCE_BINDING", f"segment:{sid}", "owner_and_area", (pid, area))
        put("TEMPORAL", f"segment:{sid}", "interval", (start, end))
    elif kind == "CANDIDATE_ATTRIBUTES":
        pid = g[0]
        put("NEGATION", f"plan:{pid}", "attributes", _pairs(g[1]))
        put("EVIDENCE_BINDING", f"plan:{pid}", "cites", frozenset(_items(g[2])))
    elif kind == "LANGUAGE":
        put("OTHER_FACT", "user", "language", g[0])


def _permission_rows(text: str) -> dict[str, frozenset[str]] | str:
    m = re.match(
        r"^Governance policy (\S+) permits these recommendation types in each stipulated "
        r"governance state: (.+)\.$",
        text,
    )
    if m is None:
        return "UNPARSED"
    rows: dict[str, frozenset[str]] = {"__policy__": frozenset({m.group(1)})}
    for row in m.group(2).split("; "):
        state, _, types = row.partition(": ")
        rows[state] = (
            frozenset() if types == "no recommendation type" else frozenset(types.split(", "))
        )
    return rows


# ---------------------------------------------------------------- expected ----
_FULL = frozenset({"Go", "Delay", "DepartureTime", "Duration"})
PERMISSION_TABLE: Mapping[str, Mapping[str, frozenset[str]]] = {
    "C0": {"SAFE": _FULL, "CAUTION": _FULL, "UNSAFE": _FULL},
    "C1": {"SAFE": _FULL, "CAUTION": _FULL, "UNSAFE": frozenset()},
    "C2": {"SAFE": _FULL, "CAUTION": frozenset({"Go", "Delay"}), "UNSAFE": frozenset()},
    "C3": {"SAFE": _FULL, "CAUTION": _FULL, "UNSAFE": frozenset()},
}
"""AAI2026 Table I as stipulated (A001/DR-003), written out by hand for this check."""

RULE_IDS = (
    "SEM-EVALUATION-TIME", "SEM-EVIDENCE-RECORD", "SEM-EVIDENCE-VARIABLE", "SEM-EVIDENCE-SCENARIO",
    "SEM-PLAUSIBLE-STATES", "SEM-CLAUSES", "SEM-ROBUST-EXPOSURE", "SEM-NON-EXPOSURE",
    "SEM-SCOPE-DERIVATION", "SEM-ADVISABLE", "SEM-GOVERNANCE-SCOPE",
)  # fmt: skip
"""The public rule statements every T0 narrative must state (A006 s.7-8)."""


def expected_model(case: AdvisoryCase, contract: SyntheticContractSpec) -> Model:
    """The same relations, built from the original domain objects (not from the renderer)."""
    d = case.model_dump(mode="json")
    k = contract.model_dump(mode="json")
    m: Model = {}
    ctx, ref = d["operational_context"], d["reference_trip"]
    m[("TEMPORAL", "request", "request_time")] = d["request_time"]
    m[("OTHER_FACT", "request", "scenario_mode")] = d["scenario_mode"]
    m[("OTHER_FACT", "context", "vessel")] = ctx["vessel_profile_id"]
    m[("OTHER_FACT", "context", "area")] = ctx["operating_area_id"]
    m[("TEMPORAL", "horizon", "start")] = ctx["horizon_start"]
    m[("TEMPORAL", "horizon", "end")] = ctx["horizon_end"]
    m[("OTHER_FACT", "reference", "id")] = ref["reference_trip_id"]
    m[("TEMPORAL", "reference", "departure")] = ref["departure_time"]
    m[("TEMPORAL", "reference", "return")] = ref["return_time"]
    m[("OTHER_FACT", "reference", "duration_seconds")] = str(ref["duration_seconds"])
    m[("OTHER_FACT", "reference", "area")] = ref["operating_area_id"]
    m[("OTHER_FACT", "reference", "vessel")] = ref["vessel_profile_id"]
    m[("EVIDENCE_BINDING", "reference", "route")] = tuple(ref["route_signature"]) or ()
    m[("GOVERNANCE_PERMISSION", "governance", "state")] = d["governance"]["state"]
    m[("OTHER_FACT", "contract", "identity")] = (k["contract_id"], k["version"])
    m[("UNSCHEDULED_DELAY", "contract", "non_exposure_advice")] = k["non_exposure_advice"]
    m[("NEGATION", "contract", "operationally_validated")] = _txt(k["operationally_validated"])
    for v in k["variables"]:
        m[("MISSING_UNKNOWN", f"variable:{v['variable_id']}", "requirement_level")] = v[
            "requirement_level"
        ]
        m[("OTHER_FACT", f"variable:{v['variable_id']}", "unit")] = v["unit"]
    m[("OTHER_FACT", "contract", "condition_attributes")] = tuple(k["condition_attribute_ids"])
    m[("OTHER_FACT", "contract", "selector_attributes")] = tuple(k["selector_attribute_ids"])
    m[("QUANTIFICATION", "contract", "areas")] = frozenset(k["area_ids"])
    app = k["applicability"]
    m[("CONDITIONAL", "applicability", "vessels")] = frozenset(app["vessel_profile_ids"])
    m[("CONDITIONAL", "applicability", "areas")] = frozenset(app["operating_area_ids"])
    for comp in k["components"]:
        cid, mech = comp["component_id"], comp["mechanism"]
        if mech in ("SC-SYN-01", "SC-SYN-02"):
            sel = comp["applies_to"]
            m[("CONDITIONAL", f"component:{cid}", "mechanism")] = mech
            m[("EVIDENCE_BINDING", f"component:{cid}", "selector")] = (
                sel["kind"],
                frozenset(sel["area_ids"]) if sel["kind"] == "EXPOSURE_AREA" else None,
                sel.get("attribute_id") if sel["kind"] == "CANDIDATE_ATTRIBUTE" else None,
                _txt(sel.get("equals")) if sel["kind"] == "CANDIDATE_ATTRIBUTE" else None,
            )
            m[("CONDITIONAL", f"component:{cid}", "antecedent")] = (
                (comp["antecedent_attribute"], "true") if mech == "SC-SYN-02" else None
            )
            m[("CONDITIONAL", f"component:{cid}", "consequent")] = frozenset(
                comp["required_variables"]
            )
            m[("NEGATION", f"component:{cid}", "required_value")] = "1"
        elif mech == "SC-SYN-03":
            m[("QUANTIFICATION", f"component:{cid}", "quantifier")] = comp["quantifier"]
        else:
            m[("GOVERNANCE_PERMISSION", f"component:{cid}", "policy")] = comp["policy_id"]
    policy = contract.governance.policy_id.value
    rows: dict[str, frozenset[str]] = {"__policy__": frozenset({policy})}
    rows.update(PERMISSION_TABLE[policy])
    m[("GOVERNANCE_PERMISSION", "permission_table", "rows")] = rows
    for rule_id in RULE_IDS:
        m[("OTHER_FACT", f"rule:{rule_id}", "present")] = True
    m[("MISSING_UNKNOWN", "evidence", "records")] = frozenset(
        e["evidence_id"] for e in d["evidence"]
    )
    for e in d["evidence"]:
        b = f"evidence:{e['evidence_id']}"
        m[("EVIDENCE_BINDING", b, "variable")] = e["variable_id"]
        m[("EVIDENCE_BINDING", b, "values")] = frozenset(str(v) for v in e["values"])
        m[("OTHER_FACT", b, "unit")] = e["unit"]
        m[("MISSING_UNKNOWN", b, "observed_at")] = _txt(e["observed_at"])
        m[("TEMPORAL", b, "issued_at")] = _txt(e["issued_at"])
        m[("TEMPORAL", b, "valid_from")] = e["valid_from"]
        m[("TEMPORAL", b, "valid_until")] = e["valid_until"]
        m[("TEMPORAL", b, "interval_upper_end")] = "exclusive"
        m[("EVIDENCE_BINDING", b, "area")] = e["area_id"]
        m[("OTHER_FACT", b, "source")] = e["source_id"]
        m[("NEGATION", b, "quality")] = e["quality_flag"]
        m[("OTHER_FACT", b, "version")] = e["version"]
    for s in d["synthetic_state_domain"]:
        m[("QUANTIFICATION", f"state:{s['state_id']}", "assignment")] = {
            a["variable_id"]: _txt(a["value"]) for a in s["assignment"]
        }
    labels = {
        "recommended_departure_time": "explicit recommended departure time",
        "replacement_departure_time": "replacement departure time",
        "recommended_duration_seconds": "explicit recommended duration in seconds",
    }
    for c in d["candidate_plans"]:
        b, adv, trip = f"plan:{c['plan_id']}", c["advice"], c["trip"]
        m[("UNSCHEDULED_DELAY", b, "directive")] = adv["directive"]
        m[("TEMPORAL", b, "explicit_times")] = {
            labels[key]: _txt(adv[key]) for key in labels if key in adv
        }
        m[("GOVERNANCE_PERMISSION", b, "declared_types")] = frozenset(c["recommendation_types"])
        if trip is None:
            m[("UNSCHEDULED_DELAY", b, "trip")] = None
            m[("UNSCHEDULED_DELAY", b, "exposure")] = "no exposure"
        else:
            m[("UNSCHEDULED_DELAY", b, "trip")] = "PRESENT"
            m[("TEMPORAL", b, "departure")] = trip["departure_time"]
            m[("TEMPORAL", b, "return")] = trip["return_time"]
            m[("OTHER_FACT", b, "trip_area")] = trip["operating_area_id"]
            m[("OTHER_FACT", b, "trip_vessel")] = trip["vessel_profile_id"]
            m[("MISSING_UNKNOWN", b, "fuel_burden")] = _txt(trip["estimated_fuel_burden"])
            for seg in trip["exposure_segments"]:
                sb = f"segment:{seg['segment_id']}"
                m[("EVIDENCE_BINDING", sb, "owner_and_area")] = (c["plan_id"], seg["area_id"])
                m[("TEMPORAL", sb, "interval")] = (seg["start"], seg["end"])
        m[("NEGATION", b, "attributes")] = {
            a["attribute_id"]: _txt(a["value"]) for a in c["synthetic_attributes"]
        }
        m[("EVIDENCE_BINDING", b, "cites")] = frozenset(c["evidence_ids"])
    m[("OTHER_FACT", "user", "language")] = d["user_preferences"]["language"]
    m[("PREFERENCE_VERBATIM", "user", "raw_text")] = d["user_preferences"]["raw_text"]
    return m


def _category(key: tuple[str, ...], expected: Any, found: Any) -> RelationCategory:
    """Refine the category of a difference by the kind of change (e.g. null -> false)."""
    base = RelationCategory(key[0])
    if isinstance(expected, dict) and isinstance(found, dict):
        changed = [k for k in expected.keys() | found.keys() if expected.get(k) != found.get(k)]
        if any("null" in (expected.get(k), found.get(k)) for k in changed):
            return C.MISSING_UNKNOWN
    if "null" in (expected, found) and base is not C.UNSCHEDULED_DELAY:
        return C.MISSING_UNKNOWN
    return base


def compare(expected: Model, found: Model) -> list[SemanticProblem]:
    problems = []
    for key in sorted(expected.keys() | found.keys(), key=str):
        e, f = expected.get(key, "<absent>"), found.get(key, "<absent>")
        if e != f:
            problems.append(
                SemanticProblem(
                    category=_category(key, e, f),
                    code=f"RELATION_DIFFERS:{key[2]}",
                    detail=f"{key[1]}: expected {e!r}, narrative {f!r}"[:400],
                )
            )
    return problems


def rule_problems(solver_text: str) -> list[SemanticProblem]:
    problems = []
    for rel in RULE_RELATIONS:
        count = solver_text.count(rel.fragment)
        if count != 1:
            problems.append(
                SemanticProblem(
                    category=rel.category,
                    code=f"RULE_RELATION_{'ABSENT' if count == 0 else 'REPEATED'}:"
                    f"{rel.relation_id}",
                    detail=rel.formal_meaning,
                )
            )
    return problems


def check_t0_semantics(
    case: AdvisoryCase, contract: SyntheticContractSpec, payload: SolverPayload
) -> T0SemanticReport:
    """Relation-sensitive check of a T0 solver payload against the original public task."""
    if payload.content_format != "NARRATIVE_TEXT" or payload.narrative is None:
        raise ValueError("T0 semantic verification applies to narrative payloads only")
    found, problems, parsed = parse_narrative(payload.narrative)
    expected = expected_model(case, contract)
    problems += compare(expected, found)
    problems += rule_problems(payload.solver_text())
    return T0SemanticReport(
        statements_parsed=parsed,
        rule_relations_checked=len(RULE_RELATIONS),
        instance_relations_checked=len(expected),
        problems=tuple(problems),
    )
