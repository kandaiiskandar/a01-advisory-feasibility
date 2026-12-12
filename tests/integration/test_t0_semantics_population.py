"""T0-SEM over the development population (smoke_v1 rebuilt + every committed case fixture).

1. Every unmutated T0 narrative passes the relation-sensitive check (no problem).
2. Systematic mutation families are applied to EVERY eligible statement of every case; each
   mutant must be detected with the family's category. The families are hand-specified relation
   changes (A008 s.3): before/after reversal, half-open -> inclusive, required value negation,
   antecedent/consequent swap, unscheduled Delay exposure negation, evidence-variable swap.
DEVELOPMENT EVIDENCE ONLY: controlled grammar, not unrestricted natural language.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterator

import pytest

import build_smoke_dataset as build
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.evaluation.t0_semantics import RelationCategory, check_t0_semantics
from a01.representations import load_config, transform
from a01.representations.base import SolverPayload
from a01_testkit import ROOT

pytestmark = pytest.mark.integration
C = RelationCategory
CASE_FIXTURES = sorted(
    p
    for d in ("p3_1_r1", "p3_2", "p3_6")
    for p in (ROOT / "tests" / "fixtures" / d).glob("case_*.json")
)


@pytest.fixture(scope="module")
def population(
    tmp_path_factory: pytest.TempPathFactory,
) -> list[tuple[AdvisoryCase, SolverPayload]]:
    root = tmp_path_factory.mktemp("smoke_t0sem")
    build.build(root, git_identity=("0" * 40, False))
    docs = (root / "data/synthetic/smoke_v1/cases.jsonl").read_text(encoding="utf-8").splitlines()
    docs += [p.read_text(encoding="utf-8") for p in CASE_FIXTURES]
    contract = _contract()
    cfg = load_config(ROOT / "configs" / "representations" / "t0_v0_1.json")
    out = []
    for doc in docs:
        case = AdvisoryCase.model_validate_json(doc)
        result = transform(case, contract, cfg)
        assert result.payload is not None, case.case_id
        out.append((case, result.payload))
    return out


def _contract() -> SyntheticContractSpec:
    path = ROOT / "configs" / "contracts" / "sc_syn_fixture_v2.json"
    return SyntheticContractSpec.model_validate_json(path.read_text(encoding="utf-8"))


def test_every_unmutated_narrative_passes(
    population: list[tuple[AdvisoryCase, SolverPayload]],
) -> None:
    assert len(population) == 35 + len(CASE_FIXTURES)
    contract = _contract()
    failing = {
        case.case_id: check_t0_semantics(case, contract, payload).problems[:3]
        for case, payload in population
        if check_t0_semantics(case, contract, payload).problems
    }
    assert failing == {}


TS = r"\d{4}-\d{2}-\d{2}T[0-9:]{8}[+-]\d{2}:\d{2}"


def _mutants(narrative: str) -> Iterator[tuple[str, RelationCategory, str]]:
    lines = narrative.split("\n")
    evidence_vars: list[tuple[int, str]] = []
    for i, line in enumerate(lines):

        def variant(new: str, i: int = i) -> str:
            return "\n".join([*lines[:i], new, *lines[i + 1 :]])

        trip = re.match(rf"^(Candidate \S+ trip: departs )({TS}), returns ({TS})(,.*)$", line)
        if trip and trip.group(2) != trip.group(3):
            g = trip.groups()
            yield "trip-reversal", C.TEMPORAL, variant(f"{g[0]}{g[2]}, returns {g[1]}{g[3]}")
        ev = re.match(rf"^(Evidence record \S+ reports variable )(\S+)(.* valid from )({TS})"
                      rf"( until )({TS})( \(exclusive\).*)$", line)  # fmt: skip
        if ev:
            g = ev.groups()
            evidence_vars.append((i, g[1]))
            if g[3] != g[5]:
                yield (
                    "interval-reversal",
                    C.TEMPORAL,
                    variant(f"{g[0]}{g[1]}{g[2]}{g[5]}{g[4]}{g[3]}{g[6]}"),
                )
            yield "closure", C.TEMPORAL, variant(line.replace("(exclusive)", "(inclusive)"))
        if line.startswith("Contract component ") and line.endswith(" to equal 1."):
            yield "required-negation", C.NEGATION, variant(line[: -len("1.")] + "0.")
        cond = re.match(r"^(.*if antecedent attribute )(\S+)( is true, it requires variables )"
                        r"(\S+)( to equal 1\.)$", line)  # fmt: skip
        if cond:
            g = cond.groups()
            yield "conditional-swap", C.CONDITIONAL, variant(f"{g[0]}{g[3]}{g[2]}{g[1]}{g[4]}")
        if line.endswith("trip: null (it authorizes no exposure)."):
            yield (
                "delay-exposure",
                C.UNSCHEDULED_DELAY,
                variant(line.replace("authorizes no exposure", "authorizes exposure")),
            )
    pairs = [(a, b) for a in evidence_vars for b in evidence_vars if a[1] < b[1]][:1]
    for (i, va), (j, vb) in pairs:
        swapped = list(lines)
        swapped[i] = lines[i].replace(f"reports variable {va} ", f"reports variable {vb} ")
        swapped[j] = lines[j].replace(f"reports variable {vb} ", f"reports variable {va} ")
        yield "evidence-variable-swap", C.EVIDENCE_BINDING, "\n".join(swapped)


def test_systematic_relation_mutations_are_all_detected(
    population: list[tuple[AdvisoryCase, SolverPayload]],
) -> None:
    contract = _contract()
    applied: Counter[str] = Counter()
    missed: list[str] = []
    for case, payload in population:
        assert payload.narrative is not None
        for family, category, narrative in _mutants(payload.narrative):
            applied[family] += 1
            mutated = payload.model_copy(update={"narrative": narrative})
            report = check_t0_semantics(case, contract, mutated)
            if category not in report.categories:
                missed.append(f"{case.case_id}:{family}")
    assert missed == []
    # every family is exercised on the population (counts are structural, not outcomes)
    assert set(applied) == {
        "trip-reversal", "interval-reversal", "closure", "required-negation",
        "conditional-swap", "delay-exposure", "evidence-variable-swap",
    }  # fmt: skip
