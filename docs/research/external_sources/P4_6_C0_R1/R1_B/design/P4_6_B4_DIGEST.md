# P4.6-B4 — Generator 2.0 and Construction-Lineage Design V1.0

## V1.0 — Consolidated working digest; pending original-source reconciliation

This document is a condensed transfer of the conversation draft, not its complete verbatim text. Detailed diagrams, illustrative schemas, expanded rationale and full acceptance wording remain in the conversation.

# Scope

Consolidated draft, 16 December 2026\. Earlier audit: TG-{family}, 12 template groups and 12 leakage components. Seed variation alone cannot increase distinct construction count. Historical Design A target 60 groups (18 development, 12 calibration, 30 held-out); separate 24–30-group A01-SYN-PILOT. Targets remain evidence-dependent.

# Logical inventory and lineage

Stable family, template, case, parent, variant, construction signature, component, population and partition identities. Signature \= hash(canonical construction-defining information); exact signature fields pending. Preserve template, parent, translation, paraphrase, permutation, matched contrast, distinctive skeleton, duplicate and historical-episode relationships. Signature inequality does not prove independence.

# Leakage graph and partition

G=(V,E); E \= E\_T ∪ E\_P ∪ E\_L^lang ∪ E\_M ∪ E\_S ∪ E\_D ∪ E\_H (exact edge mapping pending). Connected components via union-find; every case belongs to one component. For every edge (i,j), partition(i)=partition(j). Whole-component allocation only. Balance targets cannot override lineage constraints; infeasibility must be reported. Distinct components may be fewer than logical templates. If 60 main and 24–30 pilot targets are distinct disjoint components, 84–90 required; not an approved final requirement.

# Scenario and language

Preserve S01–S12, variants S02a/b, S03a/b, S09a/b, CPLX, PILOT-DEP and simulated-delivery offset; exact semantics pending. English/Malay 50:50 construction target; mixed-language supplementary. Translation preserves semantic meaning and lineage. Matched contrasts retain construction dependence. Do not select cases based on treatment outcomes.

# Generation and release

Historical per-cell SHA-256 deterministic seeds, bounded regeneration (previous eight attempts), strict export validation, union-find. Final regeneration limit pending. Record invalid attempts and exhausted bounds. Separate public case exports from protected reference/interpretation/lineage metadata. Independent safety reference distinct from admission rule; synthetic labels have limited real-world validity.  
GENERATION-MANIFEST-2.0 binds generator, input manifest, settings, seeds, template/lineage/component inventory, population, partition, public/protected export hashes, validation, leakage and delivery audits, freeze status. Exact schema pending.

# Validation and authorization

Validate structure, parameters, construction, semantics, transformations, lineage, partition, population, evaluation reference and export. Bounded disposable-seed feasibility → allocation approval → authorized generation/freeze → leakage and delivery audits → release authorization. Separate execution approval. Post-freeze corrections versioned and impact-assessed.

# Acceptance register

G-AC01–20: inventory, distinct constructions, identities, signatures, parent, translation/paraphrase/permutation, contrasts/skeleton, duplicates/episodes, components, whole allocation, no crossing, pilot separation, language, variants/CPLX, PILOT-DEP/offset, reproducibility, isolation, manifest, audits, authorization/freeze. Reconstructed criteria; untested.

# Blockers

Construction diversity, component feasibility, exact main/pilot allocation, original signature and objective, scenario/clock definitions, authorization. B5 inherits identities, never infers groups from results. No generation or readiness closure.  
