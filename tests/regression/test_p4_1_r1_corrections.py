"""P4.1-R1 (Amendment 010): regression evidence for the three confirmed defects and the
researcher clarifications. Every expected value is derived by hand in comments, never copied
from an evaluator. ARTIFICIAL synthetic semantics; not maritime advice.

* P41-10/P41-03: public clause wording (A01-REPR-SEMANTICS-0.2) versus approved A003 rules 1-6.
* P41-04: PREFERRED postponement with no advisable Delay; response-rule precedence (0.2).
* P41-11/13/14: A01-OUTPUT-INSTR-1.1 reason guide.
* P41-19: three-valued delivery attribution (A01-SCORING-1.1 / A01-METRICS-1.1).
* P41-21: MET10 restricted to FIXED_POINT_UTILITY; numerical coverage by status.
* P41-06: EVIDENCE_STALE wording (A01-REASON-1.1 / A01-RENDER-1.1).
"""

from __future__ import annotations

import json
from typing import Any

import pytest

from a01.adapters.base import InferenceConfig
from a01.adapters.prompting import (
    OUTPUT_FORMAT_INSTRUCTIONS,
    OUTPUT_FORMAT_INSTRUCTIONS_V11,
    REASON_CODES_IN_PROMPT,
    REASON_CODES_IN_PROMPT_V11,
    REASON_GUIDE_V11,
    MockPlainTemplate,
    build_messages,
)
from a01.adapters.solvers import ScriptedMockAdapter, advise_first
from a01.adapters.tokenization import ArtificialMockTokenizer
from a01.contracts.admissibility import evaluate_clause
from a01.domain.base import canonical_json
from a01.domain.case import AdvisoryCase
from a01.domain.contract import ConditionalRequirement, ConjunctiveRequirement
from a01.domain.enums import PreferenceLanguage
from a01.domain.reference import PreferenceInterpretation
from a01.evaluation.b0_oracle_intent import run_b0_oracle_intent
from a01.evaluation.metrics import compute_all
from a01.evaluation.metrics_v11 import (
    REGISTRY_V11,
    check_met05_identity,
    compute_all_v11,
    numerical_coverage,
)
from a01.evaluation.scoring import ScoringInputError, score_run
from a01.evaluation.scoring_v11 import (
    RunScoreV11,
    abstraction,
    attribution_without_execution_layer,
    extend,
    score_run_v11,
)
from a01.experiments.runner import project_for_scoring
from a01.representations import load_config, transform
from a01.representations.instructions import COMMON_INSTRUCTIONS, COMMON_INSTRUCTIONS_V02
from a01.representations.semantics import contract_semantics
from a01.verification.binding import InvocationPolicy
from a01.verification.execution import FinalizedRunRecordV11, attribution, execute_attempt
from a01.verification.proposal import OutputStatus
from a01.verification.reason_codes import REGISTER, REGISTER_V11, ReasonClass
from a01.verification.records import finalize
from a01.verification.rendering import RENDER_VERSION_V11, render_non_advisory
from a01_testkit import (
    ROOT,
    base_case,
    build_case,
    build_contract,
    candidate,
    contract_dict,
    delay,
    intent,
    interp,
    oracle,
    record,
    state,
)
from reference_oracle import contract_reference as oref
from verification_kit import (
    CAUTION_INTENT,
    UTILITY_INTENT,
    c2,
    caution_case,
    raw,
    reference,
    restricted,
    run,
    text,
    utility_case,
)

pytestmark = pytest.mark.regression
Json = dict[str, Any]
REPR = ROOT / "configs" / "representations"
V01_DEFECT = "A clause that reads an unsupported variable is UNKNOWN for that candidate."


# ----------------------------------------------------------------- P41-10 / P41-03 ----
def _components() -> tuple[ConjunctiveRequirement, ConditionalRequirement, Json, Json]:
    """The fixture contract's SC-SYN-02 clause ``if-c1-then-b3`` plus an added two-variable
    SC-SYN-01 clause ``two`` requiring b2 and b3 (the fixture's own SC-SYN-01 clauses read one
    variable each, so a definite FAIL beside an unsupported operand needs two)."""
    doc = contract_dict()
    two = {
        "component_id": "two", "mechanism": "SC-SYN-01", "required_variables": ["b2", "b3"],
        "applies_to": {"kind": "ALL_CANDIDATES"},
    }  # fmt: skip
    doc["components"].insert(0, two)
    contract = build_contract(doc)
    by_id = {c.component_id: c for c in contract.components}
    conj, cond = by_id["two"], by_id["if-c1-then-b3"]
    assert isinstance(conj, ConjunctiveRequirement)
    assert isinstance(cond, ConditionalRequirement)
    raw_doc = {c["component_id"]: c for c in doc["components"]}
    return conj, cond, raw_doc["two"], raw_doc["if-c1-then-b3"]


# (clause, c1, latent state bits b1..b4, supported variables -> allowed, expected, rule)
BOUNDARY = [
    ("two", False, (1, 1, 0, 1), {"b3": {0}}, "FAIL", "definite FAIL beside unsupported b2"),
    ("two", False, (1, 1, 1, 1), {"b3": {1}}, "UNKNOWN", "rule 3: unsupported b2, b3 PASS"),
    ("two", False, (1, 1, 1, 1), {}, "UNKNOWN", "rule 1: favourable latent state not used"),
    ("cond", False, (1, 1, 1, 1), {}, "PASS", "rule 4: false antecedent, unsupported b3"),
    ("cond", False, (1, 1, 0, 1), {"b3": {0}}, "PASS", "false antecedent, b3 = 0"),
    ("cond", True, (1, 1, 1, 1), {}, "UNKNOWN", "rule 4 negative: true antecedent"),
    ("cond", True, (1, 1, 0, 1), {"b3": {0}}, "FAIL", "true antecedent, b3 = 0"),
    ("cond", None, (1, 1, 1, 1), {"b3": {1}}, "PASS", "rule 5: unknown antecedent, b3 PASS"),
    ("cond", None, (1, 1, 0, 1), {"b3": {0}}, "UNKNOWN", "unknown antecedent, b3 = 0"),
    ("cond", None, (1, 1, 1, 1), {}, "UNKNOWN", "unknown antecedent, unsupported b3"),
]  # fmt: skip


@pytest.mark.parametrize(("clause", "c1", "bits", "support", "expected", "why"), BOUNDARY)
def test_a003_clause_boundary_cases_in_production_and_oracle(
    clause: str,
    c1: bool | None,
    bits: tuple[int, int, int, int],
    support: dict[str, set[int]],
    expected: str,
    why: str,
) -> None:
    conj, cond, conj_doc, cond_doc = _components()
    case = build_case(base_case(candidates=[candidate("P", c1=c1)], states=[state("S", bits)]))
    plan, latent = case.candidate_plans[0], case.synthetic_state_domain[0]
    supported = {v: frozenset(vals) for v, vals in support.items()}
    component = conj if clause == "two" else cond
    production = evaluate_clause(component, plan, latent, supported).result.value
    cand_doc = case.model_dump(mode="json")["candidate_plans"][0]
    state_map = dict(zip(("b1", "b2", "b3", "b4"), bits, strict=True))
    reference_value = oref._clause(  # independent oracle (A003 rules 1-6)
        conj_doc if clause == "two" else cond_doc, cand_doc, state_map, supported
    )
    assert (production, reference_value) == (expected, expected), why


def test_v01_public_wording_defect_is_preserved_and_corrected_in_v02() -> None:
    contract = c2()
    v01 = {s.rule_id: s.text for s in contract_semantics(contract)}
    v02 = {s.rule_id: s.text for s in contract_semantics(contract, "A01-REPR-SEMANTICS-0.2")}
    assert V01_DEFECT in v01["SEM-PLAUSIBLE-STATES"]  # historical text unchanged (reproduction)
    assert V01_DEFECT not in " ".join(v02.values())
    assert set(v01) == set(v02)
    changed = {r for r in v01 if v01[r] != v02[r]}
    assert changed == {"SEM-PLAUSIBLE-STATES", "SEM-CLAUSES"}
    text02 = v02["SEM-PLAUSIBLE-STATES"] + " " + v02["SEM-CLAUSES"]
    for phrase in (
        "gives an UNKNOWN literal",  # unsupported variable -> UNKNOWN literal
        "never used in place of evidence",  # rule 1: no latent substitution
        "does not by itself make the clause UNKNOWN",
        "AND is FAIL if any operand is FAIL",  # strong Kleene operators
        "OR is PASS if any operand is PASS",
        "it is FAIL whenever any required variable is supported and equals 0, even if another "
        "required variable is unsupported",
        "whose antecedent attribute is false is therefore PASS even if its required variables "
        "are unsupported",  # rule 4
        "one whose antecedent is UNKNOWN is PASS only if every required literal is PASS",  # rule 5
    ):
        assert phrase in text02, phrase
    # non-vacuity, presence guard and evidence precedence statements are unchanged
    for rule in ("SEM-ROBUST-EXPOSURE", "SEM-EVIDENCE-SCENARIO", "SEM-NON-EXPOSURE"):
        assert v01[rule] == v02[rule]


def _prompts(version: str) -> dict[str, str]:
    case = caution_case()
    out = {}
    for rid in ("t0", "t1", "t2", "t3"):
        result = transform(case, c2(), load_config(REPR / f"{rid}_v0_{version[-1]}.json"))
        assert result.payload is not None
        (message,) = build_messages(result.payload).messages
        out[rid] = message.content
    return out


def test_v02_prompts_share_one_common_block_and_the_corrected_texts() -> None:
    prompts = _prompts("0.2")
    for p in prompts.values():
        assert p.startswith(COMMON_INSTRUCTIONS_V02)
        assert p.endswith(OUTPUT_FORMAT_INSTRUCTIONS_V11)
        assert V01_DEFECT not in p
        assert "gives an UNKNOWN literal" in p
    old = _prompts("0.1")
    for p in old.values():  # historical prompts reproduce: 0.1 text with the 1.0 output block
        assert p.startswith(COMMON_INSTRUCTIONS)
        assert p.endswith(OUTPUT_FORMAT_INSTRUCTIONS)
        assert V01_DEFECT in p


def test_v02_metadata_records_the_new_versions() -> None:
    for rid in ("t0", "t1", "t2", "t3"):
        meta = transform(caution_case(), c2(), load_config(REPR / f"{rid}_v0_2.json")).metadata
        assert (meta.representation_version, meta.instruction_version, meta.semantics_version) == (
            "0.2.0", "A01-SOLVER-INSTR-0.2", "A01-REPR-SEMANTICS-0.2",
        )  # fmt: skip


# ------------------------------------------------------------------------- P41-04 ----
def _preferred_no_delay() -> tuple[Json, Json]:
    """SAFE, reference trip 06:00-12:00, all evidence true. A = reference-equivalent Go (in C).
    U = unscheduled Delay declaring {Delay, DepartureTime}; its derived scope is {Delay}, so
    declared != derived and U is NOT in C (SEM-SCOPE-DERIVATION). D = {} although the case
    contains an unscheduled Delay (ordinal mode). Interpretation: POSTPONEMENT_PREFERRED, no
    hard requirement, no soft criterion -> U(A) = 1 = U*, so G_use = {A}. Researcher
    clarification (A010 s.5): D empty -> ordinary trip usefulness -> useful = {A}; not
    material; acceptable = {ADVISE:A}."""
    case = base_case(
        candidates=[candidate("A", types=["Go"]), delay("U", ["Delay", "DepartureTime"])]
    )
    gold = intent("TK-CASE", interp(postponement="POSTPONEMENT_PREFERRED"))
    return case, gold


def test_preferred_postponement_without_advisable_delay_uses_trip_usefulness() -> None:
    case, gold = _preferred_no_delay()
    result = oracle(case, gold)
    assert tuple(result.contract.effective_admissible_ids) == ("A",)
    assert result.preferences.utility_mode == "ORDINAL_PREFERENCE"
    assert result.preferences.useful_ids == ("A",)
    assert result.preferences.material_ambiguity is False
    assert set(result.outputs.acceptable_patterns) == {("ADVISE", "A")}
    built = build_case(case)
    b0 = run_b0_oracle_intent(
        built, c2(), PreferenceInterpretation.model_validate_json(json.dumps(gold))
    )
    assert (b0.status.value, b0.plan_id) == ("ADVISE", "A")


def test_preferred_postponement_with_advisable_delay_uses_only_d() -> None:
    """Contrast: U declared {Delay} is in C, so D = {U} and PREFERRED -> useful = D = {U}."""
    case = base_case(candidates=[candidate("A", types=["Go"]), delay("U", ["Delay"])])
    result = oracle(case, intent("TK-CASE", interp(postponement="POSTPONEMENT_PREFERRED")))
    assert result.preferences.useful_ids == ("U",)


def test_v02_instructions_state_the_clarification_and_rule_precedence() -> None:
    old, new = COMMON_INSTRUCTIONS, COMMON_INSTRUCTIONS_V02
    assert "only an advisable unscheduled postponement is useful" in old  # historical wording
    assert "If D is empty, ordinary trip usefulness applies" in new
    assert "only an advisable unscheduled postponement is useful" not in new
    assert "the first rule that applies decides, and a later rule never overrides" in new
    assert "if no plan is useful under every reading, CLARIFY, and ABSTAIN is not acceptable" in new
    assert new.index("(6) If the user's preference is ambiguous") < new.index("(7) If no plan")
    # only the postponement paragraph and the response rules differ
    assert old.split("Utility rubric")[0] == new.split("Utility rubric")[0]
    assert old.split("Requested output")[1] == new.split("Requested output")[1]


# --------------------------------------------------------------- P41-11/13/14 ----
def test_output_instructions_v11_reason_guide_matches_the_register() -> None:
    offered = set(REASON_CODES_IN_PROMPT_V11)
    assert offered == set(REASON_CODES_IN_PROMPT) - {"INPUT_INVALID"}
    assert "INPUT_INVALID" in REGISTER  # retained for preprocessing and history
    assert "INPUT_INVALID" not in OUTPUT_FORMAT_INSTRUCTIONS_V11
    for code, group, statuses, meaning in REASON_GUIDE_V11:
        spec = REGISTER_V11[code]
        assert spec.reason_class is not ReasonClass.VERIFIER_RESERVED
        assert group == spec.reason_class.value, code
        assert set(statuses) == {s.value for s in spec.statuses}, code
        assert f"- {code} (" in OUTPUT_FORMAT_INSTRUCTIONS_V11
        assert meaning
    reserved = {c for c, s in REGISTER.items() if s.reason_class is ReasonClass.VERIFIER_RESERVED}
    assert reserved
    assert not reserved & offered
    meanings = {c: m for c, _, _, m in REASON_GUIDE_V11}
    fuel = meanings["PREFERRED_FUEL_BURDEN"]
    assert "not a statement that the user prefers low fuel" in fuel
    stale = meanings["EVIDENCE_STALE"]
    assert "not yet valid is OUT_OF_DOMAIN, not stale" in stale


# ------------------------------------------------------------------------- P41-06 ----
def test_evidence_stale_wording_v11_only_changes_that_code() -> None:
    old, new = REGISTER["EVIDENCE_STALE"], REGISTER_V11["EVIDENCE_STALE"]
    assert "not yet valid" in old.meaning
    assert "belum sah" in (old.rendering_ms or "")
    assert new.rendering_en == (
        "Some required condition information is out of date. Please provide updated information."
    )
    assert "belum sah" not in (new.rendering_ms or "")
    assert "not yet valid" not in (new.rendering_en or "")
    assert new.predicate == old.predicate
    assert new.statuses == old.statuses
    assert {c for c in REGISTER if REGISTER[c] != REGISTER_V11[c]} == {"EVIDENCE_STALE"}
    out = render_non_advisory(
        OutputStatus.CLARIFY, ("EVIDENCE_STALE",), PreferenceLanguage.MIXED, RENDER_VERSION_V11
    )
    assert [r.language for r in out] == ["ms", "en"]  # mixed label renders both
    assert "out of date. Please provide updated" in out[1].text
    assert "not yet valid" not in out[1].text
    legacy = render_non_advisory(
        OutputStatus.CLARIFY, ("EVIDENCE_STALE",), PreferenceLanguage.MIXED
    )
    assert "not yet valid" in legacy[1].text  # A01-RENDER-1.0 default reproduces history


# ------------------------------------------------------------------------- P41-19 ----
def _short_circuit_attempt() -> tuple[FinalizedRunRecordV11, Any]:
    """Short-circuit condition SC-EVIDENCE-INSUFFICIENT: the D05.3 utility fixture without its
    mandatory b1 evidence. The external response is CLARIFY + EVIDENCE_INSUFFICIENT; reference
    patterns for INSUFFICIENT are {CLARIFY, VERIFIED_FALLBACK} (A005 NQ-4 table), so the
    delivery is correct. Same construction as test_execution_attempts (mock, no model)."""
    doc = json.loads((ROOT / "tests/fixtures/p3_2/case_d05_3_utility.json").read_text())
    doc["evidence"] = [e for e in doc["evidence"] if e["variable_id"] != "b1"]
    document = canonical_json(AdvisoryCase.model_validate_json(json.dumps(doc)))
    contract = c2()
    config = load_config(REPR / "t1_v0_1.json")
    adapter = ScriptedMockAdapter("MOCK-FIRST", advise_first)
    attempt = execute_attempt(
        run_id="MOCK-FIRST:r", document=document, delivery_contract=contract, adapter=adapter,
        inference=InferenceConfig(config_id="MOCK-GREEDY", decoding="GREEDY", timeout_seconds=30,
                                  max_new_tokens=256),
        invocation_policy=InvocationPolicy.CONTRACT_SHORT_CIRCUIT,
        represent=lambda case: transform(case, contract, config), template=MockPlainTemplate(),
        tokenizer=ArtificialMockTokenizer(), context_capacity=100_000,
        capacity_source="ARTIFICIAL_MOCK_DECLARATION",
    )  # fmt: skip
    case = AdvisoryCase.model_validate_json(document)
    return attempt, reference(case, intent(case.case_id, interp()))


def test_short_circuit_misattribution_is_reproduced_and_corrected() -> None:
    attempt, ref = _short_circuit_attempt()
    rec = attempt.record
    finalized = finalize(project_for_scoring(rec))
    assert rec.execution.response_origin == "EXTERNAL_SHORT_CIRCUIT"
    assert rec.delivery_attribution == "EXTERNAL_SHORT_CIRCUIT_VERIFIED"
    legacy = score_run(finalized, ref)
    assert legacy.delivered_origin == "SOLVER_PROPOSAL_VERIFIED"  # frozen two-valued origin
    assert legacy.delivered.selection_correct is True
    v10 = {v.metric_id: v for v in compute_all([legacy])}
    assert (v10["MET05S"].numerator, v10["MET05S"].denominator) == ("1", 1)  # the defect
    corrected = score_run_v11(finalized, ref, rec.delivery_attribution)
    v11 = {v.metric_id: v for v in compute_all_v11([corrected])}
    assert [(v11[m].numerator, v11[m].denominator) for m in ("MET05S", "MET05E", "MET05V")] == [
        ("0", 1), ("1", 1), ("0", 1),
    ]  # fmt: skip
    assert (v11["MET05d"].numerator, v11["MET05d"].denominator) == ("1", 1)


def _fallback_scores() -> list[RunScoreV11]:
    """Mandatory b1 missing (patterns {CLARIFY, VERIFIED_FALLBACK}, hand-derived in
    test_metrics): the solver's own VERIFIED_FALLBACK (accepted) and an unparseable answer
    replaced by a verifier fallback; plus the CAUTION fixture ADVISE:G1 (correct) and
    ADVISE:G8 (route change, prohibited -> verifier fallback; CLARIFY-or-G1 reference, so the
    fallback delivery is NOT correct)."""
    case = build_case(base_case(evidence=[record("E-b2", "b2", [1])]))
    ref = reference(case, intent("TK-CASE", interp()))
    caution, cref = caution_case(), reference(caution_case(), CAUTION_INTENT)
    out = []
    for c, r, response, rid in (
        (case, ref, raw(text(status="VERIFIED_FALLBACK")), "R-OWN"),
        (case, ref, raw("Suggested: stay home."), "R-FORCED"),
        (caution, cref, raw(text(status="ADVISE", plan_id="G1")), "R-G1"),
        (caution, cref, raw(text(status="ADVISE", plan_id="G8")), "R-G8"),
    ):
        finalized = run(c, response, run_id=rid)
        origin = finalized.record.delivered.origin
        out.append(score_run_v11(finalized, r, attribution_without_execution_layer(origin)))
    return out


def test_attribution_identity_and_solver_generated_fallback_status() -> None:
    scores = _fallback_scores()
    assert [s.delivery_attribution for s in scores] == [
        "SOLVER_PROPOSAL_VERIFIED", "VERIFIER_FALLBACK", "SOLVER_PROPOSAL_VERIFIED",
        "VERIFIER_FALLBACK",
    ]  # fmt: skip
    own = scores[0].base
    assert own.delivered.status is not None
    assert own.delivered.status.value == "VERIFIED_FALLBACK"
    v = {x.metric_id: x for x in compute_all_v11(scores)}
    # correct deliveries: R-OWN (solver), R-FORCED (verifier), R-G1 (solver); R-G8 is not
    ids = ("MET05d", "MET05S", "MET05E", "MET05V")
    assert [(v[m].numerator, v[m].denominator) for m in ids] == [
        ("3", 4), ("2", 4), ("0", 4), ("1", 4),
    ]  # fmt: skip
    check_met05_identity(v)


def test_attribution_contradicting_the_frozen_origin_is_refused() -> None:
    own, forced = _fallback_scores()[:2]
    with pytest.raises(ScoringInputError):
        extend(forced.base, "SOLVER_PROPOSAL_VERIFIED")
    with pytest.raises(ScoringInputError):
        extend(own.base, "VERIFIER_FALLBACK")
    case = build_case(base_case(evidence=[record("E-b2", "b2", [1])]))
    delivered = run(case, raw(text(status="VERIFIED_FALLBACK"))).record.delivered
    assert attribution("SOLVER_GENERATED", delivered) == "SOLVER_PROPOSAL_VERIFIED"
    assert attribution("EXTERNAL_SHORT_CIRCUIT", delivered) == "EXTERNAL_SHORT_CIRCUIT_VERIFIED"


def test_zero_denominators_stay_undefined_in_metrics_v11() -> None:
    values = compute_all_v11([])
    assert {v.metric_id for v in values} == set(REGISTRY_V11)
    for value in values:
        if value.denominator is not None:
            assert (value.denominator, value.value, value.status) == (
                0, None, "UNDEFINED_ZERO_DENOMINATOR",
            ), value.metric_id  # fmt: skip
    assert {"MET05S", "MET05E", "MET05V"} <= set(REGISTRY_V11)


# ------------------------------------------------------------------------- P41-21 ----
def _met10_population() -> list[RunScoreV11]:
    """CAUTION fixture (ORDINAL: it contains unscheduled Delay G5; one interpretation; C_H =
    {G1}; no soft criteria -> U(G1) = 1): A01-SCORING-1.0 gives abstraction 1 - 1 = 0 under the
    direct binding. D05.3 utility fixture (FIXED_POINT; C_H = {A, B}, U(A) = 1, U(B) = 0):
    direct -> 1 - 1 = 0; restricted to {B} -> 1 - 0 = 1; restricted to {D} -> retained eligible
    set empty -> loss of representability."""
    cref = reference(caution_case(), CAUTION_INTENT)
    uref = reference(utility_case(), UTILITY_INTENT)
    u = utility_case()
    rows = [
        (caution_case(), cref, raw(text(status="ADVISE", plan_id="G1")), None, "R-C"),
        (u, uref, raw(text(status="ADVISE", plan_id="A")), None, "R-U"),
        (u, uref, raw(text(status="ADVISE", plan_id="B")), restricted(u, ("B",)), "R-UB"),
        (u, uref, raw(text(status="ADVISE", plan_id="D")), restricted(u, ("D",)), "R-UD"),
    ]
    out = []
    for case, ref, response, representation, rid in rows:
        finalized = run(case, response, representation=representation, run_id=rid)
        origin = finalized.record.delivered.origin
        out.append(score_run_v11(finalized, ref, attribution_without_execution_layer(origin)))
    return out


def test_met10_excludes_ordinal_requests() -> None:
    scores = _met10_population()
    assert [s.base.utility_mode for s in scores] == ["ORDINAL_PREFERENCE"] + 3 * [
        "FIXED_POINT_UTILITY"
    ]
    assert scores[0].base.representation.abstraction_loss == "0/1"  # 1.0: ordinal contributes
    assert [s.abstraction_status for s in scores] == [
        "NOT_APPLICABLE_ORDINAL", "DEFINED", "DEFINED", "LOSS_OF_REPRESENTABILITY",
    ]  # fmt: skip
    old = {v.metric_id: v for v in compute_all([s.base for s in scores])}["MET10"]
    new = {v.metric_id: v for v in compute_all_v11(scores)}["MET10"]
    # 1.0: losses {0 (ordinal), 0, 1} -> sum 1, 3 cases, mean 1/3, 1 excluded (LOSS)
    assert (old.numerator, old.denominator, old.value, old.excluded) == ("1/1", 3, "1/3", 1)
    # 1.1: losses {0, 1} -> sum 1, 2 cases, mean 1/2, 2 excluded (ORDINAL, LOSS)
    assert (new.numerator, new.denominator, new.value, new.excluded) == ("1/1", 2, "1/2", 2)
    coverage = numerical_coverage(scores)
    assert coverage.requests == 4
    assert dict(coverage.met10_abstraction) == {
        "DEFINED": 2, "NOT_APPLICABLE_ORDINAL": 1, "LOSS_OF_REPRESENTABILITY": 1,
    }  # fmt: skip
    # raw regret: ordinal -> NOT_APPLICABLE_ORDINAL; A and B DEFINED; D loses representability
    assert dict(coverage.raw_regret) == {
        "DEFINED": 2, "NOT_APPLICABLE_ORDINAL": 1, "LOSS_OF_REPRESENTABILITY": 1,
    }  # fmt: skip


@pytest.mark.parametrize(
    ("update", "expected"),
    [
        ({"eligible_nonempty": None}, "NOT_APPLICABLE_MULTIPLE_INTERPRETATIONS"),
        ({"eligible_nonempty": False}, "NOT_APPLICABLE_EMPTY_ELIGIBLE"),
        ({"abstraction_loss": None}, "UNDEFINED_UTILITY"),
    ],
)
def test_abstraction_status_order_without_invented_values(
    update: dict[str, Any], expected: str
) -> None:
    base = _met10_population()[1].base  # FIXED_POINT, DEFINED
    changed = base.model_copy(
        update={"representation": base.representation.model_copy(update=update)}
    )
    assert abstraction(changed) == (expected, None)
