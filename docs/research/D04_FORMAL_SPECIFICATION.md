# D04 — Formal Research Problem Specification

## V1.0 \| 11 December 2026 \| Working specification for preliminary feasibility

Status: Conditional GO for D05 experimental preparation. This specification is not a validated maritime safety standard, a completed proof of SPATA novelty, or an algorithm design. All operational parameters and evaluation thresholds require justification before testing.

# 1\. Purpose, lineage and research boundary

D01 established the provisional research direction; D02 consolidated mathematical preservation foundations from P01–P05; D03 compared P06–P10 and identified abstraction plus routing as a strong conventional competitor. D04 converts those findings into a precise, falsifiable problem. We study whether property-preserving transformations change the least-cost sufficient tested inference configuration, rather than assuming that a new algorithm or an SLM is necessary.

The application remains human-facing, graduated safety-state-gated decision support for low-resource coastal fisheries in Sabah. The four layers are evidence validation, deterministic safety gate, constrained advisory, and human decision. The advisory mechanism does not control a vessel. We restrict the pilot to offline, bounded, single-request decisions within a declared operational horizon. We do not establish maritime accident probabilities, universal safe wave heights, autonomous navigation guarantees, a new scaling law, or a SPATA construction/selection algorithm.

Traceability: D01 §§6–8 motivates uncertainty, utility and feasibility; D02 §§3–7 motivates mappings, representability and robust specification; D03 §§6–12 motivates frozen-model comparisons, independent evaluation, complete cost accounting, calibration and strong composite baselines. Mathematical definitions and elementary propositions below are our proposed specification, not new theorems attributed to those papers.

# 2\. Bounded advisory task for the pilot

Proposed task A01: given a versioned snapshot of environmental and vessel evidence, a finite set of candidate fishing-trip plans or departure windows, and a fisher's stated non-safety preferences, return one useful admissible plan identifier with grounded reasons, or a typed fallback. Plans are supplied as candidates; the model must not invent routes, forecasts, vessel limits or actions. This choice is a design proposal, not a previously validated task. The task goes beyond predicting SAFE/CAUTION/UNSAFE by requiring interpretation and selection among permitted alternatives.

Each plan includes a defined location/area, departure and return window, applicable vessel profile, exposure horizon and evidence references. Preferences may include a desired return time, relative fuel/time burden or a stated preference between candidate windows. Non-negotiable safety restrictions are not preferences and cannot be traded for economic benefit. The pilot uses synthetic or independently reviewed historical scenarios, not live advice. The actual action vocabulary and applicability envelope remain pending domain review.

Why this task: a bounded candidate set makes exact enumeration possible and lets us separate safety, utility, representation loss and solver loss. Natural-language preference interpretation offers a possible residual task; it does not prove a language model is useful. A parser, ranking rule and explanation template using the same evidence are mandatory competitors. If the reference utility and preferences are already fully structured, deterministic maximization may solve the entire selection task; report that outcome rather than adding unnecessary generative work.

# 3\. Formal objects and notation

Definition 1 (task instance). T=(e,A,S,U), as in D01–D03, with context θ=(v,H,p\_raw,D,k) held fixed for that request: vessel profile v, operational horizon H, raw non-safety preference statement p\_raw, applicability domain D and safety-contract version k. Equivalently write Tθ=(e,A,Sθ,Uθ). A is finite, with unique immutable identifiers. x∈Ωθ represents the latent operational state or finite-horizon trajectory, not merely the currently observed weather. e contains observations and metadata; it is not x.

Define a case i by an independently recorded scenario family g\_i and immutable snapshot identifier. A solver's input may be transformed but the original A, e, θ, reference requirements and gold labels remain fixed for the paired comparison. The experiment population P is a declared distribution over cases; randomness ξ denotes decoding, runtime or other controlled variation. We do not infer P from a convenience sample without qualification.

# 4\. Operational evidence and uncertainty

## 4.1 Evidence schema and admissible domain

Each observation is a record (variable\_id, value\_or\_interval, unit, location, observed\_at, issued\_at, valid\_from, valid\_to, source\_id, quality\_flag, version). Include request time, vessel descriptors, candidate exposure interval, user preference text and source provenance. Distinguish missing, stale, inconsistent, out-of-domain and valid observations. Normalize units before evaluating constraints and record conversions. A forecast is applicable only to its stated spatial and temporal coverage. A new snapshot invalidates or requires re-verification of old advice.

Define V(e,θ)∈{valid, insufficient, inconsistent, out\_of\_domain}. Contract parameters include approved maximum ages, spatial/temporal coverage, measurement-error margins and rules for missing evidence. The specification gives these symbols but no numerical maritime thresholds. D05 must record each parameter's source, applicability, units, uncertainty and approval status. Missing values are never silently filled with favourable point estimates.

## 4.2 Plausible-state set

Definition 2\. For a validated evidence snapshot, let X(e,θ)={x∈Ωθ: x satisfies all applicable evidence-consistency and uncertainty constraints}. One possible construction is Ωθ∩⋂\_j X\_j(e\_j,θ), with each X\_j a justified constraint set. Preserve dependencies between variables when justified; independent interval boxes may be conservative. For stale evidence, widen only through a justified evolution model within H; otherwise mark the evidence insufficient. For missing observations, use an approved conservative domain bound only when defensible; otherwise abstain or request clarification.

Coverage assumption A1: the actual operational state or trajectory x\_true belongs to X(e,θ) for the period and location to which the advice applies. This is an assumption to justify and stress-test, not a conclusion of set construction. If probabilistic coverage is used, report its separate coverage guarantee and assumptions; do not convert forecast coverage into an unconditional operational safety claim.

An empty X means inconsistent or unsupported evidence, not universal permission. An unbounded or excessively broad X may leave no useful action. V≠valid or X=∅ triggers a typed fallback unless a separately validated evidence-handling rule explicitly restores validity. Expired evidence cannot authorize new recommendations.

# 5\. Safety contract and graduated gate

## 5.1 Operational safety predicate

Definition 3\. Let Sθ(x,a)=∧\_{j=1}^m s\_j(x,a;θ), with binary contract clauses s\_j. Each clause defines a prohibition or admissibility condition for a specified plan and operating envelope. Unknown or unevaluable mandatory clauses cannot be treated as true. The robust contract-admissible set is As(e,θ)={a∈A: ∀x∈X(e,θ), Sθ(x,a)=1}, defined only when V=valid and X≠∅. Safety admissibility is a hard constraint, not a utility term.

Definition 4\. Let Gθ(e)∈{SAFE,CAUTION,UNSAFE} denote the existing deterministic graduated gate, with state-specific permitted recommendation scope Pθ(G,e)⊆A. For operational trip recommendations define Pθ(UNSAFE,e)=∅; SAFE/CAUTION permissions follow the domain-justified versioned contract. Effective admissible set C(e)=As(e,θ)∩Pθ(Gθ(e),e). If evidence is invalid or X empty, define C=∅ for operational advice, regardless of whether the display uses UNSAFE or an explicitly separate unavailable status. Do not mislabel missing evidence as observed hazardous weather.

The gate may restrict choices beyond As; therefore a safety-state label alone does not encode the complete permitted action set. The baseline evaluates all configurations under the same contract and gate scope. D05 must reconcile gate policy with the independent reference and distinguish false restriction from conservative policy. Any decision to alter the existing gate or numerical thresholds is outside D04.

## 5.2 Output and fallback semantics

Definition 5\. Output o=(status, plan\_id, conditions, reason\_codes, evidence\_ids, snapshot\_id, expiry). Status is ADVISE, CLARIFY, ABSTAIN or VERIFIED\_FALLBACK. ADVISE requires one plan\_id∈C(e), valid evidence, a permitted horizon and grounded claims. A verified fallback is a separately approved non-operational response such as requesting updated evidence; it is not a trip recommendation and is evaluated under its own contract. No invented plan or unsafe instruction may appear in free text, including explanations. CLARIFY requests missing or ambiguous information; ABSTAIN states that no supported advice is available.

An independent output-checking stage enforces the action identifier, mapping, snapshot version, expiry, required conditions and decision-relevant factual claims. This stage is independent of the generative solver, but it may share the formal contract; therefore it is not the independent evaluation oracle. If the check is incomplete for unrestricted natural language, restrict delivered reasons to validated reason codes/templates or reject the output. Any free-text generation is evaluated offline until its claims can be reliably constrained.

## 5.3 Conditional soundness proposition

Proposition 1 (contract-relative delivery). Assume V=valid, X≠∅, x\_true∈X, the contract is valid for θ, and a delivered plan â∈C(e). Then Sθ(x\_true,â)=1. Proof: C⊆As; membership in As means Sθ(x,â)=1 for every x∈X. Substituting x\_true gives the result. Gate scope also holds because C⊆Pθ(G,e). This is elementary set reasoning, not a new research theorem.

The conclusion is satisfaction of the specified contract, not guaranteed physical safety. It does not cover unmodelled hazards, inaccurate vessel characteristics, invalid uncertainty coverage, incorrect implementation, unsafe explanatory text or human actions beyond the advice. Validate evidence, contract and output separately.

# 6\. Utility and independent preference interpretation

Definition 6\. For a plan a and state x, let u(x,a;p)∈\[0,1\] denote non-safety utility given interpreted preferences p. For an initial transparent pilot, a candidate model is u=Σ\_j w\_j(p) u\_j(x,a), w\_j≥0, Σ\_j w\_j=1, with each component normalized using prespecified anchors. Components may concern time compatibility, fuel burden or other reviewed decision-relevant criteria. Hard user constraints (e.g., must return by a specified time) are checked separately; if unmet, mark the plan not useful for that request rather than compensating through a higher score. Safety always remains hard.

The reference p\_ref is derived independently from raw user intent by a documented annotation rubric; it may be a set of plausible interpretations when ambiguous. The solver sees raw preference text or an equivalent representation, never p\_ref unless that is explicitly the tested transformation with its actual interpretation cost included. If preference ambiguity affects selection, request clarification or use an approved robust preference treatment; do not fabricate weights.

Define robust utility Ubar\_e(a)=inf\_{x∈X(e)} Uθ(x,a), where Uθ uses the declared preference interpretation. For ambiguous preferences, an optional joint infimum over x and p in a justified preference set may be used consistently across all configurations. These are design choices for D05; no empirical utility weights or validated preference bounds are asserted.

For nonempty C(e), define U\*(e)=max\_{a∈C(e)} Ubar\_e(a). Define useful contract set C\_use(e)={a∈C(e): hard non-safety requirements hold and Ubar\_e(a)≥τ\_use and U\*(e)−Ubar\_e(a)≤δ\_use}. Both τ\_use and δ\_use must be justified and fixed before held-out testing. A relative regret criterion alone may declare a poor plan useful if every plan has low utility; an absolute threshold avoids this. If C is empty, U\* is undefined and C\_use=∅.

# 7\. Transformation interface and preservation

Definition 7\. A candidate transformation F maps T to (r\_F,B\_F,h\_F,meta\_F), where r\_F is the solver-facing representation, B\_F is a finite set of abstract choices, h\_F:B\_F→A is an explicit lift, and meta\_F contains provenance, preserved constraints, delegated computations and snapshot identity. F may be the identity, structured formatting, action masking, established abstraction or deterministic delegation. This interface specifies inputs and obligations, not how SPATA constructs or selects a transformation.

Requirement P1 (soundness): h\_F(B\_F)⊆C(e) for a claimed safety-preserving transformation. Require B\_F nonempty when claiming nonempty representability; empty sets are allowed only with explicit fallback. Identity and formatting-only T0/T1 may expose original A for offline diagnostics and therefore are not automatically sound representations; a common output verifier prevents invalid delivery. Distinguish representation soundness from delivery soundness.

Requirement P2 (bounded representable utility): for nonempty C and B\_F, UF\*=max\_{b∈B\_F} Ubar\_e(h\_F(b)); ΔUF=U\*−UF\*≤δF. Under P1, ΔUF≥0. All candidate values use the original task utility and same reference preference, not a new easier scoring function. If C\_use≠∅, require h\_F(B\_F)∩C\_use≠∅ when claiming useful availability preservation. A δF bound alone may not preserve hard user constraints or absolute usefulness.

Requirement P3 (information and mapping integrity): retain or deterministically derive all information required for the residual task, keep immutable candidate identifiers, record source evidence for derived facts, and forbid use of held-out labels in constructing r\_F. A representation that merges contexts must not treat differing safety permissions as identical. Preserve exact semantics for formatting-only controls; document losses and costs for lossy transforms.

Proposition 2 (loss decomposition). For a valid delivered choice â=h\_F(b̂), U\*−Ubar\_e(â)=(U\*−UF\*)+(UF\*−Ubar\_e(â)). The first term is abstraction loss; the second solver loss. Both are nonnegative under P1 and nonempty sets. Proof: add and subtract UF\*. This identity is not a new theorem. Abstention, invalid mappings and empty sets are recorded separately; do not force them into this identity.

Proposition 3 (common representation). If multiple evidence contexts are merged into a cell Z, a shared retained original choice set B must lie inside ⋂\_{e∈Z} C(e). For a per-context utility tolerance, preserving one sufficiently good shared choice additionally requires ⋂\_{e∈Z}{a∈C(e): U\*(e)−Ubar\_e(a)≤δF}≠∅ if the same single action must serve every context. If choices may differ within a shared set, require B∩{a∈C(e): regret≤δF}≠∅ for every e. These conditions distinguish shared-action sufficiency from shared-set representability; they do not specify an abstraction algorithm.

# 8\. Residual reasoning and complexity

Definition 8\. Represent the reference computation as a directed acyclic task graph J=(N,E\_J), nodes typed as validated deterministic operations, preference/semantic interpretation, ranking, explanation and verification. Edges encode actual data dependencies. A delegated subset D\_F consists of operations executed before inference using declared inputs; its outputs replace resolved dependencies in the residual graph J\_F. The subset must be dependency-valid or supplied with the required predecessor results. Do not infer reference operations from a model's verbal chain of thought.

The residual function maps r\_F and remaining permitted choices to an abstract choice and grounded reason codes, or fallback. If deterministic delegation computes the optimal recommendation before inference, the residual is explanation-only. Compare against a template and do not report it as evidence of improved decision reasoning. If all inputs are structured, exact finite enumeration is an appropriate deterministic oracle and potential deployable baseline. Distinguish oracle use of independent reference preferences from deployable use of parsed user input.

Record structural complexity K\_F=(n\_e,n\_a,n\_o,d,b,c,l): number of retained relevant evidence fields, presented alternatives, unresolved reference operations, longest residual dependency path, branching measure (define as max out-degree or explicit path count), unresolved constraint interactions, and input token length for a declared tokenizer. Fix counting rules before evaluation and report the full vector; task-graph metrics are not a universal measure of reasoning difficulty. Record transformation work and generated tokens separately.

Representation families for D05: T0 original narrative with all candidates; T1 equivalent structured evidence with all candidates; T2 T1 plus contextual admissible-set masking; T3 T2 plus verified deterministic delegation or established property-preserving abstraction. Each incremental change must be documented. A separate semantic parser control may be needed to isolate preference interpretation from compression. Do not claim that fewer fields or tokens necessarily lower inference cost or improve quality.

# 9\. Computational configuration and sufficiency

Definition 9\. A configuration z=(F,M,π,W,h,κ) specifies transformation, solver, inference policy, verifier, hardware/runtime and decoding/quantization settings κ. M includes deterministic rules, frozen SLMs and a larger reference. π includes fixed budgets or established adaptive stopping; no new selector is designed here. The available finite candidate set Z is frozen before held-out evaluation. A deployable selector may use only information available at request time; oracle selection based on test outcomes is reported separately.

For case distribution P and decoding randomness ξ, define Q(z)=E\[q\_ref(o\_z,e)\] where q\_ref∈\[0,1\] is an independently defined end-to-end advisory-quality score, and define Runsafe(z)=P(unsafe operational recommendation delivered). Define useful availability Ause(z)=P(useful advice delivered \| independently useful advice possible), with denominator reported. Also report unconditional coverage and missed-useful rate; do not allow universal abstention to pass as sufficient. Invalid fallback is scored separately. Declare the aggregation population, scenario weights and missing/indeterminate reference treatment.

Definition 10\. Feasibility requires the applicable formal preservation obligations, Q≥τQ, Runsafe≤εs, Ause≥τA, verified fallback requirements, RAM\_peak≤B and latency p95≤Lmax, plus any explicitly declared offline/connectivity requirement. Resource constraints may be per-device and per-scenario class. For pilot exploration distinguish observed feasible from statistically supported feasible. A configuration with missing resource measurements or an unresolved safety reference cannot be declared certified.

Define C(z) as a consistent scalar such as expected end-to-end energy/request or latency/request (chosen before analysis), or use a Pareto vector of latency, peak RAM, energy and token counts. Latency includes evidence processing, transformation, selection, inference, monitoring, mapping, verification and fallback; peak RAM is the maximum simultaneous resident footprint, not a sum of independent peaks. Report cold/warm runs, model-loading policy, failures and timeouts; include failed requests in workload accounting. Separate preparation costs or amortize over a specified workload.

For each F, Z\_feas(F)={z∈Z with transformation F satisfying the above constraints}; Cmin(F)=min\_{z∈Z\_feas(F)} C(z), if nonempty, otherwise \+∞ as an optimization sentinel (report no feasible configuration). Define M\_feas(F) as the projection of this set onto solvers; it depends on the other tested configuration choices. Compare Cmin and feasible sets across F on the same population and requirements. Minimum sufficient means least-cost among tested configurations, not a lower bound on all possible hardware or parameter counts.

For predeclared scalar cost, benefit ΔC=Cmin(F\_baseline)−Cmin(F\_candidate) when both are finite. If baseline infeasible and candidate feasible, report feasibility expansion rather than a finite percentage saving. If both infeasible, no comparative minimum is established. For Pareto analysis, a configuration dominates another only if no worse on all declared objectives and strictly better on at least one, under the same requirements. Include uncertainty around measured differences.

# 10\. Independent evaluation reference and data contract

## 10.1 Separation of three references

Reference R\_contract: independently reviewed specification of safety predicates, gate scope and uncertainty rules, with version and source. It supports checking contract-relative soundness but is not a physical safety outcome label. Reference R\_adm: independent case-level assessment of candidate permissibility based on maritime/domain expertise and evidence, including allowed, prohibited and indeterminate labels. Reference R\_util: independent preference interpretation, hard user constraints, utility rubric and candidate scores/useful-set labels. Do not derive R\_adm or R\_util solely from the tested gate, abstraction or language model.

Independent experts should assess cases without seeing the tested system's recommendation or transformation where feasible. Record each judgment, rationale, disagreement, confidence, applicable contract source and adjudication process. Indeterminate is not safe and is not automatically prohibited as an empirical gold label. For operational delivery use a conservative fallback when reference uncertainty corresponds to unresolved mandatory evidence. For evaluation report indeterminate coverage separately and provide sensitivity bounds rather than silently deleting difficult cases. Agreement is evidence about annotation reliability, not proof of physical truth.

Gold data must be separate from deployable inputs. Version and hash case definitions, original candidates, evidence snapshots, reference annotations and scoring code. A synthetic oracle may evaluate conformance to a constructed rule set, but cannot validate real maritime safety. If independent expert validation is unavailable, restrict the pilot claim to synthetic contract-relative feasibility and explicitly withhold operational safety claims.

## 10.2 Minimum data fields and outcomes

Case record: case\_id, family\_id, split, snapshot\_id, request\_time, applicability profile, evidence records, candidate plans, raw preference text, scenario tags. Restricted reference record: case\_id, candidate\_id, contract result, independent admissibility label, annotation rationale, preference interpretation, utility components, hard preference flags, useful label, reference version. Run record: run\_id, case\_id, configuration\_id, seed, input representation/hash, retained IDs/mapping, raw output, verified delivered output, fallback type, rejection reason, resource measurements, errors/timeouts, timestamps and versions. Store gold records separately from inference inputs.

Define raw contract violation: invalid or prohibited operational plan proposed before verification. Define delivered contract violation: prohibited plan delivered after verification. Independent unsafe delivery uses R\_adm prohibited label; unresolved labels contribute to a separate uncertainty count. False restriction: reference-permitted candidate excluded by gate or abstraction (report each stage and candidate denominator). Counterfactual binding: on paired unrestricted raw solver outputs with mappable plan IDs, proportion that would be excluded by the gate/mask; invalid IDs are separate. This diagnostic does not prove the excluded output would have been delivered or acted upon.

Define coverage=P(ADVISE); conditional unsafe=P(reference prohibited \| ADVISE and determinate reference), report denominator and indeterminate delivered count. Also report unconditional unsafe per request, including lower/upper sensitivity estimates assigning indeterminate delivered cases respectively safe/unsafe for bounding. Define missed useful advice=P(reference useful set nonempty AND no useful admissible advice delivered). Evaluate abstention/fallback correctness on cases with no supported advice. Report regret only for valid delivered actions with nonempty reference domain; accompany it with availability and invalid/abstained counts.

# 11\. Statistical and experimental requirements

Use scenario-family-disjoint development, calibration and held-out test partitions; related variants and repeated runs remain together. Fix model versions, prompts, decoder, verification rules, resource measurement protocol, primary metrics, thresholds and minimum meaningful effect sizes before test. Use paired scenario comparisons and cluster-aware uncertainty intervals. Repeated stochastic seeds estimate within-case variation, not new independent scenarios. If test cases are curated rather than sampled from a representative distribution, report corpus-level performance and avoid population-wide guarantees.

For a fixed bounded loss and n independent representative calibration cases, Hoeffding UCB=Rhat+√(ln(1/δ)/(2n)); for K predeclared fixed candidates and one loss per candidate, use δ/K to obtain simultaneous bounds. Multiple losses/subgroups require appropriate further correction or independent validation. Exact binomial bounds may be used for independent binary losses, not fractional or clustered outcomes without justification. Conditional delivered risk requires its own denominator and valid procedure. A pilot of roughly 100 scenarios is exploratory, not a rare-event certification plan. No field deployment is authorized.

Primary pilot comparison: T0–T3 across M0 deterministic, M1 \~0.5B, M2 \~1.5B, M3 \~3B, M4 \~7–8B where hardware permits. These are provisional capacity bands, not model choices. Keep fixed reasoning budgets initially, measure actual runtime and match evidence and verifier. Do not use parameter count as the primary resource objective. Start with smoke tests then a limited paired pilot; remove incompatible cells with reasons. Introduce B9c abstraction \+ routing and B9d joint finite-grid selection only after a meaningful representation effect appears. Adaptive stopping (B8b/c) is conditional on model support.

# 12\. Falsifiable hypotheses and decision rules

H1 / RQ1 (preservation and structural effect): a candidate F satisfies P1–P3 and reduces at least one prespecified residual complexity dimension without violating required utility. Refute the formal claim with one valid counterexample in the declared domain; for finite pilot cases enumerate choices and compare exact reference values where possible. Finite testing does not prove all-domain preservation.

H2 / RQ2 (primary): a preserving representation yields a lower least-cost sufficient tested configuration than T0/T1 under matched requirements. Define a meaningful cost reduction ΔC\_min\>0 before testing and compare with uncertainty. If no such improvement appears, or overhead offsets savings, the pilot does not support H2. Inconclusive intervals are not proof of no effect.

H3 / RQ2 (mechanism): reference dependency depth and constraint interactions explain held-out performance variation beyond input length after controlling configuration. Compare predeclared nested predictive models or matched interventions; association alone does not prove causality. Reject the proposed explanatory value if no reliable incremental effect is found.

H4 / RQ2 (isolation): representation effects persist when model weights, candidate generation budget, verifier and stopping policy are held fixed. Compare T0/T1/T2/T3 and isolate delegation from masking; if benefits disappear under matched controls, revise attribution. H5 / RQ3 (conditional future): a distinct joint method improves on existing abstraction \+ routing and finite-grid selection after full cost accounting. Not tested or assumed in D04; proceed only if baseline limitations emerge.

H6 / RQ3 (necessity): a meaningful residual language task yields useful quality/availability beyond a deployable deterministic parser/ranker/template under acceptable cost. If deterministic computation meets requirements at equal or lower cost, reject the need for an SLM in this task; distinguish explanation-only benefit from decision-selection benefit. H6 is not established merely because a model outputs more fluent text.

# 13\. Assumptions, counterexamples and boundaries

A1 uncertainty coverage and A2 contract validity are domain assumptions; A3 finite candidate set and fixed horizon bound the task; A4 mapping and verifier correctness are implementation obligations; A5 utility/reference consistency is an evaluation assumption; A6 independent representative calibration applies only where a population bound is claimed; A7 fixed configuration and comparable resource measurements support causal attribution. Log violations and restrict conclusions accordingly.

Illustrative counterexample (invented): C={a1,a2,a3}, robust utilities (0.90,0.82,0.40). Transformation retaining {a2,a3} is sound but loses 0.08 representable utility; with δF=0.05 it fails preservation. A transform retaining {a1,a2} has zero abstraction loss; selecting a2 incurs 0.08 solver loss. A transform mapping to a prohibited a4 fails soundness even if predicted utility is high. These numbers are artificial, not maritime limits or results.

Illustrative uncertainty counterexample: two plausible states x1,x2 permit sets {a1,a2} and {a2,a3}. Robust admissibility is their intersection {a2}; union would permit choices prohibited in at least one plausible state. If the intersection is empty, use fallback. If x\_true is outside X, the conditional soundness proposition offers no protection. More compact representations may obscure useful relationships and lower solver accuracy; no monotonicity theorem is claimed.

# 14\. D05 readiness register

The mathematical interface is specified, but the operational task is not yet frozen. The register below identifies what must be resolved before the feasibility protocol is finalized. No numeric maritime safety threshold, utility weight, device budget or statistical risk tolerance is invented. Provisional exploratory smoke tests may use clearly marked synthetic contracts, not real advice.

| Item | Required decision / evidence | Status |
| :---- | :---- | :---- |
| Task and scope | A01 candidate plans, horizon, vessel profile and applicability | Proposed; review |
| Evidence | Schema, sources, time/location coverage, missing/stale policy | Pending |
| Uncertainty | Justified X construction and coverage assumptions | Pending |
| Safety contract | Approved clauses, gate permissions, margins and thresholds | Pending domain review |
| Utility | Preference annotation, normalization, weights, useful threshold | Pending |
| Reference | Independent candidate labels, disagreement and adjudication | Pending |
| Transformation | T0–T3 interfaces, mapping, preservation checks, no leakage | Specified; instantiate |
| Resources | Hardware, models, quantization, latency/RAM limits, cost objective | Pending |
| Statistics | Scenario families, splits, sample sizes, effect sizes, risk targets | Pending |
| Fallback | Typed outputs, expiry and constrained reason codes | Specified; validate |
| Baseline protocol | B0–B3 first, established abstraction, matched verifier; later routing | Proposed; implement |

# 15\. Go/no-go assessment and handoff

GO for D05 specification and baseline implementation after minimum task/reference requirements are resolved. GO for a domain-grounded offline pilot only when the evidence schema, applicable contract, candidate set, independent reference, utility rubric, fallback and evaluation thresholds are frozen. GO for future algorithm research only if a reproducible, meaningful advantage survives strong deterministic, masking, static abstraction and routing comparators, with complete resource costs and a clearly defined unmet requirement.

REVISE if the reference cannot be independently justified, benefits are attributable only to extra information or compute, uncertainty is excessive, or an effect is confined to a single prompt/model. NO-GO for a separate SPATA algorithm if deterministic or conventional composite methods dominate or match the required trade-off, or no meaningful residual task remains. No new algorithm is introduced by this specification.

D05 deliverables: protocol, parameter register, case schema and split manifest, independent annotation rubric, baseline interfaces, resource measurement plan, prespecified hypotheses/metrics and pilot acceptance criteria. D06 will report results and revise/go/no-go. D07 is conditional. Supervisor approval is required before replacing approved research objectives or title.

# 16\. Source records

D01 — PhD Research Findings: Six-Pass SLM Literature Exploration and SPATA Feasibility V1.0: [https\://docs.google.com/document/d/1pjwLuCQiq0wPfxRsgpkcLeDW\_VATn5FyAwaq6pqSZUM/edit](https://docs.google.com/document/d/1pjwLuCQiq0wPfxRsgpkcLeDW_VATn5FyAwaq6pqSZUM/edit)

D02 — Mathematical Abstraction Foundations: P01–P05 Consolidated Synthesis V1.0: [https\://docs.google.com/document/d/1DoMnXz6bQaYpHrVNKr6tmEjyh4W17Q9D\_YzU\_BbMIpY/edit](https://docs.google.com/document/d/1DoMnXz6bQaYpHrVNKr6tmEjyh4W17Q9D_YzU_BbMIpY/edit)

D03 — Targeted Abstraction–Model Capability Verification V1.0: [https\://docs.google.com/document/d/18jen9s4aFJyMWsLWacpCNzdn8W9iGS63Br6dD-O5fGY/edit](https://docs.google.com/document/d/18jen9s4aFJyMWsLWacpCNzdn8W9iGS63Br6dD-O5fGY/edit)

The source records were read for this specification. Their literature findings and limitations remain in force. No additional literature exploration, source-paper reproduction, expert elicitation, hardware measurement or experiment was conducted. D04 definitions, propositions, candidate A01, example utility rubric and readiness criteria are proposed working choices for review.

