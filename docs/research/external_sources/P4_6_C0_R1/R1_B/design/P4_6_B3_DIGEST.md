# P4.6-B3 — Computational Integration and LM-INTENT Design V1.0

## V1.0 — Consolidated working digest; pending original-source reconciliation

This document is a condensed transfer of the conversation draft, not its complete verbatim text. Detailed diagrams, illustrative schemas, expanded rationale and full acceptance wording remain in the conversation.

# Scope

Consolidated draft, 16 December 2026\. Investigate computational responsibility, representation, constraints and model capacity; no superiority assumed.

# Configuration inventory

B0-F: frozen deterministic baseline. T0: narrative LM representation. T1: structured equivalent public information. T2: structured representation plus exact admissibility masking; exact enforcement point pending. T3: masking plus deterministic delegation; exact operation allocation pending. LM-INTENT: LM only OP06 preference interpretation; OP01–05 and OP07–11 deterministic/common. B0-ORACLE-INTENT: protected diagnostic only, never public treatment or assumed perfect upper bound.  
Five LM families × four bands \= 20 LM configurations; plus B0-F \= 21\. Model bands M1 Qwen3-0.6B; M2 1.7B; M3 4B; M4 8B. Parameter count is not sole causal difference.

# Responsibility and interpretation

A\_adm(x) \= {a in A : H(a,x)=1}. Mask communication, constrained selection, output verification and independent safety are distinct. Exact T2 enforcement and T3 allocation must be recovered.  
LM-INTENT: z\_hat \= f\_model(preference, permitted context); z \= V(z\_hat); y \= D(context,z). Bounded statuses: interpreted, ambiguous, conflicting, unsupported. Malformed output is invalid, not a valid status. No protected reference repair. Exact vocabulary, schema and status handling pending.

# Inference and runtime

4-bit affine group size 64; greedy; thinking disabled; max 512 new tokens; context 32768; automatic repair/retry disabled. Timeout and stop conditions pending. Register upstream BF16 and derived MLX artifacts, hashes, tokenizer, chat template and runtime. Verify actual settings; no silent truncation. Warm worker retains model weights, resets request state and records R1-RUNREC, session and order.

# Measurement

Common delivery clock; OP06 component latency distinct from end-to-end delivery. Configuration-by-endpoint applicability requires reconciliation. Record token counts, initialization separately, elapsed time, resource measures, failure and reset status. Do not compare component time with complete delivery time as equivalent.

# Candidate contrasts

T1–T0 representation; T2–T1 masking; T3–T2 delegation; LM-INTENT versus B0-F or broader LM configurations; M1–M4 within family; protected oracle diagnostic for interpretation discrepancies. Not final confirmatory hypotheses.

# Acceptance and blockers

B3-AC01–24 cover frozen baseline, narrative and structured equivalence, masking, delegation, OP06 restriction, other operations, four statuses, malformed output, oracle isolation, artifact identities, quantization, tokenizer/template, greedy/thinking, budgets, no repair/retry, worker/reset, session evidence, timing scope, failures, 20 LM identities, separate baseline, RUN/BINDING compatibility and authorization. Proposed, untested.  
Recover OP01–11, exact T0–T3 prompts, T2 enforcement, T3 allocation, LM-INTENT schema, timeout, stop conditions and timing. Runtime and model registry unverified. No implementation or experimentation authorized.  
