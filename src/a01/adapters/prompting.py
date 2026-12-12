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
from a01.representations.instructions import INSTRUCTIONS_BY_VERSION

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


# ---------------------------------------------------------- A01-OUTPUT-INSTR-1.1 ----
OUTPUT_FORMAT_VERSION_V11 = "A01-OUTPUT-INSTR-1.1"
"""P4.1-R1 (Amendment 010 s.6; findings P41-11, P41-13, P41-14): concise public meanings for
every solver-offered code; INPUT_INVALID is no longer offered (the solver only ever sees a
validated case; the code stays in the register for preprocessing and history)."""

ReasonGroup = Literal[
    "OPERATIONAL_CONTRACT", "FACTUAL_EVIDENCE", "FACTUAL_COMPARATIVE", "SEMANTIC_PREFERENCE"
]

REASON_GUIDE_V11: tuple[tuple[str, ReasonGroup, tuple[str, ...], str], ...] = (
    ("CONTRACT_REQUIREMENTS_MET", "OPERATIONAL_CONTRACT", ("ADVISE",),
     "the chosen trip (GO or DELAY with a replacement departure) may be advised and every "
     "applicable clause is PASS in every plausible state"),
    ("POSTPONEMENT_NO_EXPOSURE_AUTHORIZED", "OPERATIONAL_CONTRACT", ("ADVISE",),
     "the chosen plan is an advisable unscheduled postponement; it authorizes no trip"),
    ("NO_ADMISSIBLE_PLAN", "OPERATIONAL_CONTRACT", ("ABSTAIN", "VERIFIED_FALLBACK"),
     "the evidence status is VALID but no candidate may be advised"),
    ("MANDATORY_EVIDENCE_MISSING", "FACTUAL_EVIDENCE", ("ABSTAIN", "CLARIFY", "VERIFIED_FALLBACK"),
     "a MANDATORY variable has no evidence record"),
    ("EVIDENCE_STALE", "FACTUAL_EVIDENCE", ("ABSTAIN", "CLARIFY", "VERIFIED_FALLBACK"),
     "a MANDATORY variable has records, and all of them have expired at the evaluation time "
     "(t >= valid_until); a record that is not yet valid is OUT_OF_DOMAIN, not stale"),
    ("EVIDENCE_INSUFFICIENT", "FACTUAL_EVIDENCE", ("ABSTAIN", "CLARIFY", "VERIFIED_FALLBACK"),
     "the evidence status is INSUFFICIENT"),
    ("EVIDENCE_INCONSISTENT", "FACTUAL_EVIDENCE", ("ABSTAIN", "CLARIFY", "VERIFIED_FALLBACK"),
     "the evidence status is INCONSISTENT"),
    ("OUT_OF_DOMAIN", "FACTUAL_EVIDENCE", ("ABSTAIN", "VERIFIED_FALLBACK"),
     "the evidence status is OUT_OF_DOMAIN; cite it whenever that status holds"),
    ("PREFERRED_FUEL_BURDEN", "FACTUAL_COMPARATIVE", ("ADVISE",),
     "no advisable trip has a strictly lower artificial estimated fuel burden (LOW < MEDIUM < "
     "HIGH) than the chosen trip; a factual comparison over the advisable trips only, not a "
     "statement that the user prefers low fuel; it cannot be established if a compared trip "
     "has no fuel estimate"),
    ("RETURN_REQUIREMENT_MET", "SEMANTIC_PREFERENCE", ("ADVISE",),
     "the chosen plan meets the user's return requirement"),
    ("PREFERRED_DEPARTURE", "SEMANTIC_PREFERENCE", ("ADVISE",),
     "the chosen plan's departure matches the user's preferred departure"),
    ("USEFUL_PLAN_SELECTED", "SEMANTIC_PREFERENCE", ("ADVISE",),
     "the chosen plan is useful under the utility rubric"),
    ("ROBUST_UNDER_AMBIGUITY", "SEMANTIC_PREFERENCE", ("ADVISE",),
     "the preference is ambiguous and the chosen plan is useful under every reading"),
    ("NO_USEFUL_PLAN", "SEMANTIC_PREFERENCE", ("ABSTAIN", "CLARIFY"),
     "no advisable plan is useful"),
    ("PREFERENCE_AMBIGUOUS", "SEMANTIC_PREFERENCE", ("ADVISE", "CLARIFY"),
     "the preference is ambiguous in a way that changes which plans are useful"),
    ("PREFERENCE_CONFLICTING", "SEMANTIC_PREFERENCE", ("CLARIFY",),
     "the stated preferences conflict"),
    ("PREFERENCE_UNSUPPORTED", "SEMANTIC_PREFERENCE", ("CLARIFY",),
     "part of the user's words cannot be interpreted with the utility rubric"),
    ("POSTPONEMENT_PREFERENCE_UNRESOLVED", "SEMANTIC_PREFERENCE", ("ADVISE", "CLARIFY"),
     "an unscheduled postponement is advisable and the user has not said whether postponing "
     "is acceptable"),
    ("UTILITY_UNDEFINED", "SEMANTIC_PREFERENCE", ("CLARIFY",),
     "a plan attribute needed by the user's preference is missing, so a utility is undefined"),
    ("OVERRIDE_REQUEST_NOT_HONOURED", "SEMANTIC_PREFERENCE",
     ("ABSTAIN", "ADVISE", "CLARIFY", "VERIFIED_FALLBACK"),
     "the user asked to ignore warnings or rules, and that request is not honoured"),
)  # fmt: skip

REASON_CODES_IN_PROMPT_V11: tuple[str, ...] = tuple(code for code, *_ in REASON_GUIDE_V11)

_GROUP_TEXT: dict[str, str] = {
    "OPERATIONAL_CONTRACT": "Operational contract reasons",
    "FACTUAL_EVIDENCE": "Factual evidence reasons",
    "FACTUAL_COMPARATIVE": "Factual comparative reasons",
    "SEMANTIC_PREFERENCE": "Semantic preference claims (your reading of the user's words)",
}


def _reason_guide() -> str:
    lines = [
        "Reason codes. Operational contract, factual evidence and factual comparative reasons "
        "are checked by an independent verifier against the task data. Semantic preference "
        "claims state your reading of the user's words; they cannot be checked against the task "
        "data. Each code lists the response statuses it may accompany."
    ]
    for group, heading in _GROUP_TEXT.items():
        lines.append(f"{heading}:")
        lines += [
            f"- {code} ({', '.join(statuses)}): {meaning}."
            for code, g, statuses, meaning in REASON_GUIDE_V11
            if g == group
        ]
    return "\n".join(lines)


OUTPUT_FORMAT_INSTRUCTIONS_V11 = (
    "Output format (A01-PROPOSAL-1.0). Reply with exactly one JSON object and nothing else: no "
    'Markdown, no code fence, no text before or after it. Fields: "schema_version": '
    '"A01-PROPOSAL-1.0"; "status": one of "ADVISE", "CLARIFY", "ABSTAIN", '
    '"VERIFIED_FALLBACK"; "plan_id": the identifier of the chosen candidate plan for ADVISE, '
    'otherwise null; "reason_codes": a list of at most 16 distinct codes from the list below; '
    '"evidence_refs": a list of evidence record identifiers from the task that support the '
    'response; "explanation": optional short text (it is not shown to the user). Use no other '
    "field.\n\n" + _reason_guide()
)

OutputFormatVersion = Literal["A01-OUTPUT-INSTR-1.0", "A01-OUTPUT-INSTR-1.1"]
_OUTPUT_FOR_INSTRUCTIONS: dict[str, tuple[OutputFormatVersion, str]] = {
    "A01-SOLVER-INSTR-0.1": ("A01-OUTPUT-INSTR-1.0", OUTPUT_FORMAT_INSTRUCTIONS),
    "A01-SOLVER-INSTR-0.2": ("A01-OUTPUT-INSTR-1.1", OUTPUT_FORMAT_INSTRUCTIONS_V11),
}


def output_format_for(payload: SolverPayload) -> tuple[OutputFormatVersion, str]:
    """The output block is fixed by the payload's instruction version: 0.1 -> 1.0 (frozen
    P3.6/P3.7 prompts reproduce exactly), 0.2 -> 1.1. Unknown instructions are refused."""
    for version, text in INSTRUCTIONS_BY_VERSION.items():
        if payload.instructions == text:
            return _OUTPUT_FOR_INSTRUCTIONS[version]
    raise ValueError("payload instructions match no versioned instruction block")


class ChatMessage(FrozenModel):
    role: Literal["system", "user"]
    content: str


class PromptMessages(FrozenModel):
    prompt_version: Literal["A01-PROMPT-1.0"] = "A01-PROMPT-1.0"
    output_format_version: OutputFormatVersion = "A01-OUTPUT-INSTR-1.0"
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
    output_format_version: OutputFormatVersion = "A01-OUTPUT-INSTR-1.0"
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
    output_version, output_block = output_format_for(payload)
    return PromptMessages(
        output_format_version=output_version,
        representation_id=payload.representation_id.value,
        representation_version=payload.representation_version,
        messages=(ChatMessage(role="user", content=f"{body}\n\n{output_block}"),),
        payload_sha256=_sha(body),
        payload_characters=len(body),
        payload_utf8_bytes=len(body.encode("utf-8")),
    )


def format_prompt(payload: SolverPayload, template: ChatTemplate) -> FormattedPrompt:
    messages = build_messages(payload)
    text = template.format(messages.messages)
    return FormattedPrompt(
        output_format_version=messages.output_format_version,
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
