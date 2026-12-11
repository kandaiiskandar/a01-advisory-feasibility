# D02 — Mathematical Abstraction Foundations

## Phase 1, Pass 1 \| P01–P05 consolidated synthesis \| V1.0 \| 10 December 2026

Research decision: Conditional GO for focused novelty verification and a small feasibility experiment. Do not commit to SPATA as a novel algorithm yet.

# 1\. Purpose and scope

This record consolidates the completed L1–L4 and Q1–Q10 analyses of five original papers. It is a synthesis of those analyses, not a fresh full-text audit or a systematic review. It comprises D02.1 (mathematical foundations), D02.2 (functional equivalence), and D02.3 (research gaps and decisions). It follows D01, the six-pass exploratory literature record.

The original research concerns graduated safety-state-gated AI decision support for low-resource coastal fisheries in Sabah. SPATA (Safety-Preserving Adaptive Task Abstraction) is a provisional mechanism intended to transform advisory tasks while preserving safety and utility and reducing total inference resources. The research now emphasizes computational sufficiency rather than generic safety abstraction.

# 2\. Executive synthesis

The five papers establish complementary foundations: approximate policy-value preservation, joint state-action representability, decision-focused outcome folding, logical rule reduction, and robust specification preservation. None of the five directly establishes that a frozen resource-constrained language model can reliably solve a transformed human-facing advisory task with lower total inference cost under equivalent operational requirements. This observation is corpus-limited, not proof of a field-wide gap.

The strongest next step is to test whether the advisory task actually needs a fallible language model and whether a property-preserving transformation changes the least-cost sufficient tested configuration. Existing techniques must be strong comparators, not merely components of a proposed new architecture.

# 3\. D02.1 — Consolidated mathematical foundations

## P01 — Abel, Hershkowitz and Littman (2016)

Near Optimal Behavior via Approximate State Abstraction (ICML). Original source: [https\://proceedings.mlr.press/v48/abel16.html](https://proceedings.mlr.press/v48/abel16.html)

L1 — Problem: reduce a finite MDP state space without unacceptable loss of discounted policy value. The primitive action space is retained. L2 — Sections 2 and 4 define ground and abstract MDPs, aggregation φ, weighted rewards and transitions, and lifting of the abstract optimal policy. Section 5, Theorem 1 and Lemma 1 give the similar-Q bound ΔV ≤ 2ε/(1−γ)². Co-aggregated states must have optimal Q-values within ε for every action. Model, Boltzmann and multinomial similarity give other sufficient conditions under their own assumptions.

L3 — Section 7 and Figure 1: greedy aggregation using optimal ground Q-values, randomized ordering, and equal aggregation weights. NChain, Taxi, Minefield and Random MDP illustrate different compression–value trade-offs. The experiments measure state count and policy value, not total edge inference cost. Computing ground Q-values can negate construction savings. L4 — Adopt mapping, tolerance and original-problem evaluation principles. Utility similarity does not imply hard safety equivalence. Stale evidence, imperfect SLMs and minimum inference configuration are outside the evaluated problem.

Evidence limitations: experiments not reproduced; Lemmas 2–4 not independently audited; apparent notation issue in Equation 34 requires checking before implementation. Proposed utility/solver loss decomposition and safety-equivalence counterexample are our own analyses.

## P02 — Abel et al. (2020)

Value Preserving State-Action Abstractions (AISTATS). Original source: [https\://proceedings.mlr.press/v108/abel20a.html](https://proceedings.mlr.press/v108/abel20a.html)

L1 — Preserve the representation of near-optimal policies when abstract states and temporally extended options replace original decision representations. L2 — Section 3, Definitions 4–5: φ-relative options initiate within an abstract state and terminate on leaving it. The loss is the minimum worst-state value difference over representable policies. Theorem 1 establishes four sufficient conditions; the similar-Q bound is L ≤ εQ/(1−γ). Theorem 2 gives a necessary option-availability condition; Theorem 3 gives hierarchical loss ≤ n(κ+ℓ) under value consistency and policy richness. These tolerances differ from P01 and the bounds must not be directly ranked.

L3 — Section 3.2, Figure 2: Four Rooms, dynamic-programming option construction and Double Q-Learning under different sample budgets. More options can increase learning requirements; random options perform poorly. The experiments distinguish representable quality from attained quality. L4 — Adopt this distinction and option-coverage reasoning. P02 studies executable policies and learning samples, not frozen-model inference, advisory usefulness or independent hard operational safety.

Evidence limitations: proof and implementation appendices were absent from the supplied PDF; the theorem statements were interpreted but full proofs were not audited. No experiment reproduced.

## P03 — Poli et al. (2023)

Ideal Abstractions for Decision-Focused Learning (AISTATS). Original source: [https\://proceedings.mlr.press/v206/poli23a.html](https://proceedings.mlr.press/v206/poli23a.html)

L1 — Reduce an upstream prediction outcome space according to downstream decision loss. L2 — Sections 2–4: finite loss matrix L, H-entropy H(p)=min\_a (Lp)\_a, iterative simplex folding and worst-case set-loss extension. Proposition 1 establishes that folding cannot decrease conservative Bayes-optimal loss. Integral, max-increase and vertex objectives guide greedy merging. The vertex minimum proposition does not certify a bound on arbitrary folding loss.

L3 — Sections 5.1–5.3, Tables 5.1–5.2: wildfire management, active learning and amortized folding. The wildfire experiment reduces 1,600 outcomes to ten and reports downstream loss 0.701 versus 0.723 for location prediction; five sets obtain higher classification accuracy but worse decision loss (0.707). Different class granularities limit accuracy comparisons. The experiment concerns learning over transformed prediction targets, not frozen advisory inference. L4 — Strong direct competitor for construction. Dynamic folding/unfolding is discussed in Section 7 as future work, not evidence of an unresolved problem today. Finite worst-case losses do not enforce independent hard prohibitions.

Independent analytical observations: for the loss matrix with rows (1,0,0) and (0,0,1), merging outcomes 1 and 3 has zero vertex score but increases H-entropy by 0.5 at p=(0.5,0,0.5). This illustrates a proxy limitation, not a reported experiment. An exact worst-case gap can be formulated as one LP per original action: maximize t−L\_a p, subject to t≤B\_b p for every abstract action b, p≥0, sum p=1, with B=folded loss matrix times folding map. Take the maximum across a. This is our proposed reference computation; verify numerical and mathematical details before implementation.

Evidence limitations: reported predictor architecture differs between main text and appendix; vertex pseudocode versus Equation 6 requires clarification; wildfire loss is a proxy; no independent reproduction or timing benchmark. Exact LP reformulation is not a novelty claim.

## P04 — Zhang, Wang and Wang (2003)

A Further Study on Simplification of Decision Tables (ICMLC). Original source: [https\://www\.scopus.com/pages/publications/1542315988](https://www.scopus.com/pages/publications/1542315988)

L1 — Identify alternative minimal rule representations and optimize the selected collection. L2 — Sections 2–3: reducts preserve logical consistency while removing dispensable conditions; the core is their intersection. Minimality (inclusion) differs from minimum (objective optimum). The three selection objectives are fewest distinct reducts, locally shortest reducts followed by coverage selection, and minimum total rule length.

L3 — Algorithm 1 generates reducts; Algorithms 2–4 use greedy coverage and coverage-per-length selection. Section 5 reports O(ns²) for selection heuristics after reduct generation, not full enumeration cost. Section 4 examples report rule counts 146→81, 24→10 and 12→4. These are structural reductions, not measured inference savings. L4 — Adopt reducts and weighted set cover as structural baselines. Finite-table consistency cannot guarantee operational safety outside the represented domain. Preserving a safety-state label need not preserve admissible alternatives or their utilities.

Independent analytical observations: the TSP reduction for length-shortest appears incomplete because tour connectivity and subtour exclusion are not enforced. The abstract weighted set-family problem is NP-hard by the unit-weight special case of hitting set; this does not alone prove hardness for every realizable decision-table reduct family. Exact binary selection with sum of costs minimized and at least one candidate selected per rule provides a bounded-instance reference.

Evidence limitations: no implementation reproduction, incomplete TAE output, ambiguity in initial elimination/minimality checks and loop descriptions. The alternative hardness explanation and out-of-domain counterexample are our analysis.

## P05 — Liu (2017)

Robust Abstractions for Control Synthesis: Completeness via Robustness for Linear-Time Properties (HSCC). Original source: [https\://www\.scopus.com/pages/publications/85019050842](https://www.scopus.com/pages/publications/85019050842)

L1 — Construct finite sound and approximately complete abstractions of uncertain nonlinear discrete-time systems. L2 — Definition 4 requires coverage, common implementing actions with conservative successor sets, and conservative labels. Definition 5 extends the relation to uncertain transitions. Theorem 1 transfers specification realizability from abstract to concrete systems under the stated implementation and labelling conventions. Proposition 4 addresses bounded measurement errors with strengthened labels and (L+1)ε≤δ. Theorem 2 establishes a finite T satisfying S1≼T≼S2 for separated disturbance and labelling margins under the stated regularity assumptions. This is approximate completeness of realizability, not bounded utility loss.

L3 — Algorithms 1–2 construct reachable-set over-approximations and finite quantized transition systems. Equation 11 constrains discretization and approximation errors: δ1+L(η+μ)+η+ε≤δ2, alongside a separate labelling requirement. Section 4 vehicle example reports 12,880 versus 782,691 abstract states and total construction/synthesis times of 15.9 versus 4,616 seconds (derived sums). The disturbance and discretization settings both change, so the cost increase cannot be attributed to disturbance alone. L4 — Adopt robust coverage, conservative assertions, refinement and declared operating envelope principles. The continuous control construction is not automatically necessary for a bounded advisory task.

Evidence limitations: no SCOTS reproduction or machine-checked proof audit; arbitrary compact input quantization needs clarification. Bounded measurement errors do not directly model missing or stale forecasts. Contract-relative one-step admissibility is our adaptation, not Liu’s original theorem.

# 4\. D02.2 — Functional equivalence matrix

Legend: D \= directly addressed in the paper's own problem; P \= partial or related; N \= not directly studied. D does not imply equivalence to SPATA. The matrix is based on the preceding analyses and their source locators.

Matrix rows follow the column order P01 \| P02 \| P03 \| P04 \| P05.

State or outcome representation reduction: D \| D \| D \| P \| D

Joint state-action abstraction: N \| D \| N \| N \| P

Decision-focused construction: P \| P \| D \| D \| P

Attribute/rule minimization: N \| N \| N \| D \| N

Quantitative policy-value preservation: D \| D \| P \| N \| N

Worst-case outcome loss: N \| N \| D \| N \| P

Logical decision consistency: N \| N \| N \| D \| P

Formal specification soundness: N \| N \| N \| N \| D

Approximate completeness of realizability: N \| N \| N \| N \| D

Bounded measurement error: N \| N \| N \| N \| D

Explicit stale/missing operational evidence: N \| N \| N \| N \| N

Learning-resource relationship: P \| D \| D \| N \| N

Frozen SLM inference sufficiency: N \| N \| N \| N \| N

Joint advisory abstraction–solver selection: N \| N \| N \| N \| N

End-to-end advisory inference cost: N \| N \| N \| N \| N

Interpretation: the papers address different mathematical objects. A state aggregation, a temporal option, a prediction outcome partition, an attribute reduct, and a symbolic transition abstraction are not interchangeable. Their guarantees must be adapted rather than transferred without proof.

# 5\. Common preservation framework (provisional)

Define evidence e, a nonempty plausible-state set X(e), original recommendation set A, binary safety contract S(x,a), and utility U(x,a). Let As(e)={a∈A: S(x,a)=1 for all x∈X(e)}. The safety contract requires independent domain validation; uncertainty coverage must be justified. If the uncertainty set or admissible set is empty, use a separately specified fallback. Never infer safety from vacuous universal quantification.

Let F construct an abstract recommendation set AF(e), with a mapping h\_e back to A. Contract-relative soundness requires h\_e(AF(e))⊆As(e). This protects the selected recommendation only if the output is constrained and the mapping correct. Natural-language explanations also require independent validation. Physical safety is not guaranteed merely by agreement with a gate.

Define robust utility Ubar\_e(a)=inf\_{x∈X(e)} U(x,a). For nonempty finite admissible and abstract sets define U\*=max\_{a∈As} Ubar\_e(a), UF\*=max\_{b∈AF} Ubar\_e(h\_e(b)). Require U\*−UF\*≤δF. For a valid actual choice â, total loss \= (U\*−UF\*)+(UF\*−Ubar\_e(â)). The first term is abstraction loss; the second solver loss. This is an elementary decomposition, not a novel theorem. A per-state full-information regret benchmark is a different, potentially stricter reference; report it separately if used.

Define feasible tested pairs (F,M) by contract-relative soundness, bounded abstraction loss, independently measured advisory quality ≥τ, unsafe recommendation risk ≤ε, and device resource limits. Minimize total cost over feasible pairs, including construction, selection, inference, mapping and verification. Choose a defined scalar cost or a Pareto frontier. Minimum sufficient configuration means least-cost among tested feasible configurations, not a theoretical minimum parameter count.

Structural complexity is not a substitute for computational sufficiency. Record attributes, candidate count, dependency structure, tokens and required deterministic operations separately; measure actual performance. A smaller task may be more difficult if it hides useful relationships. Treat this as a testable hypothesis.

# 6\. D02.3 — Research gap and novelty assessment

Eliminate standalone novelty claims for deterministic gating, state aggregation, bounded value loss, joint state-action abstraction, hierarchy, automatic decision-focused folding, worst-case loss, minimal rule representations, robust property preservation, common implementability and bounded measurement uncertainty. These are established foundations.

G1 — Computationally sufficient advisory representation: investigate whether a property-preserving representation can retain useful choices without merely transferring the complete decision computation into preprocessing. Related work: P01–P05. Status: unverified.

G2 — Abstraction–inference sufficiency relationship: characterize whether transformed tasks make lower-resource frozen configurations sufficient under matched safety and utility conditions. P02/P03 demonstrate related learning-resource effects, not this inference claim. Status: central testable hypothesis; novelty unverified.

G3 — Joint representation and solver selection: assess whether selecting both improves a measured feasible trade-off frontier over static abstraction and conventional routing. Resource-aware optimization prior art is substantial and must be compared. Status: conditional algorithmic opportunity.

G4 — Useful availability under evidence uncertainty: investigate loss of useful recommendations from conservative admissibility and distinguish evidence absence from information discarded by abstraction. Robust abstraction foundations exist; the precise advisory contribution remains unverified.

Potential contributions: C1 formal characterization (conditional on a distinct requirement); C2 algorithm (only if strong baselines fail a specified requirement); C3 empirical characterization and performance boundaries (subject to novelty and rigorous evaluation). Do not claim these as completed contributions.

# 7\. Baseline register and feasibility experiment

Use stable identifiers for the next stage. B0 deterministic rules plus conventional ranking/template explanation; B1 original task with frozen SLM (offline diagnostic); B2 same task with verification; B3 contextual action masking; B4 static decomposition; B5 decision-focused folding (vertex and exact/max-gap variants where feasible); B6 decision-rule reduct or exact weighted selection; B7 robust common-admissible-set with optional refinement; B8 resource-aware routing; B9 larger reference model under equivalent safety requirements; P1 candidate adaptive mechanism only if justified. These replace inconsistent provisional B7 sub-identifiers from the individual analyses. Select a manageable representative subset for the pilot rather than implementing every variant.

Pilot design: define a bounded advisory task that requires more than SAFE/CAUTION/UNSAFE classification. Use independently justified scenario permissions and utility references. Compare full and transformed tasks across frozen model configurations with matched prompts, decoding constraints, verification and device settings. Include rule-only ranking using the same preprocessing and evidence. Separate calibration from held-out scenarios and avoid scenario-cluster leakage. No live safety-critical deployment during diagnostic experiments.

Measurements: retained candidate utility, realized advisory quality, independently assessed unsafe recommendation rate, false restrictions, useful availability, abstention, counterfactual binding, end-to-end latency, peak RAM, energy where measurable, tokens and construction overhead. Report uncertainty intervals, scenario breakdowns, failures and total resource costs. Distinguish rejected raw outputs from delivered advice. Specify thresholds before evaluation.

Go criteria: a reproducible resource advantage under equivalent requirements, meaningful advisory value beyond deterministic computation, and a limitation of strong existing methods that warrants a new mechanism. No-go or revise criteria: deterministic dominance, static or established methods matching the candidate, no improvement in sufficient configurations, excessive construction overhead, or inability to justify the safety/utility reference. A negative result is informative; do not force a new algorithm.

# 8\. Next research action — targeted verification

Complete a focused comparison of the closest inference-specific competitors before the pilot: (1) Finding the Minimal Parameter Budget for Implicit Reasoning (Wang et al., Scopus 105057293983); (2) From Complex to Simple: Unraveling the Cognitive Tree for Reasoning with Small Language Models (Yan et al., 2023); (3) Conformal Thinking: Risk Control for Reasoning on a Compute Budget (Wang et al., Scopus 105057137896); (4) Q-tree search (Larsson et al., Scopus 85089292496); (5) resource-aware routing, e.g. RouteLLM and FrugalGPT. These are provisional priority candidates from prior exploration, not newly verified citations.

Extract only the mechanism, assumptions, frozen-model status, task transformation, solver selection, safety definition, resource measurements and functional overlap. Stop broad exploration after this comparison; prepare the formal pilot specification and execute a small baseline-first experiment. Discuss the refined scope with the supervisor before replacing the approved title or objectives.

# 9\. Decision and evidence limitations

Conditional GO. P01–P05 support the mathematical foundations but do not establish SPATA novelty, feasibility or the necessity of an SLM. The completed individual analyses are the source of this synthesis; their full-text locators are retained above. No new proof audit, independent literature search, reproduction, hardware benchmark or empirical result was conducted for this consolidation. All proposed mathematical adaptations, baseline choices and decision criteria remain provisional. This document does not replace D01 or the original papers.

