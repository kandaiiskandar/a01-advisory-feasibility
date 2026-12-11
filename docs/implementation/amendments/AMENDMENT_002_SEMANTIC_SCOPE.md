# Amendment 002: Semantic recommendation scope and contract freeze (P3.1-R1)

| Field | Value |
|---|---|
| Amendment | A002 |
| Status | Sections A002/SR-01…SR-08 **APPROVED by the researcher** ("P3.1 Review and P3.1-R1 Authorization", 11 December 2026). Items marked *PROPOSED* or *OPEN* are **not approved** and are not part of this amendment until reviewed. |
| Recorded by | Claude Code (research software engineer), from the researcher's written decisions |
| Scope | P3.1-R1 corrections to the P3.1 schema and synthetic contract. P3.2 and later are **not** authorized. |
| Original records | D01–D05, AAI2026 summaries and all `MANIFEST.sha256` files remain **unchanged**. This amends the implementation interpretation only. |
| Supersedes | A001 is unchanged except where SR-01 replaces the P3.1 interim rule "governance scope uses declared types only" (DR27, RD-01). |
| Companion documents | `docs/implementation/P3_1_R1_IMPLEMENTATION_PLAN.md` (proposed rules, open decisions, tests) and `docs/implementation/P3_1_PROPOSAL_REGISTER.md` (P-01…P-13 and R1 proposals). |

All values remain ARTIFICIAL. Nothing here validates a maritime policy or authorizes operational use.

---

## A002/SR-01: RD-01 resolved in principle (Option B)

**Researcher decision (approved):**
- Option B is approved in principle: structured advice components plus a reference trip.
- Introduce a **versioned `ReferenceTrip`** describing the user's original intended trip. It includes:
  - identifier;
  - departure time;
  - return time;
  - duration;
  - operating area;
  - applicable vessel profile.
- Distinguish three things:
  1. **original trip attributes**;
  2. **candidate plan attributes**;
  3. **explicit recommendation operations**.
- A candidate's declared recommendation types **must not be trusted** as its complete semantic scope.
- Define a deterministic derived scope from the structured advice components and their relation to the reference trip.
- Require `rho_declared(candidate) = rho_derived(candidate, reference_trip)`.
- Reject mismatches with explicit reasons.
- Apply governance permissions to the **complete derived** scope.
- No LLM is used for scope derivation.

**Implementation consequence:** the `semantic_type_basis = "DECLARED_ONLY_PENDING_RD01"` marker is retired once R1 is implemented.

## A002/SR-02: Recommendation-type semantics (synthetic)

**Researcher decision (approved, synthetic semantics):**

| Type | Meaning |
|---|---|
| Go | Recommend proceeding with a specified trip. |
| Delay | Recommend postponement without authorizing a future trip. |
| DepartureTime | Explicitly recommend a departure time, or change the intended departure time. |
| Duration | Explicitly recommend a trip duration, or change the intended trip duration. |

Further rules:
- Merely referencing an unchanged original trip attribute as a fact does not necessarily constitute new advice.
- An explicit recommendation of a departure time or duration falls within that type **even if its value equals the reference trip's**.
- A changed return time is evaluated through the **actual resulting duration** and the explicit advice components.
- Changes to unsupported operational attributes, including **operating area or vessel identity**, must not be silently represented as Go. They are rejected or marked out of scope for the initial synthetic task.

## A002/SR-03: Delay semantics

**Researcher decision (approved):**
- **A. Unscheduled delay:** advises postponement without specifying a replacement departure or authorizing future exposure.
- **B. Scheduled delay:** recommends a replacement departure time. It expresses Delay and DepartureTime, plus Duration if applicable.
- Under the stipulated C2 CAUTION scope, a scheduled delay is excluded because it contains DepartureTime advice.
- Unscheduled delay must not be treated as approval of a future trip.
- Before implementation, document the proposed candidate representation, output-status treatment and contract applicability for unscheduled delay. Raise any conflict with the existing A01 output model before implementing the affected component.

**Status:** the distinction is approved. The representation, output-status treatment and contract applicability of unscheduled delay are **OPEN** (plan §4, decisions OD-1…OD-3).

## A002/SR-04: Review of P3.1 proposals

| Proposal | Researcher decision |
|---|---|
| P-01 | **Provisionally accepted:** deterministic record and scenario status precedence, provided all underlying evidence problems are preserved. |
| P-03 | **Retained** for synthetic V1.0 under the name **`STRICT_ALL_EVIDENCE_CONSISTENCY`**. It is not claimed to be optimal. Relevance-aware evidence handling is not to be developed yet. |
| P-04 | **Accepted:** complete candidate exposure coverage; unsupported evidence evaluates as UNKNOWN; no uncertainty widening. |
| P-05 | **Accepted:** mandatory-clause presence guard. *(See plan OD-1: unscheduled delay conflicts with an unqualified P-05.)* |
| P-09 | **Accepted:** operational-horizon compliance is part of bounded A01 admissibility, independently of governance scope. |
| P-10 | **Accepted:** C2 is the only *simulated* delivery-eligible configuration. All configurations remain offline. This does not authorize real-world deployment. C0, C1 and C3 remain valid offline diagnostics. |
| P-11 | **Accepted for synthetic V1.0 only:** scenario-level Boolean variables. |
| P-02, P-06, P-07, P-08, P-12, P-13 | **Not approved.** Approval must not be assumed. Full descriptions are in `P3_1_PROPOSAL_REGISTER.md`. |

## A002/SR-05: RD-02 accepted

The single composed synthetic contract configuration file is accepted. Explicit SC-SYN-01…04 component semantics, composition rules and versioning are retained.

## A002/SR-06: DR20 version-control and artifact policy

**Researcher decision (approved):**
- **Commit:**
  - source code;
  - versioned configurations;
  - schemas;
  - research documentation and amendments;
  - small artificial hand-worked fixtures;
  - approved smoke-test fixtures;
  - integrity manifests.
- **Keep outside Git by default:**
  - large generated datasets;
  - raw historical data;
  - model weights;
  - model caches;
  - large experimental results.
- Identify externally stored datasets and results by **immutable artifact hashes and manifests**.
- Protected held-out references must remain **outside solver-accessible execution boundaries**.
- Separate directories or `.gitignore` alone are **not** enforcement of reference isolation.
- The dataset generator, partitioning and oracle are not implemented in P3.1-R1.

## A002/SR-07: Additional uncertainty regression

**Researcher decision (approved):**
- Add a regression test showing that unsupported mandatory evidence cannot become PASS merely because a latent synthetic state assigns a favourable Boolean value.
- Keep observed evidence, plausible latent states and reference annotations distinct.
- Review candidate-specific X_a construction and document its assumptions (plan §7).

## A002/SR-08: Process

- Create the R1 plan, this amendment and the proposal register first.
- Stop for researcher review if unresolved research decisions remain, especially on Delay semantics or the interpretation of recommendation scope.
- Do not silently resolve research-design ambiguities by choosing the easiest implementation.
- After approval, implement only the P3.1-R1 corrections.
- Preserve all original documents and hashes.
- Run the complete verification suite and write `docs/reports/P3_1_R1_REPORT.md` with a source-review bundle.
- Stop after P3.1-R1.

**Status at the time of writing:** open decisions remain (plan §10). Implementation has **not** started.
