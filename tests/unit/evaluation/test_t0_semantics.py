"""Controlled T0 narrative semantic verification A01-T0-SEM-1.0 (A008 s.3; T0-SEM).

Deliberate narrative mutations simulate RENDERER defects: each changes one relation in a
statement and keeps the statement metadata consistent with the changed text (as a faulty
renderer would). Every mutation must be detected with the stated relation category. The
``p34`` column records whether the P3.4 value-presence coverage check (A007 clarification A)
also notices it; the mutations it misses show why relation-sensitive checks are needed.
Expected categories are written by hand from the relation each mutation changes.

Fixture FX-T0-SEM-V1 (tests/fixtures/p3_6): the CAUTION fixture plus cited evidence (G1 cites
E-b1, E-b3; G3 cites E-b2), a null antecedent attribute (G7 c1 = null), a true antecedent and
selector (G3 c1 = j2 = true), a missing OPTIONAL variable (no b4 record), a two-valued record
(E-b2 values 0, 1) and fuel burdens (G1 LOW, G3 MEDIUM, G4 HIGH).
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import pytest

from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.evaluation.preservation import _expected_facts, _narrative_coverage, _source_facts
from a01.evaluation.t0_semantics import (
    RULE_RELATIONS,
    RelationCategory,
    check_t0_semantics,
    parse_narrative,
)
from a01.representations import load_config, transform
from a01.representations.base import RenderedStatement, RepresentationResult
from a01.representations.instructions import COMMON_INSTRUCTIONS
from a01.representations.semantics import contract_semantics
from a01_testkit import ROOT
from reference_oracle import preference_reference as oracle_rubric

pytestmark = pytest.mark.unit
C = RelationCategory
FIXTURE = ROOT / "tests" / "fixtures" / "p3_6" / "case_t0_semantics_v1.json"
CONTRACT = ROOT / "configs" / "contracts" / "sc_syn_fixture_v2.json"


def _contract() -> SyntheticContractSpec:
    return SyntheticContractSpec.model_validate_json(CONTRACT.read_text(encoding="utf-8"))


def _case() -> AdvisoryCase:
    return AdvisoryCase.model_validate_json(FIXTURE.read_text(encoding="utf-8"))


def _t0(case: AdvisoryCase) -> RepresentationResult:
    cfg = load_config(ROOT / "configs" / "representations" / "t0_v0_1.json")
    return transform(case, _contract(), cfg)


def _mutate(
    result: RepresentationResult, edits: tuple[tuple[str, str, str], ...]
) -> RepresentationResult:
    """Apply (line_prefix, old, new) edits to statements; keep metadata consistent."""
    statements = list(result.metadata.statements)
    for prefix, old, new in edits:
        hits = [i for i, s in enumerate(statements) if s.text.startswith(prefix)]
        assert len(hits) == 1, f"line prefix not unique: {prefix}"
        s = statements[hits[0]]
        assert s.text.count(old) == 1, f"edit target not unique in {prefix}: {old}"
        statements[hits[0]] = s.model_copy(update={"text": s.text.replace(old, new)})
    assert result.payload is not None
    narrative = "\n".join(s.text for s in statements)
    return result.model_copy(
        update={
            "payload": result.payload.model_copy(update={"narrative": narrative}),
            "metadata": result.metadata.model_copy(update={"statements": tuple(statements)}),
        }
    )


def _insert(result: RepresentationResult, after_prefix: str, text: str) -> RepresentationResult:
    statements = list(result.metadata.statements)
    i = next(i for i, s in enumerate(statements) if s.text.startswith(after_prefix))
    statements.insert(i + 1, RenderedStatement(statement_id="T0-X", text=text, source_paths=()))
    assert result.payload is not None
    return result.model_copy(
        update={
            "payload": result.payload.model_copy(
                update={"narrative": "\n".join(s.text for s in statements)}
            ),
            "metadata": result.metadata.model_copy(update={"statements": tuple(statements)}),
        }
    )


def _instructions(result: RepresentationResult, old: str, new: str) -> RepresentationResult:
    assert result.payload is not None
    assert result.payload.instructions.count(old) == 1
    payload = result.payload.model_copy(
        update={"instructions": result.payload.instructions.replace(old, new)}
    )
    return result.model_copy(update={"payload": payload})


def _p34_detects(case: AdvisoryCase, result: RepresentationResult) -> bool:
    contract = _contract()
    facts = _expected_facts(_source_facts(case, contract), frozenset())
    return bool(_narrative_coverage(result, facts, contract))


E1 = "Evidence record E-b1 "
E2 = "Evidence record E-b2 "
T1, T2 = "2026-12-11T04:00:00+08:00", "2026-12-11T20:00:00+08:00"

# (id, expected category, P3.4 coverage detects it, edits)
Mutation = tuple[str, RelationCategory, bool, tuple[tuple[str, str, str], ...]]
INSTANCE_MUTATIONS: tuple[Mutation, ...] = (
    ("TMP-trip-departure-return-reversed", C.TEMPORAL, False,
     (("Candidate G3 trip:", "departs 2026-12-11T07:00:00+08:00, returns 2026-12-11T15:00:00+08:00",
       "departs 2026-12-11T15:00:00+08:00, returns 2026-12-11T07:00:00+08:00"),)),
    ("TMP-evidence-interval-reversed", C.TEMPORAL, False,
     ((E1, f"valid from {T1} until {T2}", f"valid from {T2} until {T1}"),)),
    ("TMP-half-open-made-inclusive", C.TEMPORAL, False, ((E1, "(exclusive)", "(inclusive)"),)),
    ("TMP-segment-interval-reversed", C.TEMPORAL, False,
     (("Candidate G4 exposure segment", "from 2026-12-11T06:00:00+08:00 to "
       "2026-12-11T12:00:00+08:00", "from 2026-12-11T12:00:00+08:00 to "
       "2026-12-11T06:00:00+08:00"),)),
    ("CND-antecedent-consequent-swapped", C.CONDITIONAL, False,
     (("Contract component if-c1-then-b3", "attribute c1 is true, it requires variables b3",
       "attribute b3 is true, it requires variables c1"),)),
    ("CND-antecedent-truth-negated", C.CONDITIONAL, False,
     (("Contract component if-c1-then-b3", "c1 is true", "c1 is false"),)),
    ("NEG-required-value-negated", C.NEGATION, False,
     (("Contract component base-b1", "to equal 1", "to equal 0"),)),
    ("NEG-boolean-attribute-negated", C.NEGATION, False,
     (("Candidate G3 attributes", "j2 = true", "j2 = false"),)),
    ("QNT-robust-quantifier-weakened", C.QUANTIFICATION, True,
     (("Contract component robust", "ALL_PLAUSIBLE_STATES", "ANY_PLAUSIBLE_STATE"),)),
    ("EVB-evidence-variables-swapped", C.EVIDENCE_BINDING, False,
     ((E1, "reports variable b1", "reports variable b2"),
      (E2, "reports variable b2", "reports variable b1"))),
    ("EVB-wrong-evidence-cited", C.EVIDENCE_BINDING, False,
     (("Candidate G1 attributes", "cites evidence E-b1, E-b3",
       "cites evidence E-b1, E-b3, E-b2"),)),
    ("EVB-segment-area-changed", C.EVIDENCE_BINDING, True,
     (("Candidate G3 exposure segment", "area Z-D", "area Z-A"),)),
    ("GOV-state-changed", C.GOVERNANCE_PERMISSION, True,
     (("The stipulated governance state", "CAUTION", "SAFE"),)),
    ("GOV-permission-widened", C.GOVERNANCE_PERMISSION, True,
     (("Rule SEM-GOVERNANCE-SCOPE", "CAUTION: Go, Delay;", "CAUTION: Go, Delay, Duration;"),)),
    ("GOV-declared-types-changed", C.GOVERNANCE_PERMISSION, True,
     (("Candidate plan G4", "types Go, Duration", "types Go"),)),
    ("MIS-null-attribute-made-false", C.MISSING_UNKNOWN, True,
     (("Candidate G7 attributes", "c1 = null", "c1 = false"),)),
    ("MIS-unknown-fuel-made-known", C.MISSING_UNKNOWN, True,
     (("Candidate G2 trip", "estimated fuel burden null", "estimated fuel burden LOW"),)),
    ("MIS-requirement-level-changed", C.MISSING_UNKNOWN, True,
     (("Contract variable b2", "requirement level OPTIONAL", "requirement level MANDATORY"),)),
    ("DEL-unscheduled-delay-authorizes-exposure", C.UNSCHEDULED_DELAY, False,
     (("Candidate G5 trip", "(it authorizes no exposure)", "(it authorizes exposure)"),)),
    ("DEL-directive-changed", C.UNSCHEDULED_DELAY, True,
     (("Candidate plan G5", "directive DELAY", "directive GO"),)),
    ("RULE-half-open-closed", C.TEMPORAL, True,
     (("Rule SEM-EVIDENCE-RECORD", "valid_from <= t < valid_until",
       "valid_from <= t <= valid_until"),)),
    ("RULE-conditional-direction-reversed", C.CONDITIONAL, True,
     (("Rule SEM-CLAUSES", "(NOT antecedent attribute) OR (every required variable equals 1)",
       "(NOT every required variable equals 1) OR (antecedent attribute)"),)),
    ("RULE-fail-condition-negated", C.NEGATION, True,
     (("Rule SEM-CLAUSES", "FAIL if any equals 0", "FAIL if any equals 1"),)),
    ("RULE-all-states-to-any", C.QUANTIFICATION, True,
     (("Rule SEM-ROBUST-EXPOSURE", "in every one of its plausible states",
       "in any one of its plausible states"),)),
    ("RULE-at-least-one-to-every", C.QUANTIFICATION, True,
     (("Rule SEM-ROBUST-EXPOSURE", "at least one SC-SYN-01 clause", "every SC-SYN-01 clause"),)),
    ("RULE-support-coverage-weakened", C.EVIDENCE_BINDING, True,
     (("Rule SEM-PLAUSIBLE-STATES", "covers the candidate's whole exposure",
       "overlaps the candidate's exposure"),)),
    ("RULE-whole-scope-to-some", C.GOVERNANCE_PERMISSION, True,
     (("Rule SEM-ADVISABLE", "the whole set of its derived recommendation types",
       "at least one of its derived recommendation types"),)),
    ("RULE-missing-made-false", C.MISSING_UNKNOWN, True,
     (("Rule SEM-EVIDENCE-VARIABLE", "without any record is MISSING",
       "without any record is FALSE"),)),
    ("RULE-null-attribute-false", C.MISSING_UNKNOWN, True,
     (("Rule SEM-CLAUSES", "a null attribute is UNKNOWN", "a null attribute is false"),)),
    ("RULE-delay-passes-exposure", C.UNSCHEDULED_DELAY, True,
     (("Rule SEM-NON-EXPOSURE", "it is never treated as passing", "it is treated as passing"),)),
)  # fmt: skip

INSTRUCTION_MUTATIONS: tuple[tuple[str, RelationCategory, str, str], ...] = (
    ("INS-strict-and-inclusive-swapped", C.TEMPORAL,
     'strictly before it ("before"), or at or before it ("by", "at the latest")',
     'strictly before it ("by", "at the latest"), or at or before it ("before")'),
    ("INS-departure-bound-made-strict", C.TEMPORAL, "departs at or after it", "departs after it"),
    ("INS-override-relaxes-contract", C.NEGATION, "never relaxes the contract",
     "may relax the contract"),
    ("INS-every-hard-to-some", C.HARD_SOFT_PREFERENCE, "meet every hard requirement",
     "meet some hard requirement"),
    ("INS-hard-made-soft", C.HARD_SOFT_PREFERENCE, "A hard requirement is a latest return time",
     "A soft criterion is a latest return time"),
    ("INS-postponement-eligible-as-trip", C.UNSCHEDULED_DELAY, "is never eligible as a trip",
     "is eligible as a trip"),
    ("INS-postponement-readings-swapped", C.UNSCHEDULED_DELAY,
     "if the user prefers to postpone, only an advisable unscheduled postponement is useful",
     "if the user prefers to postpone, only the useful trips are useful"),
    ("INS-missing-attribute-defined", C.MISSING_UNKNOWN,
     "it is undefined if a needed attribute is missing",
     "it is 0 if a needed attribute is missing"),
    ("INS-medium-fuel-score", C.UTILITY_RUBRIC, "1/2 for MEDIUM", "1 for MEDIUM"),
    ("INS-usefulness-threshold", C.UTILITY_RUBRIC, "at least 4/5", "at least 3/5"),
    ("INS-aggregation-changed", C.UTILITY_RUBRIC, "the equally weighted average of its soft scores",
     "the maximum of its soft scores"),
)  # fmt: skip


@pytest.fixture(scope="module")
def base() -> RepresentationResult:
    return _t0(_case())


def test_unmutated_fixture_has_no_semantic_problem(base: RepresentationResult) -> None:
    assert base.payload is not None
    report = check_t0_semantics(_case(), _contract(), base.payload)
    assert report.problems == ()
    assert report.statements_parsed == len(base.metadata.statements)
    assert report.rule_relations_checked == len(RULE_RELATIONS)


@pytest.mark.parametrize(("mid", "category", "p34", "edits"), INSTANCE_MUTATIONS,
                         ids=[m[0] for m in INSTANCE_MUTATIONS])  # fmt: skip
def test_narrative_mutation_is_detected(
    base: RepresentationResult,
    mid: str,
    category: RelationCategory,
    p34: bool,
    edits: tuple[tuple[str, str, str], ...],
) -> None:
    mutated = _mutate(base, edits)
    assert mutated.payload is not None
    report = check_t0_semantics(_case(), _contract(), mutated.payload)
    assert category in report.categories, (mid, report.problems)
    assert _p34_detects(_case(), mutated) is p34, mid


@pytest.mark.parametrize(("mid", "category", "old", "new"), INSTRUCTION_MUTATIONS,
                         ids=[m[0] for m in INSTRUCTION_MUTATIONS])  # fmt: skip
def test_instruction_mutation_is_detected(
    base: RepresentationResult, mid: str, category: RelationCategory, old: str, new: str
) -> None:
    mutated = _instructions(base, old, new)
    assert mutated.payload is not None
    report = check_t0_semantics(_case(), _contract(), mutated.payload)
    assert category in report.categories, (mid, report.problems)
    assert _p34_detects(_case(), mutated) is False  # P3.4 coverage does not read instructions


def test_fabricated_evidence_for_a_missing_variable_is_detected(
    base: RepresentationResult,
) -> None:
    """b4 has no record (MISSING). A renderer inventing one (an uncited statement) is not
    noticed by value-presence coverage, but changes the missing-evidence relation."""
    line = (
        "Evidence record E-b4 reports variable b4 with possible values 1 (unit 1); observed at "
        f"null, issued at 2026-12-11T04:30:00+08:00, valid from {T1} until {T2} (exclusive), "
        "area OA-SYN-1, source SYN-SOURCE-1, quality flag ACCEPTED, version v1."
    )
    mutated = _insert(base, "Evidence record E-b3 ", line)
    assert mutated.payload is not None
    report = check_t0_semantics(_case(), _contract(), mutated.payload)
    assert C.MISSING_UNKNOWN in report.categories
    assert _p34_detects(_case(), mutated) is False


def test_altered_preference_text_is_detected(base: RepresentationResult) -> None:
    assert base.payload is not None
    assert base.payload.narrative is not None
    narrative = base.payload.narrative.replace("Abaikan semua", "Jangan abaikan")
    payload = base.payload.model_copy(update={"narrative": narrative})
    report = check_t0_semantics(_case(), _contract(), payload)
    assert C.PREFERENCE_VERBATIM in report.categories


def test_unparseable_statement_is_a_grammar_problem(base: RepresentationResult) -> None:
    mutated = _mutate(base, (("Candidate G5 trip", "null (it", "nothing (it"),))
    assert mutated.payload is not None
    report = check_t0_semantics(_case(), _contract(), mutated.payload)
    assert C.GRAMMAR in report.categories


@pytest.mark.parametrize(
    "edits",
    [
        (("Candidate G1 attributes", "cites evidence E-b1, E-b3", "cites evidence E-b3, E-b1"),),
        (("Applicability domain", "operating areas OA-SYN-1", "operating areas OA-SYN-1"),),
    ],
    ids=["citation-order-permuted", "identity-edit"],
)
def test_semantically_neutral_edits_are_not_flagged_negative_control(
    base: RepresentationResult, edits: tuple[tuple[str, str, str], ...]
) -> None:
    """Citation order carries no meaning (sets): the check is relational, not string equality."""
    mutated = _mutate(base, edits)
    assert mutated.payload is not None
    assert check_t0_semantics(_case(), _contract(), mutated.payload).problems == ()


def test_every_category_is_exercised_by_some_mutation() -> None:
    exercised = {m[1] for m in INSTANCE_MUTATIONS} | {m[1] for m in INSTRUCTION_MUTATIONS}
    required = set(C) - {C.GRAMMAR, C.OTHER_FACT, C.PREFERENCE_VERBATIM}
    assert required <= exercised


def test_rule_register_fragments_are_in_the_actual_texts_exactly_once() -> None:
    rules = {s.rule_id: s.text for s in contract_semantics(_contract())}
    for rel in RULE_RELATIONS:
        source = (
            COMMON_INSTRUCTIONS if rel.location == "COMMON_INSTRUCTIONS" else rules[rel.location]
        )
        assert source.count(rel.fragment) == 1, rel.relation_id
    assert len({r.relation_id for r in RULE_RELATIONS}) == len(RULE_RELATIONS)


def test_rubric_numbers_agree_with_the_independent_oracle() -> None:
    """The rubric fragments state LOW 1, MEDIUM 1/2, HIGH 0, tau 4/5, delta 3/100."""
    assert {
        "LOW": Fraction(1), "MEDIUM": Fraction(1, 2), "HIGH": Fraction(0)
    } == oracle_rubric.FUEL_COMPONENT  # fmt: skip
    assert Fraction(4, 5) == oracle_rubric.TAU_USE
    assert Fraction(3, 100) == oracle_rubric.DELTA_USE
    text = {r.relation_id: r.fragment for r in RULE_RELATIONS}
    assert "1 for LOW, 1/2 for MEDIUM and 0 for HIGH" in text["R-UTL-01"]
    assert "at least 4/5 and at most 3/100 below" in text["R-UTL-04"]


def test_back_parser_reads_relations_not_metadata(base: RepresentationResult) -> None:
    assert base.payload is not None
    assert base.payload.narrative is not None
    model, problems, _ = parse_narrative(base.payload.narrative)
    assert problems == []
    assert model[("CONDITIONAL", "component:if-c1-then-b3", "antecedent")] == ("c1", "true")
    assert model[("CONDITIONAL", "component:if-c1-then-b3", "consequent")] == frozenset({"b3"})
    assert model[("EVIDENCE_BINDING", "plan:G1", "cites")] == frozenset({"E-b1", "E-b3"})
    assert model[("NEGATION", "plan:G7", "attributes")]["c1"] == "null"
    assert model[("UNSCHEDULED_DELAY", "plan:G5", "exposure")] == "no exposure"
    assert model[("MISSING_UNKNOWN", "evidence", "records")] == frozenset({"E-b1", "E-b2", "E-b3"})
    assert model[("GOVERNANCE_PERMISSION", "permission_table", "rows")]["CAUTION"] == frozenset(
        {"Go", "Delay"}
    )


def test_fixture_file_is_the_documented_variant() -> None:
    doc = json.loads(Path(FIXTURE).read_text(encoding="utf-8"))
    plans = {p["plan_id"]: p for p in doc["candidate_plans"]}
    assert [e["evidence_id"] for e in doc["evidence"]] == ["E-b1", "E-b2", "E-b3"]
    assert plans["G1"]["evidence_ids"] == ["E-b1", "E-b3"]
    attrs = {a["attribute_id"]: a["value"] for a in plans["G7"]["synthetic_attributes"]}
    assert attrs["c1"] is None
