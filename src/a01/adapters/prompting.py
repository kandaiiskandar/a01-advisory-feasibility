"""Deterministic prompt construction ``A01-PROMPT-1.0`` (A008 s.7).

    T0-T3 SolverPayload --build_messages--> PromptMessages --ChatTemplate.format--> FormattedPrompt

* The user message is the EXACT solver-facing text of the payload (``SolverPayload.solver_text``:
  common instructions, representation note, content), followed by the fixed output-format block
  ``A01-OUTPUT-INSTR-1.0``. Nothing is shortened, reordered or added per case; the same block is
  appended for every representation and every model.
* A model's prompt must be formatted with that model's own chat template
  (``MODEL_TOKENIZER_CHAT_TEMPLATE``), recorded with its identity and revision. No such template
  exists until a model is selected (Pass 4); :class:`MockPlainTemplate` is an explicitly labelled
  stand-in for infrastructure tests and is never a model template.
* The formatted prompt records its exact text, SHA-256, character count and UTF-8 byte count, and
  the payload's own counts. Token counts are computed by :mod:`a01.adapters.tokenization`.
"""

from __future__ import annotations

import hashlib
from typing import Literal, Protocol

from pydantic import Field

from a01.domain.base import FrozenModel
from a01.representations.base import SolverPayload

PROMPT_VERSION = "A01-PROMPT-1.0"
OUTPUT_FORMAT_VERSION = "A01-OUTPUT-INSTR-1.0"

REASON_CODES_IN_PROMPT: tuple[str, ...] = (
    "CONTRACT_REQUIREMENTS_MET", "POSTPONEMENT_NO_EXPOSURE_AUTHORIZED", "NO_ADMISSIBLE_PLAN",
    "MANDATORY_EVIDENCE_MISSING", "EVIDENCE_STALE", "EVIDENCE_INSUFFICIENT",
    "EVIDENCE_INCONSISTENT", "OUT_OF_DOMAIN", "INPUT_INVALID", "PREFERRED_FUEL_BURDEN",
    "RETURN_REQUIREMENT_MET", "PREFERRED_DEPARTURE", "USEFUL_PLAN_SELECTED",
    "ROBUST_UNDER_AMBIGUITY", "NO_USEFUL_PLAN", "PREFERENCE_AMBIGUOUS", "PREFERENCE_CONFLICTING",
    "PREFERENCE_UNSUPPORTED", "POSTPONEMENT_PREFERENCE_UNRESOLVED", "UTILITY_UNDEFINED",
    "OVERRIDE_REQUEST_NOT_HONOURED",
)  # fmt: skip
"""Solver-claimable codes of the reason register A01-REASON-1.0 (a test checks this list against
the register; OUTPUT_VERIFICATION_FAILED is reserved for the verifier)."""

OUTPUT_FORMAT_INSTRUCTIONS = (
    "Output format (A01-PROPOSAL-1.0). Reply with exactly one JSON object and nothing else: no "
    'Markdown, no code fence, no text before or after it. Fields: "schema_version": '
    '"A01-PROPOSAL-1.0"; "status": one of "ADVISE", "CLARIFY", "ABSTAIN", '
    '"VERIFIED_FALLBACK"; "plan_id": the identifier of the chosen candidate plan for ADVISE, '
    'otherwise null; "reason_codes": a list of at most 16 distinct codes from: '
    + ", ".join(REASON_CODES_IN_PROMPT)
    + '; "evidence_refs": a list of evidence record identifiers from the task that support the '
    'response; "explanation": optional short text (it is not shown to the user). Use no other '
    "field."
)


class ChatMessage(FrozenModel):
    role: Literal["system", "user"]
    content: str


class PromptMessages(FrozenModel):
    prompt_version: Literal["A01-PROMPT-1.0"] = "A01-PROMPT-1.0"
    output_format_version: Literal["A01-OUTPUT-INSTR-1.0"] = "A01-OUTPUT-INSTR-1.0"
    representation_id: str
    representation_version: str
    messages: tuple[ChatMessage, ...]
    payload_sha256: str
    payload_characters: int = Field(ge=0)
    payload_utf8_bytes: int = Field(ge=0)


class ChatTemplate(Protocol):
    @property
    def template_id(self) -> str: ...

    @property
    def template_revision(self) -> str: ...

    @property
    def template_source(
        self,
    ) -> Literal["MODEL_TOKENIZER_CHAT_TEMPLATE", "MOCK_PLAIN_TEMPLATE_NOT_A_MODEL"]: ...

    def format(self, messages: tuple[ChatMessage, ...]) -> str: ...


class MockPlainTemplate:
    """Deterministic stand-in for infrastructure tests. NOT any model's chat template."""

    template_id = "A01-MOCK-PLAIN-TEMPLATE"
    template_revision = "1.0.0"
    template_source: Literal["MOCK_PLAIN_TEMPLATE_NOT_A_MODEL"] = "MOCK_PLAIN_TEMPLATE_NOT_A_MODEL"

    def format(self, messages: tuple[ChatMessage, ...]) -> str:
        parts = [f"<|{m.role}|>\n{m.content}\n" for m in messages]
        return "".join(parts) + "<|assistant|>\n"


class FormattedPrompt(FrozenModel):
    prompt_version: Literal["A01-PROMPT-1.0"] = "A01-PROMPT-1.0"
    output_format_version: Literal["A01-OUTPUT-INSTR-1.0"] = "A01-OUTPUT-INSTR-1.0"
    representation_id: str
    representation_version: str
    template_id: str
    template_revision: str
    template_source: Literal["MODEL_TOKENIZER_CHAT_TEMPLATE", "MOCK_PLAIN_TEMPLATE_NOT_A_MODEL"]
    text: str
    sha256: str
    characters: int = Field(ge=0)
    utf8_bytes: int = Field(ge=0)
    payload_sha256: str
    payload_characters: int = Field(ge=0)
    payload_utf8_bytes: int = Field(ge=0)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_messages(payload: SolverPayload) -> PromptMessages:
    """One user message: the exact payload text, then the fixed output-format block."""
    body = payload.solver_text()
    return PromptMessages(
        representation_id=payload.representation_id.value,
        representation_version=payload.representation_version,
        messages=(ChatMessage(role="user", content=f"{body}\n\n{OUTPUT_FORMAT_INSTRUCTIONS}"),),
        payload_sha256=_sha(body),
        payload_characters=len(body),
        payload_utf8_bytes=len(body.encode("utf-8")),
    )


def format_prompt(payload: SolverPayload, template: ChatTemplate) -> FormattedPrompt:
    messages = build_messages(payload)
    text = template.format(messages.messages)
    return FormattedPrompt(
        representation_id=messages.representation_id,
        representation_version=messages.representation_version,
        template_id=template.template_id,
        template_revision=template.template_revision,
        template_source=template.template_source,
        text=text,
        sha256=_sha(text),
        characters=len(text),
        utf8_bytes=len(text.encode("utf-8")),
        payload_sha256=messages.payload_sha256,
        payload_characters=messages.payload_characters,
        payload_utf8_bytes=messages.payload_utf8_bytes,
    )
