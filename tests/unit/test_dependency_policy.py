"""AC00.2 / AC00.6: locked environment contains the DR09 stack and no model/inference stack.

DR12: actual model choices are pending (D05 Pass 4) and no weights/downloads are authorized,
so no model, tokenizer, inference-runtime or hosted-LLM client library may be declared or locked
until the researcher authorizes it.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.unit

PROHIBITED = frozenset(
    {
        "torch", "tensorflow", "jax", "jaxlib", "flax", "keras",
        "transformers", "accelerate", "huggingface-hub", "safetensors", "tokenizers",
        "sentencepiece", "tiktoken", "optimum", "peft", "bitsandbytes", "auto-gptq",
        "llama-cpp-python", "vllm", "sglang", "mlx", "mlx-lm", "onnxruntime",
        "ctranslate2", "gguf", "ollama", "openai", "anthropic", "litellm",
        "langchain", "langchain-core", "llama-index",
    }
)  # fmt: skip

REQUIRED_RUNTIME = frozenset({"pydantic", "psutil"})
REQUIRED_DEV = frozenset({"pytest", "hypothesis", "ruff", "mypy"})


def _normalize(name: str) -> str:
    """PEP 503 name normalization."""
    return re.sub(r"[-_.]+", "-", name).lower()


def _requirement_name(req: str) -> str:
    match = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", req)
    assert match, req
    return _normalize(match.group(1))


def _load_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as fh:
        return tomllib.load(fh)


@pytest.fixture(scope="module")
def pyproject(repo_root: Path) -> dict[str, Any]:
    return _load_toml(repo_root / "pyproject.toml")


@pytest.fixture(scope="module")
def locked_names(repo_root: Path) -> set[str]:
    lock = _load_toml(repo_root / "uv.lock")
    return {_normalize(pkg["name"]) for pkg in lock["package"]}


def test_declared_dependencies_are_dr09_stack(pyproject: dict[str, Any]) -> None:
    runtime = {_requirement_name(r) for r in pyproject["project"]["dependencies"]}
    dev = {_requirement_name(r) for r in pyproject["dependency-groups"]["dev"]}
    assert runtime >= REQUIRED_RUNTIME
    assert dev >= REQUIRED_DEV


def test_no_model_or_inference_library_declared(pyproject: dict[str, Any]) -> None:
    declared = {_requirement_name(r) for r in pyproject["project"]["dependencies"]}
    for group in pyproject.get("dependency-groups", {}).values():
        declared |= {_requirement_name(r) for r in group if isinstance(r, str)}
    for extra in pyproject["project"].get("optional-dependencies", {}).values():
        declared |= {_requirement_name(r) for r in extra}
    assert declared & PROHIBITED == set()


def test_no_model_or_inference_library_locked(locked_names: set[str]) -> None:
    assert locked_names & PROHIBITED == set()
    assert locked_names >= REQUIRED_RUNTIME | REQUIRED_DEV


def test_python_pinned_to_3_12(repo_root: Path, pyproject: dict[str, Any]) -> None:
    assert pyproject["project"]["requires-python"] == ">=3.12,<3.13"
    pinned = (repo_root / ".python-version").read_text(encoding="utf-8").strip()
    assert re.fullmatch(r"3\.12\.\d+", pinned)
