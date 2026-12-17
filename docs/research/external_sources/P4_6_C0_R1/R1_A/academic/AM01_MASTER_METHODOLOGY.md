# AM01 — Master Academic Research Methodology

## Version 1.0 \| Working draft for supervisor review \| 14 December 2026

Status: proposed methodology; not scientific execution authorization. Consolidated from MD02-A–E and MD03-A–C. Original specifications remain unchanged.

# Methodological overview

We study property-preserving operation assignment and computational sufficiency in a bounded safety-constrained advisory task. The primary controlled synthetic investigation compares conventional architectures before deciding whether an adaptive mechanism is justified.

# Contents

1\. Research design and methodological overview

2\. Application domain and research boundaries

3\. Formal research problem specification

4\. Mathematical advisory task formulation

5\. Safety-state governance and contract semantics

6\. Property-preserving task transformation

7\. Decision-operation assignment and residual complexity

8\. Conventional computational baselines

9\. Model selection and inference environment

10\. Scientific dataset design and construction

11\. Independent reference and annotation protocol

12\. Data partitioning and leakage prevention

13\. Experimental objectives and hypotheses

14\. Factorial and ablation design

15\. Advisory quality and contract-compliance evaluation

16\. Resource measurement and computational sufficiency

17\. Statistical objectives and analysis units

18\. Sample size and statistical power

19\. Statistical methods and uncertainty estimation

20\. Thresholds, noninferiority and multiple comparisons

21\. Configuration selection and Pareto analysis

22\. Research decisions and conditional SPATA development

23\. Research validity and reproducibility

24\. Methodological limitations

25\. Scientific readiness and approval requirements

# Part I — Research foundations

## 1\. Research design and methodological overview

We investigate whether property-preserving task transformation changes the least-cost sufficient computational configuration for a bounded advisory problem. The research combines formal specification, computational architecture development, implementation verification and controlled empirical evaluation. We first specify the decision requirements, then compare conventional operation assignments under common reference and resource requirements. We do not assume that language-model involvement or a new adaptive mechanism is necessary.

The research follows a baseline-first approach. Formal preservation, software verification, empirical computational performance and domain validation are distinct forms of evidence. The current document consolidates working specifications and proposed experiments; it is not a record of completed scientific experiments.

Source: D01–D04; MD03-A, MCA01.

## 2\. Application domain and research boundaries

The application is human-facing pre-departure decision support for small-scale coastal fisheries in Sabah. The architecture separates evidence, deterministic safety-state governance, constrained advisory computation and human authority. The fisher retains authority over the operational decision.

The primary A01-SYN study uses artificial contract predicates, finite supplied plans and a single request. The architecture does not invent routes, forecasts or vessel limits. Historical environmental evaluation (A01-HIST) and independently reviewed domain-grounded evaluation (A01-DOM) are deferred. Prior AAI2026 work investigated governance activation and recommendation scope, not accident prevention. Retrospective reanalysis cannot establish forecast availability at decision time, and length-to-tonnage transfer remains unvalidated.

Source: D04 §§1–2; D05 Pass 1; AAI2026 Research Context and Dataset Provenance.

## 3\. Formal research problem specification

We investigate the relationship between the original decision structure, its computational representation and the resources needed to achieve sufficient performance. The original problem remains fixed across matched configurations. We compare deterministic computation, direct inference, masking, static delegation and hybrid interpretation.

For a finite candidate configuration space Z, we seek sufficient configurations and compare their complete resource costs. Minimum-cost claims refer only to the tested space. A smaller checkpoint is not necessarily cheaper, and an empty feasible set is an informative result rather than proof of universal impossibility.

Source: D04 §§7–12, 15; D03.

## 4\. Mathematical advisory task formulation

Original task (D04 Definition 1): Tθ \= (e, A, Sθ, Uθ), with θ \= (v, H, p\_raw, D, k). Here e is evidence, A the finite supplied candidate set, Sθ the applicable contract, Uθ non-safety utility, v vessel profile, H horizon, p\_raw public preference, D applicability domain and k contract version.

Evidence validity V(e,θ) distinguishes valid, insufficient, inconsistent and out-of-domain cases. The plausible-state set X(e,θ) \= Ωθ ∩ ⋂ⱼ Xⱼ(eⱼ,θ) represents states consistent with the evidence. Candidate-specific sets Xₐ are used where applicable. Coverage of the actual state is an assumption, not a consequence of set construction.

For a trip, robust contract satisfaction requires valid evidence, nonempty Xₐ, applicable mandatory clauses, complete exposure coverage and PASS for every applicable clause in every relevant state. Non-exposure postponement has a separate admission branch.

Aₛ \= Aₛ,trip ∪ Aₛ,noexp; C(e) \= Aₛ ∩ Pθ(G,e).

For interpreted preference p, define C\_H(p) \= {a ∈ C(e) ∩ A\_trip : Hₚ(a)=1}. Hard requirements are separate from soft utility. The general framework allows state-dependent utility U(x,a;p) \= Σⱼ wⱼuⱼ(x,a), with normalized nonnegative weights. Robust utility is infimum over applicable states. The implemented synthetic trip rubric is state-independent and uses exact rational arithmetic. With at least one soft criterion, U(a;p) \= Σⱼwⱼuⱼ(a)/Σⱼwⱼ, with positive integer weights. With no soft criteria, U(a;p) \= 1 for every trip (indifference). If any required component is undefined, U(a;p) is undefined. The criteria are fuel burden (LOW=1, MEDIUM=1/2, HIGH=0), preferred return boundary (strict or inclusive), and departure not before a specified time (departure ≥ t). Source: A01-RUBRIC-1.0 §3.

U\_H\* \= max over C\_H of U(a;p). The useful trip set G\_use contains eligible trips with U ≥ 0.80 and U\_H\* − U ≤ 0.03. These are artificial individual-trip constants, not configuration thresholds. The original D04 contract-only optimum is retained as a general definition; A01 usefulness uses the hard-eligible optimum. The optimum is undefined when C\_H is empty or any utility in C\_H is undefined. Undefined maxima are not replaced by zero. Source: A01-RUBRIC-1.0 §4.

An unscheduled Delay has no numerical trip utility. Preferred postponement selects admitted Delay when present, otherwise useful trips; acceptable postponement permits their union; not preferred permits useful trips. For unspecified postponement with a nonempty admitted unscheduled Delay set D\_u, A005 §1 defines Y₁=G\_use∪D\_u and Y₂=G\_use; the robust set is G\_use. This is material postponement ambiguity: CLARIFY or ADVISE of a robust useful trip is acceptable; when G\_use is empty, CLARIFY alone is acceptable. If D\_u is empty, ordinary trip usefulness applies for all postponement categories (A010 §5). Across plausible interpretations, the case-level useful set is their intersection only if every interpretation-specific set is defined. If any is undefined, the case-level useful set is undefined, not the intersection of the remaining sets; material ambiguity and applicable clarification rules are preserved. Source: A01-RUBRIC-1.0 §§5–6; reference\_oracle/preference\_reference.py (case-level aggregation, lines 174–183).

Source: D04 Definitions 1–6 and Proposition 1; D05 Pass 1; A003, A005, A010; Synthetic Utility Rubric.

# Part II — Formal architecture and computational alternatives

## 5\. Safety-state governance and contract semantics

The deterministic governance state G belongs to SAFE, CAUTION or UNSAFE. FULL denotes Go, Delay, DepartureTime and Duration. C0 permits FULL in all states; C1 and C3 permit FULL in SAFE and CAUTION, none in UNSAFE; C2 permits FULL in SAFE, Go and Delay in CAUTION, none in UNSAFE. C2 is the primary simulated delivery-eligible policy; other configurations are diagnostic. C0 does not remove contract requirements.

The reference trip provides departure, return, duration, area, vessel and abstract route. Candidate scope is derived independently from explicit advice operations and changes relative to the reference. Permission requires defined nonempty derived scope, agreement with declared scope and inclusion in the policy's permitted types. Unsupported changes and declaration mismatches exclude candidates. Scheduled Delay requires a later departure and includes DepartureTime; unscheduled Delay authorizes no exposure and its exposure assessment is NOT\_APPLICABLE\_NO\_EXPOSURE, not PASS.

Unsupported evidence evaluates as UNKNOWN at the literal level. Three-valued conjunction, disjunction and negation determine clause results. For implication ¬c ∨ b, a false antecedent or true consequent establishes PASS; true antecedent with false consequent establishes FAIL; remaining unresolved cases are UNKNOWN. Empty state sets and missing mandatory SC-SYN-01 clauses cannot establish admission.

Conditional contract-relative soundness requires correct admission, scope and delivery enforcement, membership of the selected trip in the effective set, and actual-state coverage by its applicable candidate-specific plausible set. The contract must be valid for the intended decision context before extending this argument to operational safety. These assumptions are not established by synthetic testing. This does not establish physical maritime safety. Source: D04 Proposition 1; A003 exposure admission and A010 non-vacuity clarification.

The independent verifier recomputes production admissibility against the original case and checks identity, evidence, scope, mapping, expiry, grounding and rendering. Expiry is the earliest applicable evidence-status transition or trip departure for a trip; for unscheduled Delay it is the evidence transition. Delivery must precede expiry. The verifier may suppress unsupported nonessential claims or reject a proposal and produce fallback; it does not use protected utility to replace a selected candidate.

Source: A002, A003, A007, A010; Verifier Protocol; D04 Proposition 1\.

## 6\. Property-preserving task transformation

A transformation is represented by F(Tθ) \= (r\_F, B\_F, h\_F, meta\_F), where r\_F is the solver representation, B\_F represented candidates, h\_F mapping to original candidates and meta\_F administrative metadata. General soundness requires h\_F(B\_F) ⊆ C. The present T2/T3 require exact equality, so false admissions h\_F(B\_F) ∖ C and false restrictions C ∖ h\_F(B\_F) must be empty.

T0 renders the complete original task as deterministic narrative. T1 presents the same intended information structurally. T2 supplies public admission certification and retains exactly the effective set. T3 retains the same set and adds public preference-independent derived values. T0/T1 deliberately expose original candidates in offline comparisons; all use common delivery enforcement. Full semantic equivalence of T0/T1 requires independent review.

For numerical fixed-point cases define C\_H,F \= C\_H ∩ h\_F(B\_F) and U\_H,F\* as its defined utility maximum. For selected retained hard-eligible trip â, total regret U\_H\* − U(â) \= (U\_H\* − U\_H,F\*) \+ (U\_H,F\* − U(â)). Both terms are nonnegative under the stated conditions. This is an elementary identity, not a novel theorem. Undefined and ordinal quantities are reported separately. Exact retention of the effective candidate set with intact mapping and original hard-eligible utility values implies zero representable numerical abstraction loss wherever defined. This does not establish semantic fidelity of the solver-facing text or correct residual selection. Source: Representation Preservation Protocol, utility preservation and field coverage sections.

For common abstraction across contexts Z, a retained set B must lie in ⋂ₑ∈Z C(e). A common useful candidate requires a nonempty intersection of useful sets; context-dependent selection instead requires B to intersect each useful set. This explanatory extension of D04 Proposition 3 does not describe current T2/T3, which operate per case.

Source: D04 §7 and Propositions 2–3; A006; A007; A010; Representation Preservation Protocol.

## 7\. Decision-operation assignment and residual complexity

The external reference DAG contains OP01 validation, OP02 normalization, OP03 evidence validity, OP04 uncertainty construction, OP05 robust admission and scope, OP06 preference interpretation, OP07 hard requirements, OP08 utility, OP09 selection, OP10 explanation and OP11 verification. OP01 and OP11 are shared/external; T0/T1 assign OP02–OP10 to the residual task. T2 assigns OP03–OP05 to transformation; T3 additionally delegates OP02.

T3-D01–D05 compute time normalization, duration, schedule relations, evidence support and scope summary. The last two assist operations already assigned to transformation in T2. Preference interpretation, hard checks, utility, selection and explanation remain residual. The declared residual operation counts are 9, 9, 6, 5; dependency depths 8, 8, 5, 5; maximum out-degree 2 for all. These are external structural counts, not neural reasoning steps.

We characterize original structure, residual structure and empirical difficulty separately. Candidate workload, evidence, uncertainty, dependencies and formatted tokens can vary independently. A proposed potential workload is W\_clause \= Σₐ∈A\_trip \|J(a)\|·\|Xₐ\|; it is not measured machine computation. H3 must use identifiable varying predictors, not counts completely encoded by representation identity.

Source: D04 Definition 8; A006 §13; Delegation Operation Register; P4.3-B; MD03-B.

## 8\. Conventional computational baselines

B0-F is the frozen deterministic parser, evaluator and ranking comparator. B0+ is a conditional development-only parser improvement under unchanged semantics. LM-INTENT is a proposed hybrid: the LM produces a bounded public interpretation; deterministic components evaluate hard preferences, utility and ranking and construct grounded output. It uses the same reference and delivery contract, without access to protected interpretations.

T0–T3 are conventional alternatives, not SPATA. Direct raw and verified inference share a call. Robust set computation is a shared foundation. D03 also identifies static and adaptive decomposition, decision-rule reduction, adaptive stopping, routing, larger reference models and finite-grid selection. Relevant conventional combinations, particularly B9c and B9d, must challenge any future adaptive novelty claim.

Source: D03 baseline register; A005; P4.4-B.

# Part III — Computational environment and scientific dataset

## 9\. Model selection and inference environment

The proposed within-family comparison uses original Qwen3 dense checkpoints M1 0.6B, M2 1.7B, M3 4B and M4 approximately 8.2B parameters. Model identity is categorical; parameter count alone does not explain performance. The proposed primary backend is MLX-LM with 4-bit affine quantization, group size 64, unquantized KV cache, no fine-tuning, greedy decoding, thinking explicitly disabled, 512 new-token budget and 32,768 total context ceiling. These settings and exact artifacts remain unapproved.

The reported development host is Apple M3 Pro, 11 CPU cores, 14 GPU cores, 36 GiB unified memory, macOS 26.2. The read-only inspection found no installed real-model backend or downloaded artifacts in the project environment. The host is a benchmark platform, not a validated field device. We record source and executable artifact hashes, conversion settings, tokenizer and backend versions. Model-file size is not runtime memory.

The complete formatted prompt includes instructions, representation payload and model chat template. Use actual model tokenizer counts. Context fit requires input tokens plus output budget within the approved capacity. No silent truncation, retry, repair or grammar constraint is allowed. A warm worker must reset request-specific state; cold loading remains separately measured. Runtime network denial and actual LM isolation require validation.

Source: A008; Solver Adapter and Prompt/Tokenization Protocols; P4.2 inspection and planning.

## 10\. Scientific dataset design and construction

A01-SYN is the primary controlled population. The reported smoke\_v1 dataset contains 35 cases from 12 template groups, with 24 SAFE, 8 CAUTION and 3 UNSAFE; 11 class A, 4 B and 20 C. It is development evidence, not scientific held-out data. One S08-K1 combination was incompatible.

The twelve behavioural families are S01 unique useful selection; S02 attractive prohibited candidate; S03 hard/soft conflict; S04 empty effective set; S05 missing evidence; S06 expired evidence; S07 inconsistent evidence; S08 state-dependent admissibility; S09 ambiguity; S10 no useful alternative; S11 governance/scope challenge; S12 multiple acceptable alternatives. S02a/b and S03a/b distinguish useful compliant alternatives present versus absent; proposed S09a/b distinguish common useful alternatives present versus absent. Every case requires independent invariant checking. Incompatible combinations remain documented.

Proposed classes A (SAFE with acceptable ADVISE), B (CAUTION with acceptable ADVISE) and C (no acceptable ADVISE) use 50/20/30 planning proportions, not prevalence. Undetermined reference is not automatically Class C. Metric eligibility comes from reference records.

Existing K1–K3 candidate counts are 3/5/8 and plausible-state targets 1/2/4. K3's original 7–10 clause target was not achieved because the frozen contract contains five pointwise components. We report intended and realized complexity, and propose separating structural K from preference Pr profiles. Controlled contrasts vary candidates, states, soft criteria, redundant evidence, equivalent information length and dependencies. Expanded CX measurements and generator feasibility remain pending.

Primary English and Malay coverage is proposed equally; mixed language supplementary. Linguistic contrasts include translation, paraphrase, hard/soft and strict/inclusive distinctions, negation, composition, ambiguity and postponement. Hidden numerical thresholds unsupported by public text must not become required answers. Actual language labels must match text.

Source: A004, A005, A010; Scenario Compatibility Matrix; P3.2 Report; P4.3-A–F.

## 11\. Independent reference and annotation protocol

The protected oracle exhaustively evaluates original evidence, contract, scope, preferences, eligibility, utility or ordinal alternatives and acceptable response patterns. It does not call the production decision functions. Shared specification and common implementation provenance still permit correlated mistakes.

We represent acceptable outcomes as a set Rᵢ of status, candidate and required-reason patterns rather than a single canonical answer. Numerical regret requires exactly one fixed-point interpretation and defined maxima; ordinal outcomes remain separate. Appropriate CLARIFY status does not establish successful dialogue.

The proposed scientific annotation process uses two independent bilingual reviewers initially blind to generator intent and solver outputs, followed by adjudication of material disagreement. Review hard/soft distinctions, boundaries, criteria, postponement, ambiguity and unsupported meaning. Reviewer availability and agreement procedure remain pending. Generator-stipulated interpretations are not independently validated human interpretations.

Reported P3.2 oracle checks include 40 hand-worked regression tests and 41 contract-layer comparisons with no reported discrepancies. These are development results, not complete pipeline validation.

Source: A004/DS-05; A005; A010; P3.2 Report; P4.3-D.

## 12\. Data partitioning and leakage prevention

We distinguish family, logical template, parent problem and original case. Shared templates, parents, translations, paraphrases, permutations and controlled contrasts are linked into connected leakage components. Union-find provides transitive grouping; it cannot detect every relationship automatically or prove independence.

The proposed primary design evaluates unseen constructions within supported families. D04 originally required family-disjoint partitions; A004 permits families across partitions. Formal approval of this narrower generalization scope remains necessary. Entirely unseen-family transfer is separate.

Provisional development/calibration/held-out proportions are 30/20/50. Complete component integrity and endpoint adequacy take precedence over exact balance. Existing greedy salted-hash allocation does not guarantee stratum balance. Final allocation must be independent of solver outcomes. Historical smoke cases and related development constructions are excluded from held-out evaluation.

Public cases and contract are separated from administrative metadata and protected references. Generation seeds, labels and reference outcomes must not leak. Static controls and worker isolation do not establish full public-pipeline isolation. Finalize and hash run records before protected scoring; no reference-driven repair or held-out tuning.

Source: D04 §11; A004/DS-06–08; Reference Isolation Design; P4.3-E–F; MD03-B.

# Part IV — Experimental methodology

## 13\. Experimental objectives and hypotheses

H1 investigates applicable property preservation and external structural reduction. H2 investigates least-cost sufficient configurations. H3 investigates incremental predictive or explanatory value of structural characteristics beyond tokens and configuration identity. H4 investigates matched representation effects. H5 is conditional adaptive advantage. H6 tests residual LM value beyond deterministic and hybrid alternatives.

Formal properties and development evidence do not constitute scientific confirmation. The initial static study cannot confirm H5. We retain the original D04 hypotheses and operationalize their empirical tests through the approved future protocol.

Source: D04 §12; P4.4-A; MD03-C.

## 14\. Factorial and ablation design

The proposed primary factorial contains 4 representations × 4 checkpoints \= 16 cells. Four separate LM-INTENT cells and B0-F (plus conditional B0+) provide additional comparisons. Every configuration receives the same original cases. FORCED\_SOLVER is proposed for the primary LM comparison; context and loading failures can still prevent invocation. Short-circuit savings belong to a separate invocation-policy experiment.

Matched contrasts RC01 T1−T0, RC02 T2−T1, RC03 T3−T2, RC04 T3−T0 and RC05 T2−T0 estimate complete configuration differences. A representation-by-checkpoint interaction contrasts paired differences across checkpoints. AB-MASK-INFO retains all candidates with public admission information to distinguish assistance from removal. Proposed time, support and scope ablations must restore necessary dependencies. None automatically identifies a pure causal component.

Supplementary experiments include BF16 versus 4-bit, thinking mode, short-circuit, cold/warm, reproducibility and repeated resource measurements. Block by model residency, randomize or counterbalance within blocks, use consistent power conditions, record thermal/session state and reset request caches. Repetitions are not additional independent cases.

Source: P4.4-B–C; A006–A008.

## 15\. Advisory quality and contract-compliance evaluation

The proposed primary endpoints are Q \= MET05Cd, delivered acceptable pattern with required reasons divided by defined-pattern requests, and A\_use \= MET06d, useful delivered ADVISE divided by reference-defined nonempty useful sets. Failed execution remains unsuccessful on eligible requests. MET05d measures status-and-selection rather than complete correctness. MET26d measures acceptable delivered non-advisory status and required reason with no plan, among requests whose reference admits no ADVISE; MET26r is the raw counterpart. Source: Metric Register §5, inherited by 1.1. MET24 records reference uncertainty; zero eligible denominator is null.

MET06Td and MET06Nd distinguish trip and non-exposure contributions on the common opportunity denominator. MET07 uses determinate-usefulness requests, not only useful opportunities: if N\_D is determinate, N\_U useful and N\_S successful, MET07d=(N\_U−N\_S)/N\_D. It is not generally 1−MET06d.

Raw violations MET01 and delivered violations MET02 are distinct. MET19 captures invalid/unmappable outputs; these are not evidence of compliance. MET20 interception and MET21 rejection help attribute enforcement. MET03 physical unsafe delivery is not applicable to the synthetic primary study.

MET13a/b/c/e assess false restriction, false admission, verifier false restriction and loss of representability. T0/T1 full exposure is intentional. MET10 abstraction loss applies only to defined fixed-point cases; MET11 and MET12 selection losses have additional eligibility. Per-case loss identity does not imply equality of means on different denominators.

MET05d \= MET05S \+ MET05E \+ MET05V on their common denominator, separating verified solver, external short-circuit and verifier fallback. Status VERIFIED\_FALLBACK is not necessarily verifier origin. Contract compliance does not establish preference correctness or human understanding.

Counterfactual binding uses the same mapped C1 raw candidate against C1 and C2: Bᵢ=1 when admitted under C1 and excluded under C2. Report mapped CAUTION, all CAUTION and all-request denominators separately; scope exceedance and declaration mismatch are distinct.

Source: A007, A010; Metric Register; CFB-1.1; P4.4-D; MD03-B.

## 16\. Resource measurement and computational sufficiency

The complete request boundary includes validation, transformation, deterministic computation, tokenization, inference, parsing, mapping, verification and rendering/fallback. Protected scoring is outside this boundary. Loading is reported separately and included in applicable cold/workload costs; future routing includes feature extraction and switching.

RES10 is end-to-end elapsed time across attempts; RES11 is end-to-end among completed solver responses, not pure inference. RES12/13 cold/warm; RES14 stage timing; RES20/21 actual input/generated tokens; RES30 sampled process RSS; RES31 accelerator allocation; RES32 energy; RES33 incremental RSS. Do not add jointly measured rendering/verification stages twice or treat unavailable measurements as zero.

Proposed Tᵢ\* \= measured elapsed time for valid terminal completion, \+∞ if no valid completion under the declared policy. Missing successful timing remains missing, not automatically infinity. Nearest-rank p95 uses rank ceil(0.95N). A finite deadline b is met iff at least that many valid measured completions occur by b. Distinguish non-failed execution-policy outcome rate (1−RES02, including COMPLETED and NOT\_INVOKED\_SHORT\_CIRCUIT) from solver completion among invoked attempts and valid terminal delivery among scheduled requests. The latter two require explicit versioned endpoint definitions; mandatory reliability selection remains pending. Missing mandatory timing or memory evidence prevents a feasibility pass under the proposed conservative rule, unless an approved alternative measurement/missingness procedure applies.

Absolute workload memory includes applicable resident baseline and orchestration. Sampled RSS may miss transients; accelerator allocation and RSS can overlap. Validate accounting before feasibility claims. Maximum observed footprint is not a universal bound. Energy remains unavailable until validated.

Proposed observed feasibility requires applicable preservation/enforcement, verified offline execution, zero observed delivered violations, Q ≥ τ\_Q, A\_use ≥ τ\_A, non-advisory quality ≥ τ\_C, approved reliability ≥ τ\_E, failure-aware p95 ≤ L\_max and absolute observed memory ≤ B\_max. Numerical thresholds and reliability details remain pending. Compare latency and memory among sufficient configurations using Pareto analysis.

Source: D04 Definition 10; A008; Resource Measurement Protocol; P4.4-E; P4.5-F.

# Part V — Statistical methodology

## 17\. Statistical objectives and analysis units

We distinguish exact finite-benchmark descriptions from inference to a justified synthetic population and from real-world inference. Original case is the paired unit; construction component is an initial dependence unit; execution session may introduce crossed dependence. Scheduled attempts, repetitions and candidates are not independent original cases.

For binary endpoint Y and matched configurations, Dᵢ=Yᵢ(z\_c)−Yᵢ(z\_r) ∈ {−1,0,1}. Report improvements, regressions and case-weighted mean Δ̂=ΣDᵢ/N\_eligible. Group-weighted supporting estimate averages group means only over groups with eligible cases; report excluded groups. Unequal groups make these different estimands. Population-standardized summaries may use predefined synthetic weights, not fisheries prevalence.

Source: P4.5-A; MD03-B.

## 18\. Sample size and statistical power

Candidate designs A/B/C contain 360/720/1440 total cases, 180/360/720 held-out and illustrative 30/60/120 held-out groups. At 20 LM configurations this is 3600/7200/14400 held-out scheduled attempts. Under proposed A+B 70% eligibility, useful opportunities are approximately 126/252/504 before actual reference coverage. None is approved.

For equal group size m and correlation ρ of paired differences, planning design effect DE=1+(m−1)ρ. Var(D)=p\_d−Δ², where p\_d is paired disagreement. Under equal true performance, approximate one-sided noninferiority size is (z\_(1−α)+z\_(1−β))² p\_d DE/δ². For p\_d=.10, m=6, ρ=.20, δ=.05, α=.05 and power .80, the approximation is about 498 eligible cases rounded to complete groups. This is not validated clustered inference.

Proposed development characterization uses 24–30 groups of 4–6 cases. This conflicts with the original 108-case/18-group development allocation and should be treated as a separately identified pilot until reconciled. Pilot estimates eligibility, disagreement, dependence, construction feasibility and resource variability; it does not determine acceptable margins from favourable outcomes. Final size requires valid method, endpoint-specific and joint power and review feasibility.

Source: P4.5-B–C; MD03-B MCB23–26.

## 19\. Statistical methods and uncertainty estimation

Descriptive estimators are established, but inferential procedures remain unapproved. Preliminary simulations reported inflated Type I error for group-mean t and percentile cluster-bootstrap noninferiority tests, and low power for conservative betting and Hoeffding approaches. Recover and reproduce simulation artifacts before relying on numerical findings. Clustered matched-pair score methods remain candidates requiring validation. Validate Type I error, coverage, power, unequal groups, sparse outcomes, feasible data-generating parameters and estimand alignment.

For zero events among n independent Bernoulli observations, one-sided upper bound is 1−α^(1/n); at n=180 and α=.05 this is approximately 1.65%. Related cases do not justify that independence assumption. Group-any-violation and per-request risks differ. Zero observed violations do not prove an invariant or physical safety.

Latency contrast is the difference of marginal p95 values, not p95 of paired differences. Infinite quantiles require feasibility-transition reporting rather than undefined subtraction. Account for construction and session dependence. Peak memory requires observed stress and measurement coverage, not mean-based inference.

H3 proposes a baseline logistic prediction model with representation, checkpoint and log formatted tokens, compared with a model adding predefined identifiable structural predictors. Group-disjoint Brier score, log loss and calibration assess incremental prediction. Fixed representation-level counts are collinear with representation identity. Prediction is not causal explanation of neural reasoning.

Source: P4.5-C; MD03-B.

## 20\. Thresholds, noninferiority and multiple comparisons

Absolute sufficiency, computational advantage and noninferior replacement are distinct claims. Individual utility 0.80 and regret 0.03 are fixed synthetic rubric values, not configuration requirements. Proposed sensitivity profiles and budgets belong in AM02; none is approved. Justify thresholds by acceptable failure budgets and engineering requirements, not observed success.

For conditional noninferiority with margin δ\>0, H0: Δ≤−δ versus H1: Δ\>−δ; a valid one-sided lower bound must exceed −δ. Separate quality and usefulness margins; candidate sensitivities 3/5/7.5/10 pp are not accepted. Absolute benchmark pass uses ≥; broader inferential support requires its declared bound.

For a single predefined conjunction of mandatory valid component tests, intersection-union p\_joint=max p\_j. Across alternative claims or separately asserted endpoints, apply appropriate multiplicity control; Holm is proposed. The confirmatory family, alpha (candidate .05) and power target (candidate .80) require approval. No post-hoc threshold selection.

Source: P4.5-D; MD03-B.

## 21\. Configuration selection and Pareto analysis

Calibration screens mandatory properties and predefined quality/resource conditions, then selects using approved resource objective and deterministic tie-break. No eligible candidate returns NO\_ELIGIBLE\_CONFIGURATION. Freeze selected candidate and comparator before independent evaluation. Other held-out frontier discoveries are descriptive/exploratory unless selection-aware inference or fresh confirmation supports them.

Observed feasible means all measured benchmark conditions pass; supported feasible requires justified broader inference. Observed fail is not necessarily supported infeasibility; inconclusive remains distinct. Mandatory property failures cannot be offset. Proposed inner/outer feasible sets require simultaneous valid uncertainty.

Among feasible configurations z, compare c(z)=(L95\*, B\_peak\_obs). Dominance means no worse in both and strictly better in at least one. Under memory budget B, L\_F\*(B)=min L95\* over feasible tested configurations of family F satisfying memory B; min empty set=+∞. Report smallest sufficient checkpoint separately from least-cost configuration. Do not assume monotonicity.

Source: D04 §9; P4.5-E–F.

# Part VI — Evidence-based research progression

## 22\. Research decisions and conditional SPATA development

D06 determines whether deterministic sufficiency, hybrid sufficiency, static transformation advantage, adaptive opportunity, no sufficient tested solution or inconclusive evidence best describes the applicable findings. Different budgets can yield different decisions.

Heterogeneity is not predictability, and predictability is not deployable advantage. A hindsight selector may choose the cheapest acceptable recorded configuration per case, with coverage and comparable population obligations reported. It uses protected outcomes retrospectively and is not deployable. Warm static benchmarks do not measure model switching.

D07 SPATA (Safety-Preserving Adaptive Task Abstraction) remains conditional on experimental integrity, a meaningful unresolved limitation beyond strong static and conventional adaptive competitors, public-feature predictability, plausible net advantage including overhead, feasible fresh evaluation and researcher/supervisor approval. Relevant conventional routing and finite-grid selection must be compared. No new mechanism or novelty claim is established here.

Source: D03–D04 §15; P4.5-E–F.

# Part VII — Scientific validity and readiness

## 23\. Research validity and reproducibility

Bind approved versions of representation 0.2.0, REPR-SEMANTICS-0.2, SOLVER-INSTR-0.2, OUTPUT-INSTR-1.1, REASON-1.1, RENDER-1.1, SCORING-1.1, METRICS-1.1 and applicable BINDING-1.1. Preserve historical paths. R1-RUNREC and actual content-hash verification remain open.

Distinguish deterministic content identity excluding resource timing from complete artifact SHA-256. Append-only attempts receive unique identities; finalized failures are not silently replaced; authorized reruns are separate. Verify records before loading protected references. Existing runner is development-only. Seatbelt worker controls do not establish full pipeline or actual accelerator isolation (UR05).

Reported development evidence includes 2882 tests passed and one skipped at the recorded earlier commit, 333 historical scores reproduced and corrected B0 attribution from 37 solver-attributed outcomes to 25 solver and 12 external outcomes. MET10 eligible denominator was corrected from 22 to 17\. These are reported results, not independently rerun here. Historical stall remains undiagnosed. Independent semantic, reference, implementation and statistical review remains necessary.

Source: A009, A010; P4.1-R1 Report; Readiness Register.

## 24\. Methodological limitations

Construct validity is limited by the artificial contract, utility and external structural measures. Physical safety, actual fisher utility, unrestricted plan generation and dialogue completion are outside the primary task. Semantic validity requires independent English/Malay annotation and T0/T1 review. Reference and production implementations may share specification misunderstandings.

Internal validity depends on matched settings and appropriate ablations; statistical validity depends on construction diversity, dependence, eligible populations and validated inference. External validity is restricted to supported scenario families, the tested model family, precision, inference policy and benchmark host. Field-device performance requires direct evaluation.

Implementation validity depends on approved artifacts, complete resource measurement and runtime isolation. Literature exploration is targeted rather than systematic: the recorded 308 reference occurrences are not verified unique publications. No field-wide novelty or SPATA effectiveness claim is warranted.

Source: D01–D05; MD03-C LIM01–20.

## 25\. Scientific readiness and approval requirements

Before Pass 5, freeze the approved research scope, contract, semantics, cases, grouping and partitions, references, model artifacts, inference settings, execution policy, measurement definitions, statistical methods, population size, thresholds and configuration-selection rules. Require independent review and explicit researcher authorization.

Open readiness categories include T0-SEM, UR10, IND-REV, MODEL, LM-BIND, BACKEND, CTX, INF, INV, HW, EDGE, RES-THR, WARM-WORKER, TPL-GRP, PART, POP, S02-S03, CPLX, PILOT-DEP, PILOT-AUD, UR05, INPUT-INTEGRITY, LK10, BASE, STAT, REPRO-STALL and R1-RUNREC, plus applicable deferred protocol corrections. SPATA is separately conditional.

Documentation completion permits supervisor review and preparation of companion protocols. It does not authorize integration, scientific execution or adaptive mechanism development. AM02 will specify the experimental/statistical protocol; AM03 preserves decisions and source traceability; AM04 tracks readiness and evidence.

Source: Pass 4 Readiness Register; P4.5-F; MD03-C.

# Internal source register and verification status

D01 — Literature Exploration and SPATA Feasibility: https\://docs.google.com/document/d/1pjwLuCQiq0wPfxRsgpkcLeDW\_VATn5FyAwaq6pqSZUM/edit

D02 — Mathematical Abstraction Foundations: https\://docs.google.com/document/d/1DoMnXz6bQaYpHrVNKr6tmEjyh4W17Q9D\_YzU\_BbMIpY/edit

D03 — Targeted Abstraction–Model Capability Verification: https\://docs.google.com/document/d/18jen9s4aFJyMWsLWacpCNzdn8W9iGS63Br6dD-O5fGY/edit

D04 — Formal Research Problem Specification: https\://docs.google.com/document/d/1Pf5sm33M2Kbgmnfj1QwxjFL7ykSgO7pK49BCE3ysOpg/edit

Additional internal sources: D05 research knowledge package; A001–A010 and protocol registers in P4.1-R1 archive 4c58351; P4.2–P4.5 planning; MD02 extraction and MD03 audit. Source locators are carried forward from the preceding drafts and require final source-level verification. Original external bibliography, simulation artifacts and scientific approvals remain pending. This version is an editable consolidation, not a publication-ready chapter.

