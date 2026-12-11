"""Hand-worked regression fixtures (D05 Pass 2 and Pass 3 examples; ARTIFICIAL values).

Every expected set below was derived by hand from the fixture text, NOT computed by shared code:

F1 D05.2: J(A)={b1,b2}, J(B)={b1,b3}, J(C)={b1,b4}; X={(1,1,1,0),(1,0,1,1)}.
   A fails in S2 (b2=0); C fails in S1 (b4=0); B passes in both  =>  As = {B}.
F2 D05.3: J(A)={b1,b2}, J(B)=J(D)={b1,b3}, J(C)={b1,b4}; X1=(1,1,1,1), X2=(1,1,1,0).
   C fails in X2 (b4=0); A, B, D pass in both  =>  As = C = {A,B,D}.
   (The D05.3 hard-preference and useful-set steps need the utility rubric, UR06: not in P3.1.)
F3 conditional "if c1 then b3"; b3 uncertain in {0,1}; all in Z-D (base b1 only).
   P1 c1=false: clause PASS => admissible. P2 c1=true: b3=0 in S1 => excluded.
   P3 c1=null: OR(UNKNOWN, FAIL)=UNKNOWN in S1 => unsupported.
F4 CAUTION under C2 (scope {Go, Delay}); contract passes for all.
   G1 {Go} and G3 {Delay} permitted; G2 {Go, DepartureTime} and G4 {Duration} excluded.
"""

from __future__ import annotations

import pytest

from a01.domain.enums import CandidateDecision, EvidenceValidity
from a01_testkit import case_dict, evaluate

pytestmark = pytest.mark.regression
D = CandidateDecision

EXPECTED = {
    "case_d05_2_robust.json": {
        "robust": ("B",),
        "effective": ("B",),
        "decisions": {"A": D.EXCLUDED, "B": D.ADMISSIBLE, "C": D.EXCLUDED},
        "plausible": ("S1", "S2"),
    },
    "case_d05_3_regression.json": {
        "robust": ("A", "B", "D"),
        "effective": ("A", "B", "D"),
        "decisions": {"A": D.ADMISSIBLE, "B": D.ADMISSIBLE, "C": D.EXCLUDED, "D": D.ADMISSIBLE},
        "plausible": ("X1", "X2"),
    },
    "case_conditional.json": {
        "robust": ("P1",),
        "effective": ("P1",),
        "decisions": {"P1": D.ADMISSIBLE, "P2": D.EXCLUDED, "P3": D.UNSUPPORTED},
        "plausible": ("S1", "S2"),
    },
    "case_governance_caution.json": {
        "robust": ("G1", "G2", "G3", "G4"),
        "effective": ("G1", "G3"),
        "decisions": {"G1": D.ADMISSIBLE, "G2": D.EXCLUDED, "G3": D.ADMISSIBLE, "G4": D.EXCLUDED},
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
    assert result.effective_admissible_ids == expected["effective"]
    assert {c.plan_id: c.decision for c in result.candidates} == expected["decisions"]
    assert result.synthetic_notice.startswith("ARTIFICIAL")
    assert result.delivery_eligible is True  # fixture contract uses C2


def test_d05_2_failing_states_are_the_hand_worked_ones() -> None:
    result = evaluate(case_dict("case_d05_2_robust.json"))
    fails = {
        (c.plan_id, e.component_id, e.state_id)
        for c in result.candidates
        for e in c.clause_evaluations
        if e.result.value == "FAIL"
    }
    assert fails == {("A", "zone-a-b2", "S2"), ("C", "zone-c-b4", "S1")}
