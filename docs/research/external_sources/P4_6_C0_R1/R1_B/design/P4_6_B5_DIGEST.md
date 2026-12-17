# P4.6-B5 — Neutral Statistical Data Infrastructure Design V1.0

## V1.0 — Consolidated working digest; pending original-source reconciliation

This document is a condensed transfer of the conversation draft, not its complete verbatim text. Detailed diagrams, illustrative schemas, expanded rationale and full acceptance wording remain in the conversation.

# Scope

Consolidated draft, 16 December 2026\. Preserve source evidence, pairing, construction and session dependence, eligibility, failure, missingness and population separation. No final inference method approved.

# Proposed data contracts

STAT-CASE-1.0: case, template, parent, variant, signature, leakage component, partition, population, language, scenario stratum, generation manifest hash.  
STAT-ATTEMPT-1.0: attempt, run, case, configuration, measurement scope, session, execution order, repetition, execution status, binding and source hashes.  
STAT-ENDPOINT-1.0: attempt, endpoint/version, eligibility/reason, outcome, value/unit, measurement status, missingness reason, evaluation binding.  
STAT-PAIR-1.0: matched case/repetition/block as applicable, component, population, endpoint, comparison/reference configurations, sessions, eligibility and outcomes, difference and missingness. STAT-SUMMARY-1.0 and STAT-MANIFEST-1.0 descriptive provenance. Names and fields proposed.

# Descriptive estimators

Define d\_i \= comparison minus reference (direction clarified for review). Case-weighted mean \= sum eligible d\_i / N. Group-weighted mean \= mean of eligible component means; count empty components separately. Zero denominator \= null, not zero. Example: 80 cases at \+5 pp and 20 at \+30 pp → \+10 pp case-weighted, \+17.5 pp group-weighted. Preserve binary improvements, regressions and both tie categories. External weights require approval independent of observed performance.

# Eligibility and failure

Distinguish scheduled, attempted, eligible, observed, paired eligible, missing, failed and ineligible units. Explicit abstention not automatically failure; invalid output and timeout endpoint-specific. Resource missing is not delivery failure. Do not select best retry. Components and sessions can be crossed, not necessarily nested.

# Latency and populations

Marginal Q95(comparison) − Q95(reference) differs from Q95(paired differences). Proposed capped failure-aware duration T\*=actual valid delivery within deadline τ, otherwise τ; preserve raw duration, deadline, outcome and reliability. Deadline/endpoint pending. Pilot separate; construction-disjoint primary; supplementary and language strata separate. Component latency distinct from end-to-end.

# Neutrality and acceptance

N-AC01–20 cover verified source, immutability, duplicate identity, equivalent pairing, lineage, crossed session, retry provenance, eligibility, null denominator, failure/missingness, case and group fixtures, empty groups, binary counts, p95 distinction, failure-aware timing, pilot separation, language/scope, isolation, canonical export. Proposed, untested.  
Final estimand, weighting, bootstrap, confidence intervals, non-inferiority margins, Holm/IUT, power and confirmatory hypotheses deferred pending P4.5-C reproduction, AM02 §14 validation and independent review. No experiment or inference authorized.  
