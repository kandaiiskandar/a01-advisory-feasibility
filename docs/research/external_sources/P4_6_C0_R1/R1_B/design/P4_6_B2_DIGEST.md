# P4.6-B2 — Common Versioned Interfaces and Integrity Design V1.0

## V1.0 — Consolidated working digest; pending original-source reconciliation

This document is a condensed transfer of the conversation draft, not its complete verbatim text. Detailed diagrams, illustrative schemas, expanded rationale and full acceptance wording remain in the conversation.

# Scope

Consolidated draft, 16 December 2026\. Common versioned interfaces for equivalent public inputs, content identity, immutable execution evidence, protected evaluation and reproducibility. Exact original schemas and acceptance mapping unreconciled.

# Integrity and versioning

INPUT-MANIFEST-1.0 verifies per-document SHA-256, canonical contract hash, representation configuration hash and model file hashes before initial execution and every resume. Missing artifacts, unsupported versions or mismatches block affected execution. Version identity is not content identity. Expected hashes require a trusted registration boundary.  
For required artifact a: V(a) \= exists(a) ∧ schema\_valid(a) ∧ hash\_matches(a). I(M) \= conjunction of V(a) for all required artifacts. Execution requires I(M) and applicable authorization.  
Hash raw bytes for registered files; use approved canonical serialization for structured records, excluding self-hash fields. Exact canonical rules pending.

# Bindings and run contracts

Separate model, execution and evaluation bindings. RUN-1.2 and BINDING-1.2 extend historical RUN-1.1. Preserve run, case, configuration, solver kind, measurement scope, manifest hash, reasoning/rendering/semantics/instruction versions, template arguments, model binding, attempt, session, execution order, status, measurements and output. Proposed field names are illustrative, not registered schema.  
R1-RUNREC records reset policy, session, attempt and observed reset outcome. Successful reset does not prove independence.

# Pipeline boundary

Registered inputs → manifest verification → authorized public computation → immutable execution record → protected evaluation join → B5. Protected reference information must not be accessible to any public preprocessing, inference, gating or rendering component.

# Immutability and compatibility

Retries or authorized diagnostic reruns create separate records; never replace unsuccessful attempts. Corrections require traceable versioned transformations. Preserve RUN-1.1 and historical P3.7 evidence without fabricating missing fields. Resume rechecks manifest and bindings.

# Proposed acceptance register

AC01–20 cover document integrity and tamper test; contract integrity and tamper test; representation integrity and tamper test; model integrity and tamper test; missing artifacts; preflight; resume; solver identities; binding versions; template arguments; reset evidence; immutable attempts; isolation; authorization; historical P3.7 compatibility; downstream identities. No tests performed.

# Blockers and dependencies

Exact schema and canonicalization definitions, model register, evaluation binding, timing contract, planned execution identity and historical verification. B3 consumes execution contracts, B4 provides generation manifest, B5 consumes immutable records. No readiness closure or implementation authorization.  
