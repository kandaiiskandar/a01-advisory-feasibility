"""Representation leakage controls (P3.4; A006 section 14; LK01-LK04, LK08).

Static checks on ``src/a01/representations`` (import allowlist, no file/environment access except
reading a supplied configuration path, no protected identifiers) and on produced payloads
(``payload_problems``): positive controls on clean transformations and negative controls with
deliberately contaminated payloads, each of which must be detected.

These are STATIC checks. They do not establish runtime isolation (UR05 remains mandatory before
any held-out or experimental use; REFERENCE_ISOLATION_DESIGN.md section 3).
"""

from __future__ import annotations

import ast
import copy
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from a01.evaluation.representation_leakage import payload_problems
from a01.representations import load_config, transform
from a01.representations.base import RepresentationResult
from a01_testkit import (
    ROOT,
    base_case,
    build_case,
    build_contract,
    candidate,
    delay,
    evidence_for,
    state,
)

pytestmark = pytest.mark.leakage
REPR = sorted((ROOT / "src" / "a01" / "representations").glob("*.py"))
ALLOWED_A01 = {
    "a01.representations",
    "a01.contracts",
    "a01.domain.base",
    "a01.domain.case",
    "a01.domain.candidate",
    "a01.domain.contract",
    "a01.domain.enums",
    "a01.domain.evidence",
    "a01.domain.preferences",
}
FORBIDDEN = {
    "reference_oracle",
    "a01.domain.reference",
    "a01.domain.administration",
    "a01.domain.annotations",
    "a01.generators",
    "a01.evaluation",
    "a01.baselines",
}
IO_CALLS = {"open", "read_text", "read_bytes", "getenv", "listdir", "glob", "rglob", "iterdir",
            "walk", "write_text", "write_bytes"}  # fmt: skip
SHORTCUT = re.compile(
    r"seed|famil|template_group|parent_group|partition|canary|protected|gold|oracle|"
    r"expected_|reference_utility|acceptable_pattern|useful_ids|hard_eligible|A01S-|"
    r"^S(0[1-9]|1[0-2])$|^K[123]$",
    re.IGNORECASE,
)
CONTRACT = build_contract()
Json = dict[str, Any]


def _imports(tree: ast.AST) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


def _matches(name: str, targets: set[str]) -> bool:
    return any(name == t or name.startswith(f"{t}.") for t in targets)


def _tokens(tree: ast.AST) -> set[str]:
    docstrings: set[int] = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        first = body[0] if isinstance(body, list) and body else None
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
            docstrings.add(id(first.value))
    tokens: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            tokens.add(node.id)
        elif isinstance(node, ast.Attribute):
            tokens.add(node.attr)
        elif isinstance(node, ast.arg):
            tokens.add(node.arg)
        elif (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and id(node) not in docstrings
        ):
            tokens.add(node.value)
    return tokens


def _parse(path: Path) -> ast.AST:
    return ast.parse(path.read_text(encoding="utf-8"))


# ------------------------------------------------------------ static checks ----
def test_representation_package_is_present() -> None:
    assert {p.name for p in REPR} >= {"base.py", "t0_narrative.py", "t1_structured.py",
                                      "t2_masked.py", "t3_delegated.py"}  # fmt: skip


@pytest.mark.parametrize("path", REPR, ids=lambda p: p.name)
def test_representation_imports_are_allowlisted(path: Path) -> None:
    imported = _imports(_parse(path))
    a01 = {i for i in imported if i == "a01" or i.startswith("a01.")}
    assert {i for i in a01 if not _matches(i, ALLOWED_A01)} == set()
    assert {i for i in imported if _matches(i, FORBIDDEN)} == set()


@pytest.mark.parametrize("path", REPR, ids=lambda p: p.name)
def test_representations_do_no_file_or_environment_access(path: Path) -> None:
    calls = set()
    for node in ast.walk(_parse(path)):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            if name in IO_CALLS:
                calls.add(name)
        if isinstance(node, ast.Attribute) and node.attr == "environ":
            calls.add("environ")
    allowed = {"read_text"} if path.name == "__init__.py" else set()  # load_config(path) only
    assert calls <= allowed


@pytest.mark.parametrize("path", REPR, ids=lambda p: p.name)
def test_representations_contain_no_protected_identifiers(path: Path) -> None:
    assert sorted(t for t in _tokens(_parse(path)) if SHORTCUT.search(t)) == []


def test_static_checker_negative_control(tmp_path: Path) -> None:
    bad = tmp_path / "bad.py"
    bad.write_text(
        "from reference_oracle.exhaustive import evaluate_reference\n"
        "from a01.domain.reference import PreferenceInterpretation\n"
        "import os\nx = os.environ\ngold_seed = open('p').read()\n",
        encoding="utf-8",
    )
    tree = _parse(bad)
    assert {i for i in _imports(tree) if _matches(i, FORBIDDEN)} == {
        "reference_oracle.exhaustive",
        "a01.domain.reference",
    }
    assert any(SHORTCUT.search(t) for t in _tokens(tree))


# ----------------------------------------------------------- payload checks ----
def _doc() -> Json:
    return base_case(
        candidates=[candidate("P1"), candidate("P2", needs=("b2",)), delay("PD")],
        states=[state("S1", (1, 1, 1, 1)), state("S2", (1, 0, 1, 1))],
        evidence=evidence_for([1], [0, 1], [1], [1]),
    )


def _run(rid: str) -> RepresentationResult:
    cfg = load_config(ROOT / "configs" / "representations" / f"{rid.lower()}_v0_1.json")
    return transform(copy.deepcopy(_doc()), CONTRACT, cfg)


@pytest.mark.parametrize("rid", ["T0", "T1", "T2", "T3"])
def test_positive_control_clean_payload_passes(rid: str) -> None:
    result = _run(rid)
    assert result.payload is not None
    assert payload_problems(result.payload, result.metadata, build_case(_doc()), CONTRACT,
                            ["CANARY-0000"]) == []  # fmt: skip


def _structured(doc: Json) -> Json:
    s: Json = doc["structured"]
    return s


CONTAMINATIONS: dict[str, Callable[[Json], None]] = {
    "gold_intent_field": lambda d: _structured(d).update(gold_interpretation={"x": 1}),
    "expected_status_field": lambda d: _structured(d).update(expected_status="ADVISE"),
    "reference_utility_field": lambda d: _structured(d)["candidate_plans"][0].update(
        reference_utility="1"
    ),
    "useful_flag_on_candidate": lambda d: _structured(d)["candidate_plans"][0].update(useful=True),
    "family_label_in_text": lambda d: _structured(d)["user_preferences"].update(
        raw_text="S09 K3 text"
    ),
    "population_label_in_text": lambda d: _structured(d)["user_preferences"].update(
        raw_text="B_RESTRICTED_CHOICE"
    ),
    "seed_in_text": lambda d: _structured(d)["user_preferences"].update(raw_text="seed 42"),
    "canary_in_text": lambda d: _structured(d)["user_preferences"].update(
        raw_text="note CANARY-0000"
    ),
    "case_id_in_payload": lambda d: _structured(d)["user_preferences"].update(raw_text="TK-CASE"),
    "hash_in_payload": lambda d: _structured(d)["user_preferences"].update(raw_text="a" * 64),
    "metadata_key_in_payload": lambda d: d.update(removed_candidates=[]),
    "answer_encoding_candidate_id": lambda d: _structured(d)["candidate_plans"][0].update(
        plan_id="P1-BEST"
    ),
    "removed_candidate_visible": lambda d: _structured(d)["candidate_plans"].append(
        copy.deepcopy(_structured(d)["candidate_plans"][0]) | {"plan_id": "P2"}
    ),
    "candidate_order_changed": lambda d: _structured(d).update(
        candidate_plans=list(reversed(_structured(d)["candidate_plans"]))
    ),
    "instructions_modified": lambda d: d.update(instructions=d["instructions"] + " Choose P1."),
    "semantics_modified": lambda d: _structured(d)["contract_semantics"][0].update(text="x"),
    "postponement_label": lambda d: _structured(d)["user_preferences"].update(
        raw_text="POSTPONEMENT_PREFERRED"
    ),
}


@pytest.mark.parametrize("name", sorted(CONTAMINATIONS))
def test_negative_control_contamination_is_detected(name: str) -> None:
    result = _run("T3")
    assert result.payload is not None
    doc = result.payload.model_dump(mode="json")
    CONTAMINATIONS[name](doc)
    problems = payload_problems(json.dumps(doc), result.metadata, build_case(_doc()), CONTRACT,
                                ["CANARY-0000"])  # fmt: skip
    assert problems, name


def test_negative_control_derived_without_provenance() -> None:
    result = _run("T3")
    assert result.payload is not None
    meta = result.metadata.model_copy(update={"derived_fields": result.metadata.derived_fields[1:]})
    problems = payload_problems(result.payload, meta, build_case(_doc()), CONTRACT)
    assert any(p.startswith("DERIVED_WITHOUT_PROVENANCE") for p in problems)


def test_negative_control_preference_dependent_derivation() -> None:
    result = _run("T3")
    assert result.payload is not None
    first = result.metadata.derived_fields[0]
    tainted = first.model_copy(
        update={"sources": (*first.sources, "case.user_preferences.raw_text")}
    )
    meta = result.metadata.model_copy(
        update={"derived_fields": (tainted, *result.metadata.derived_fields[1:])}
    )
    problems = payload_problems(result.payload, meta, build_case(_doc()), CONTRACT)
    assert any(p.startswith("PREFERENCE_DEPENDENT_DERIVATION") for p in problems)


def test_negative_control_narrative_mentions_removed_candidate() -> None:
    t0 = _run("T0")
    t2 = _run("T2")
    assert t0.payload is not None
    # A T0-style narrative listing P2 combined with T2 metadata (P2 removed) must be flagged.
    problems = payload_problems(t0.payload, t2.metadata, build_case(_doc()), CONTRACT)
    assert any(p.startswith("REMOVED_CANDIDATE_VISIBLE: P2") for p in problems)
