# Prompt and tokenization protocol (A008 §§7–8)

**Versions:**
- prompt `A01-PROMPT-1.0`;
- output-format block `A01-OUTPUT-INSTR-1.0`;
- tokenizer interface `A01-TOKEN-1.0`;
- context check `A01-CONTEXT-1.0`.

**Code:** `src/a01/adapters/prompting.py`, `src/a01/adapters/tokenization.py`.

## 1. Prompt construction

```
SolverPayload (T0–T3, A01-REP-*)  --build_messages-->  one user message
    = payload.solver_text()          (common instructions, representation note, content: exact)
    + "\n\n"
    + OUTPUT_FORMAT_INSTRUCTIONS     (A01-OUTPUT-INSTR-1.0: identical for every case, representation and model)
--ChatTemplate.format-->  FormattedPrompt
```

1. **Exact payload.** The payload text is not shortened, reordered, paraphrased or extended per case. A test checks that the prompt equals the fixed wrapper plus the exact payload for T0–T3.
2. **Output-format block.**
   - It names the common proposal `A01-PROPOSAL-1.0` and its fields.
   - It lists the 21 solver-claimable reason codes of `A01-REASON-1.0`. A test checks the list against the register; OUTPUT_VERIFICATION_FAILED is reserved for the verifier.
   - It states that `explanation` is not shown to the user.
   - It contains no case-specific content and no hint about the answer.
3. **No system message** is added. Everything the solver receives is in the recorded user message.
4. **Chat template.**
   - A model prompt must be formatted with that model's own template (`template_source = MODEL_TOKENIZER_CHAT_TEMPLATE`), identified by template id and revision.
   - No model template exists before Pass 4.
   - `MockPlainTemplate` (`<|role|>\n…\n` … `<|assistant|>\n`) is labelled `MOCK_PLAIN_TEMPLATE_NOT_A_MODEL` and is used for infrastructure tests only.
5. **Recorded per attempt** (`FormattedPrompt`):
   - representation id and version; template id, revision and source;
   - the full prompt text, its SHA-256, character count and UTF-8 byte count;
   - the payload's SHA-256, characters and bytes.

## 2. Tokens

- A token count is a property of one model's tokenizer applied to the **complete formatted prompt**, chat template included. There is no universal tokenizer.
- Without the selected model's tokenizer, every count is `UNAVAILABLE_NO_TOKENIZER` with a null value. It is never estimated from characters or words.

| Status | Value | Meaning |
|---|---|---|
| MEASURED_MODEL_TOKENIZER | int | the model's own tokenizer (requires `tokenizer_id`) |
| BACKEND_REPORTED | int | counted by the inference backend |
| ARTIFICIAL_MOCK_NOT_MODEL_TOKENS | int | `ArtificialMockTokenizer` (whitespace runs). Interface tests only, never model tokens. RES20/RES21 carry the status and the unit "ARTIFICIAL mock units (not model tokens)". |
| UNAVAILABLE_NO_TOKENIZER | null | no tokenizer |
| NOT_APPLICABLE_NO_PROMPT / NOT_APPLICABLE_DETERMINISTIC_SOLVER | null | B0 receives the case directly |
| NOT_MEASURED_EXECUTION_FAILED / NOT_EXECUTED | null | the generation did not complete, or the stage did not run |

A count is present iff the status is a measured status (validator). Output length is recorded separately as characters (RES22).

## 3. Context capacity

`check_context(prompt_tokens, capacity, capacity_source, max_new_tokens)`:

| Result | Condition |
|---|---|
| WITHIN_CAPACITY | prompt + budget ≤ capacity |
| CONTEXT_CAPACITY_EXCEEDED, reason INPUT | prompt > capacity |
| CONTEXT_CAPACITY_EXCEEDED, reason INPUT_PLUS_GENERATION_BUDGET | prompt ≤ capacity < prompt + `max_new_tokens` |
| UNDETERMINED_NO_TOKENIZER / UNDETERMINED_NO_DECLARED_CAPACITY | no count, or no declared capacity |
| NOT_APPLICABLE_NO_PROMPT | B0 |

- Capacity sources: MODEL_MANIFEST (`context_capacity_tokens` of a selected manifest), or ARTIFICIAL_MOCK_DECLARATION (tests only).
- An exceeded check is the attempt outcome CONTEXT_CAPACITY_EXCEEDED:
  - the solver is not invoked;
  - nothing is truncated, compressed or summarized (that would be a separately approved representation);
  - the verifier delivers its fallback;
  - the attempt stays in every denominator.
- If the check is undetermined and the backend reports an overflow, the backend's report gives the same outcome.
- Boundaries are tested with hand-chosen values:
  - exactly at capacity fits;
  - one over is INPUT;
  - budget one over is INPUT_PLUS_GENERATION_BUDGET.
