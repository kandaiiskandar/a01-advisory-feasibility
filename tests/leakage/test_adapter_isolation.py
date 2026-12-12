"""Adapter-side isolation (P3.6; A008 s.5, s.16; LK01, LK05).

Static: ``src/a01/adapters`` imports only public solver-facing modules (B0 only in
``solvers.py``), never the verifier, evaluation, protected or administrative schemas, generators
or the oracle; it contains no protected identifiers; file and process access is confined to the
named hardware/model-register/child-process functions.
Runtime: the prompt is exactly the public payload plus a fixed, case-independent block.

These are STATIC and in-process checks. They do NOT establish runtime isolation; UR05
(process-level isolation) remains mandatory before held-out or experimental use (P3.7).
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from a01.adapters.prompting import OUTPUT_FORMAT_INSTRUCTIONS, MockPlainTemplate, format_prompt
from a01.representations import load_config, transform
from a01_testkit import ROOT
from verification_kit import c2, caution_case, utility_case

pytestmark = pytest.mark.leakage
ADAPTERS = sorted((ROOT / "src" / "a01" / "adapters").glob("*.py"))
ALLOWED_A01 = {
    "a01.adapters",
    "a01.domain.base",
    "a01.domain.case",
    "a01.domain.contract",
    "a01.representations.base",
    # public solver instruction blocks only (A010 s.6: the output block follows the payload's
    # instruction version); the same text is already part of every solver payload
    "a01.representations.instructions",
}
B0_ONLY = {"a01.baselines.b0"}
FORBIDDEN = {
    "reference_oracle", "a01.verification", "a01.evaluation", "a01.experiments",
    "a01.domain.reference", "a01.domain.administration", "a01.domain.annotations",
    "a01.generators", "a01.contracts",
}  # fmt: skip
IO_ALLOWED = {
    "hardware.py": {"open", "run"},  # /proc/cpuinfo or sysctl (CPU brand only)
    "models.py": {"read_text"},  # the model register config
    "resources.py": {"Popen"},  # measure_child_process (disposable workloads)
}
IO_CALLS = {"open", "read_text", "read_bytes", "write_text", "write_bytes", "getenv", "listdir",
            "glob", "rglob", "iterdir", "walk", "run", "Popen", "urlopen", "request"}  # fmt: skip
SHORTCUT = re.compile(
    r"seed|famil|template_group|parent_group|partition|canary|gold|oracle|expected_|"
    r"reference_utility|acceptable_pattern|useful_ids|hard_eligible|A01S-|"
    r"^S(0[1-9]|1[0-2])$|^K[123]$",
    re.IGNORECASE,
)
# The decoding seed of InferenceConfig (A008 s.5) is a declared inference parameter, not a
# dataset or generator seed; it is the only allowed match.
DECODING_SEED = {"seed", "SAMPLING requires a declared temperature and seed"}
NETWORK = re.compile(r"\b(socket|urllib|requests|httpx|http\.client|huggingface|hf_hub)\b")


def _imports(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


def _matches(name: str, targets: set[str]) -> bool:
    return any(name == t or name.startswith(f"{t}.") for t in targets)


def test_adapter_package_is_present() -> None:
    assert {p.name for p in ADAPTERS} >= {
        "__init__.py", "base.py", "solvers.py", "models.py", "prompting.py", "tokenization.py",
        "resources.py", "hardware.py",
    }  # fmt: skip


@pytest.mark.parametrize("path", ADAPTERS, ids=lambda p: p.name)
def test_adapter_imports_are_allowlisted(path: Path) -> None:
    imported = _imports(path)
    allowed = ALLOWED_A01 | (B0_ONLY if path.name == "solvers.py" else set())
    a01 = {i for i in imported if i == "a01" or i.startswith("a01.")}
    assert {i for i in a01 if not _matches(i, allowed)} == set()
    assert {i for i in imported if _matches(i, FORBIDDEN)} == set()


@pytest.mark.parametrize("path", ADAPTERS, ids=lambda p: p.name)
def test_adapter_io_is_confined(path: Path) -> None:
    calls: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            if name in IO_CALLS:
                calls.add(name)
        if isinstance(node, ast.Attribute) and node.attr == "environ":
            calls.add("environ")
    assert calls <= IO_ALLOWED.get(path.name, set())
    assert "os.system" not in path.read_text(encoding="utf-8")


@pytest.mark.parametrize("path", ADAPTERS, ids=lambda p: p.name)
def test_adapters_have_no_network_or_model_download_code(path: Path) -> None:
    code = "\n".join(
        line for line in path.read_text(encoding="utf-8").splitlines()
        if line.lstrip().startswith(("import ", "from "))
    )  # fmt: skip
    assert NETWORK.search(code) is None


@pytest.mark.parametrize("path", ADAPTERS, ids=lambda p: p.name)
def test_adapters_contain_no_protected_identifiers(path: Path) -> None:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docstrings = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        first = body[0] if isinstance(body, list) and body else None
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
            docstrings.add(id(first.value))
    tokens = set()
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
    assert sorted(t for t in tokens - DECODING_SEED if SHORTCUT.search(t)) == []


def test_output_block_has_no_protected_tokens() -> None:
    for word in re.findall(r"[A-Za-z0-9_\-]+", OUTPUT_FORMAT_INSTRUCTIONS):
        assert SHORTCUT.search(word) is None, word


@pytest.mark.parametrize("rep", ["t0_v0_1.json", "t1_v0_1.json", "t2_v0_1.json", "t3_v0_1.json"])
def test_prompt_adds_only_the_fixed_block_to_the_public_payload(rep: str) -> None:
    template = MockPlainTemplate()
    extras = set()
    for case in (caution_case(), utility_case()):
        result = transform(case, c2(), load_config(ROOT / "configs" / "representations" / rep))
        assert result.payload is not None
        prompt = format_prompt(result.payload, template)
        extras.add(prompt.text.replace(result.payload.solver_text(), "<PAYLOAD>", 1))
    assert extras == {f"<|user|>\n<PAYLOAD>\n\n{OUTPUT_FORMAT_INSTRUCTIONS}\n<|assistant|>\n"}


def test_static_checker_negative_control(tmp_path: Path) -> None:
    bad = tmp_path / "bad.py"
    bad.write_text(
        "from a01.verification.verifier import verify\nfrom a01.domain.reference import X\n"
        "import urllib.request\ncanary = open('x').read()\n",
        encoding="utf-8",
    )
    imported = _imports(bad)
    assert {i for i in imported if _matches(i, FORBIDDEN)} == {
        "a01.verification.verifier", "a01.domain.reference",
    }  # fmt: skip
    assert NETWORK.search(bad.read_text(encoding="utf-8"))
    assert SHORTCUT.search("canary")
