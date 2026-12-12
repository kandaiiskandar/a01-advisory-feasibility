"""A01-PROMPT-1.0, A01-TOKEN-1.0, A01-CONTEXT-1.0 (A008 s.7-8)."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from a01.adapters.prompting import (
    OUTPUT_FORMAT_INSTRUCTIONS,
    REASON_CODES_IN_PROMPT,
    ChatMessage,
    MockPlainTemplate,
    build_messages,
    format_prompt,
)
from a01.adapters.tokenization import (
    ArtificialMockTokenizer,
    TokenCount,
    check_context,
    count_tokens,
)
from a01.representations import load_config, transform
from a01.representations.base import SolverPayload
from a01.verification.reason_codes import REGISTER as REASON_REGISTER
from a01_testkit import ROOT
from verification_kit import c2, caution_case, utility_case

pytestmark = pytest.mark.unit
REPR = ROOT / "configs" / "representations"
CONFIGS = ("t0_v0_1.json", "t1_v0_1.json", "t2_v0_1.json", "t3_v0_1.json")


def _payload(name: str, case_fn: object = caution_case) -> SolverPayload:
    result = transform(case_fn(), c2(), load_config(REPR / name))  # type: ignore[operator]
    assert result.payload is not None
    return result.payload


@pytest.mark.parametrize("name", CONFIGS)
def test_prompt_preserves_the_exact_payload_text(name: str) -> None:
    payload = _payload(name)
    body = payload.solver_text()
    messages = build_messages(payload)
    assert len(messages.messages) == 1
    content = messages.messages[0].content
    assert content == body + "\n\n" + OUTPUT_FORMAT_INSTRUCTIONS
    assert content.startswith(body)  # nothing reordered, shortened or inserted before it
    prompt = format_prompt(payload, MockPlainTemplate())
    assert body in prompt.text
    assert prompt.text.count(body) == 1
    assert prompt.payload_sha256 == hashlib.sha256(body.encode("utf-8")).hexdigest()
    assert (prompt.payload_characters, prompt.payload_utf8_bytes) == (
        len(body), len(body.encode("utf-8")),
    )  # fmt: skip


@pytest.mark.parametrize("name", CONFIGS)
def test_prompt_is_deterministic_and_counts_are_exact(name: str) -> None:
    a = format_prompt(_payload(name), MockPlainTemplate())
    b = format_prompt(_payload(name), MockPlainTemplate())
    assert a == b
    assert a.sha256 == hashlib.sha256(a.text.encode("utf-8")).hexdigest()
    assert (a.characters, a.utf8_bytes) == (len(a.text), len(a.text.encode("utf-8")))
    assert a.template_source == "MOCK_PLAIN_TEMPLATE_NOT_A_MODEL"
    assert a.representation_id == name[:2].upper()


def test_prompt_hash_changes_with_the_case() -> None:
    a = format_prompt(_payload("t1_v0_1.json"), MockPlainTemplate())
    b = format_prompt(_payload("t1_v0_1.json", utility_case), MockPlainTemplate())
    assert a.sha256 != b.sha256


def test_utf8_bytes_differ_from_characters_for_non_ascii_text() -> None:
    template = MockPlainTemplate()
    text = template.format((ChatMessage(role="user", content="Saya tidak mahu — tangguh"),))
    assert len(text.encode("utf-8")) == len(text) + 2  # one em dash = 3 bytes, 1 character


def test_output_format_lists_exactly_the_solver_claimable_register_codes() -> None:
    claimable = {c for c in REASON_REGISTER if c != "OUTPUT_VERIFICATION_FAILED"}
    assert set(REASON_CODES_IN_PROMPT) == claimable
    assert len(REASON_CODES_IN_PROMPT) == len(set(REASON_CODES_IN_PROMPT)) == 21
    for code in REASON_CODES_IN_PROMPT:
        assert re.search(rf"\b{code}\b", OUTPUT_FORMAT_INSTRUCTIONS)
    assert "OUTPUT_VERIFICATION_FAILED" not in OUTPUT_FORMAT_INSTRUCTIONS


def test_output_format_names_the_common_schema_fields() -> None:
    for field in ("schema_version", "status", "plan_id", "reason_codes", "evidence_refs",
                  "explanation", "A01-PROPOSAL-1.0", "VERIFIED_FALLBACK"):  # fmt: skip
        assert field in OUTPUT_FORMAT_INSTRUCTIONS


# ----------------------------------------------------------------------- tokens ----
def test_no_tokenizer_means_no_count() -> None:
    count = count_tokens("some prompt", None)
    assert (count.value, count.status) == (None, "UNAVAILABLE_NO_TOKENIZER")
    assert not count.is_model_tokens
    assert count_tokens(None, ArtificialMockTokenizer()).status == "NOT_APPLICABLE_NO_PROMPT"


def test_artificial_tokens_are_labelled_and_never_model_tokens() -> None:
    count = count_tokens("a b  c\nd", ArtificialMockTokenizer())
    assert (count.value, count.status) == (4, "ARTIFICIAL_MOCK_NOT_MODEL_TOKENS")
    assert count.tokenizer_id == "A01-ARTIFICIAL-MOCK-TOKENIZER"
    assert not count.is_model_tokens


def test_token_count_invariants() -> None:
    with pytest.raises(ValidationError):
        TokenCount(value=3, status="UNAVAILABLE_NO_TOKENIZER")
    with pytest.raises(ValidationError):
        TokenCount(value=None, status="MEASURED_MODEL_TOKENIZER")
    with pytest.raises(ValidationError):
        TokenCount(value=3, status="MEASURED_MODEL_TOKENIZER")  # tokenizer not named
    with pytest.raises(ValidationError):
        TokenCount(value=-1, status="ARTIFICIAL_MOCK_NOT_MODEL_TOKENS")


# ---------------------------------------------------------------------- context ----
def _tokens(n: int) -> TokenCount:
    return TokenCount(value=n, status="ARTIFICIAL_MOCK_NOT_MODEL_TOKENS")


@pytest.mark.parametrize(
    ("prompt", "budget", "capacity", "status", "by"),
    [
        (100, None, 100, "WITHIN_CAPACITY", None),  # equality fits
        (101, None, 100, "CONTEXT_CAPACITY_EXCEEDED", "INPUT"),
        (90, 10, 100, "WITHIN_CAPACITY", None),
        (90, 11, 100, "CONTEXT_CAPACITY_EXCEEDED", "INPUT_PLUS_GENERATION_BUDGET"),
        (101, 50, 100, "CONTEXT_CAPACITY_EXCEEDED", "INPUT"),
    ],
)
def test_context_check_boundaries(
    prompt: int, budget: int | None, capacity: int, status: str, by: str | None
) -> None:
    check = check_context(_tokens(prompt), budget, capacity, "ARTIFICIAL_MOCK_DECLARATION")
    assert (check.status, check.exceeded_by) == (status, by)


def test_context_check_is_undetermined_without_tokenizer_or_capacity() -> None:
    none = TokenCount(value=None, status="UNAVAILABLE_NO_TOKENIZER")
    assert check_context(none, 10, 100, "MODEL_MANIFEST").status == "UNDETERMINED_NO_TOKENIZER"
    assert check_context(_tokens(5), 10, None, None).status == "UNDETERMINED_NO_DECLARED_CAPACITY"
    na = TokenCount(value=None, status="NOT_APPLICABLE_NO_PROMPT")
    assert check_context(na, None, None, None).status == "NOT_APPLICABLE_NO_PROMPT"


def test_prompt_module_never_truncates(tmp_path: Path) -> None:
    """Static negative control: no slicing of prompt or payload text in prompt construction."""
    src = (ROOT / "src" / "a01" / "adapters" / "prompting.py").read_text(encoding="utf-8")
    assert not re.search(r"(text|body|content)\[[^\]]*:", src)
    assert "truncat" not in src.lower().replace("nothing is shortened", "")
