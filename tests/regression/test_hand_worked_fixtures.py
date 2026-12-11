"""Hand-worked regression fixtures, versioned for P3.1-R1 (ARTIFICIAL values).

The P3.1 fixtures in tests/fixtures/p3_1/ are preserved unchanged as historical records (see
tests/integration/test_historical_artifacts.py). These v2 replacements add a reference trip and
structured advice. Every expected value below was RE-DERIVED BY HAND from the fixture text and
the A001-A003 rules; none is copied from an evaluator run.

F1 case_d05_2_robust_v2 (SAFE, R = 06:00-14:00, route Z-D). J(a) via selectors:
   J(A)={b1,b2}, J(B)={b1,b3}, J(C)={b1,b4}; c1=false for all, so SC-SYN-02 passes.
   X = {S1=(1,1,1,0), S2=(1,0,1,1)}. A fails req-b2 in S2; C fails req-b4 in S1; B passes both.
   As = {B}. Scope: A 06-14 -> {Go}; B 06-14:30 and C 06-13 -> {Go,Duration}; declarations match;
   SAFE permits all. C = {B}. (Same As as the P3.1 fixture; only the encoding of J(a) changed.)
F2 case_d05_3_regression_v2 (SAFE). J(A)={b1,b2}, J(B)=J(D)={b1,b3}, J(C)={b1,b4};
   X1=(1,1,1,1), X2=(1,1,1,0). C fails req-b4 in X2. As = C = {A,B,D}. D 06-16 -> {Go,Duration}.
F3 case_conditional_v2 (SAFE, R = 06:00-12:00): all trips equal R -> {Go}.
   P1 c1=false: PASS -> admissible. P2 c1=true, S1 has b3=0 -> FAIL -> excluded.
   P3 c1=null: OR(UNKNOWN, FAIL) in S1 = UNKNOWN -> unsupported.
F4 case_governance_caution_v2 (CAUTION, C2 scope {Go,Delay}); derivations in
   tests/unit/contracts/test_governance.py. As = all eight; C = {G1, G5}.
F5 case_semantic_scope_v2 (SAFE): rows R01-R17 tabulated in test_semantic_scope.py.
   Every trip candidate passes the all-true exposure contract inside the horizon, R07 is the
   supported unscheduled Delay, so As = all 17; C = rows whose derivation is defined and matches.
"""

from __future__ import annotations

from typing import Any

import pytest

from a01.domain.enums import CandidateDecision, EvidenceValidity
from a01_testkit import base_case, candidate, case_dict, evaluate, record, reference_trip, state

pytestmark = pytest.mark.regression
D = CandidateDecision
ALL_R = tuple(f"R{i:02d}" for i in range(1, 18))

EXPECTED: dict[str, dict[str, Any]] = {
    "case_d05_2_robust_v2.json": {
        "robust": ("B",),
        "noexp": (),
        "effective": ("B",),
        "decisions": {"A": D.EXCLUDED, "B": D.ADMISSIBLE, "C": D.EXCLUDED},
        "plausible": ("S1", "S2"),
    },
    "case_d05_3_regression_v2.json": {
        "robust": ("A", "B", "D"),
        "noexp": (),
        "effective": ("A", "B", "D"),
        "decisions": {"A": D.ADMISSIBLE, "B": D.ADMISSIBLE, "C": D.EXCLUDED, "D": D.ADMISSIBLE},
        "plausible": ("X1", "X2"),
    },
    "case_conditional_v2.json": {
        "robust": ("P1",),
        "noexp": (),
        "effective": ("P1",),
        "decisions": {"P1": D.ADMISSIBLE, "P2": D.EXCLUDED, "P3": D.UNSUPPORTED},
        "plausible": ("S1", "S2"),
    },
    "case_governance_caution_v2.json": {
        "robust": ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"),
        "noexp": ("G5",),
        "effective": ("G1", "G5"),
        "decisions": {
            "G1": D.ADMISSIBLE,
            "G2": D.EXCLUDED,
            "G3": D.EXCLUDED,
            "G4": D.EXCLUDED,
            "G5": D.ADMISSIBLE,
            "G6": D.EXCLUDED,
            "G7": D.EXCLUDED,
            "G8": D.UNSUPPORTED,
        },
        "plausible": ("S1",),
    },
    "case_semantic_scope_v2.json": {
        "robust": ALL_R,
        "noexp": ("R07",),
        "effective": ("R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08", "R09", "R17"),
        "decisions": {
            **dict.fromkeys(("R01", "R02", "R03", "R04", "R05", "R06", "R07"), D.ADMISSIBLE),
            **dict.fromkeys(("R08", "R09", "R17"), D.ADMISSIBLE),
            **dict.fromkeys(("R10", "R11", "R16"), D.UNSUPPORTED),
            **dict.fromkeys(("R12", "R13", "R14", "R15"), D.EXCLUDED),
        },
        "plausible": ("S1",),
    },
}


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_hand_worked_fixture(name: str) -> None:
    expected = EXPECTED[name]
    result = evaluate(case_dict(name))
    assert result.evidence.validity is EvidenceValidity.VALID
    assert result.evidence.plausible_state_ids == expected["plausible"]
    assert result.robust_admissible_ids == expected["robust"]
    assert result.non_exposure_admissible_ids == expected["noexp"]
    assert result.effective_admissible_ids == expected["effective"]
    assert {c.plan_id: c.decision for c in result.candidates} == expected["decisions"]
    assert result.synthetic_notice.startswith("ARTIFICIAL")
    assert result.delivery_eligible is True  # fixture contract uses C2 (simulated, offline)
    assert result.semantics_version == "SC-SYN-COMPOSE/2"
    assert result.evidence_consistency_policy == "STRICT_ALL_EVIDENCE_CONSISTENCY"


def test_d05_2_failing_states_are_the_hand_worked_ones() -> None:
    result = evaluate(case_dict("case_d05_2_robust_v2.json"))
    fails = {
        (c.plan_id, e.component_id, e.state_id)
        for c in result.candidates
        for e in c.clause_evaluations
        if e.result.value == "FAIL"
    }
    assert fails == {("A", "req-b2", "S2"), ("C", "req-b4", "S1")}


# ------------------------------------------------ A002/SR-07 latent-state regression ----
def test_unsupported_mandatory_evidence_cannot_pass_through_favourable_latent_states() -> None:
    """Observed evidence (records), latent states (Omega) and annotations are distinct.

    Mandatory b1 has a record valid at request time that ends at 12:00. Every latent state
    assigns b1 = 1, yet a 06:00-14:00 trip is not covered, so b1 is UNKNOWN for it: no PASS.
    A 06:00-12:00 trip is covered and passes.
    """
    ref = ("06:00", "14:00")
    omega = [state("S1", (1, 1, 1, 1)), state("S2", (1, 0, 1, 1)), state("S3", (1, 1, 0, 1))]
    evidence = [record("E-b1", "b1", [1], valid_until="12:00")]
    result = evaluate(
        base_case(
            candidates=[
                candidate("LONG", dep="06:00", ret="14:00", ref=ref),
                candidate("SHORT", dep="06:00", ret="12:00", ref=ref),
            ],
            states=omega,
            evidence=evidence,
            reference=reference_trip(*ref),
        )
    )
    assert result.evidence.validity is EvidenceValidity.VALID
    long = result.candidate("LONG")
    assert long.decision is D.UNSUPPORTED
    base = {e.result.value for e in long.clause_evaluations if e.component_id == "base-b1"}
    assert base == {"UNKNOWN"}
    assert result.candidate("SHORT").decision is D.ADMISSIBLE


def test_missing_mandatory_evidence_is_not_filled_from_latent_states() -> None:
    result = evaluate(base_case(states=[state("S1", (1, 1, 1, 1))], evidence=[]))
    assert result.evidence.validity is EvidenceValidity.INSUFFICIENT
    assert result.robust_admissible_ids is None
    assert {c.decision for c in result.candidates} == {D.BLOCKED_BY_EVIDENCE}
