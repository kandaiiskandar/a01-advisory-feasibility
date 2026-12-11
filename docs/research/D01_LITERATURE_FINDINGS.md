# PhD Research Findings

## Six-Pass SLM Literature Exploration and SPATA Feasibility \| V1.0 \| 10 December 2026

Working research record for supervisor discussion. Status: exploratory synthesis; conditional GO for feasibility investigation, not a verified novelty claim.

# 1\. Executive summary

The research began with a graduated safety-state-gated architecture for AI decision support in low-resource coastal fisheries. The six-pass exploration examined whether externally transforming advisory tasks can make less resource-intensive computational components sufficient without sacrificing specified safety and decision utility. The literature indicates substantial prior art in deterministic gating, decomposition, abstraction, uncertainty handling, model selection and resource-bounded optimization. The proposed Safety-Preserving Adaptive Task Abstraction (SPATA) mechanism remains a candidate, not an established novel algorithm.

The recommended direction is to investigate the relationship between property-preserving task abstraction and minimum sufficient tested computational configuration. Formal construction and configuration selection are conditional methodological contributions; comparative characterization is the empirical foundation. Retain the original safety contract and evaluate rule-only alternatives before assuming an SLM is necessary.

# 2\. Evidence base and review status

The exploratory process comprised six passes and 36 questions. Reference occurrences: Pass 1 \= 79; Pass 2 \= 41; Pass 3 \= 37; Pass 4 \= 54; Pass 5 \= 47; Pass 6 \= 50\. Total \= 308\. Within-pass unique counts were reported as 40 (Pass 2), 33 (Pass 3), 51 (Pass 4), 47 (Pass 5\) and 49 (Pass 6). No verified global unique-paper count is available. The counts describe references retrieved, not papers screened or fully reviewed. Duplicate submissions were excluded where identified.

Sources: user-supplied Scopus AI responses and prior discussion in the research project, including selected publication links identified during earlier synthesis. This is not a systematic review. The present document consolidates earlier findings rather than independently repeating the searches or validating all full texts. Pass 1 was a broad report; the 36-question total is the working count used in the discussion, not an audited search log. Publication dates, exact titles, and algorithmic claims require verification against primary sources.

# 3\. Findings by research pass

## Pass 1 — SLM capabilities and limitations (79 reference occurrences)

The preliminary report identified limitations in reasoning, memory, uncertainty handling and resource use. External runtime verification and hybrid methods may compensate for some weaknesses. Model content safety must be distinguished from physical operational safety. A smaller parameter count does not automatically imply lower total inference cost or better suitability. Priority evidence includes formal relational specifications for SLM runtime validation, selective safety reasoning (EASE), SLM benchmark suitability, and edge deployment.

## Pass 2 — Task complexity and model capacity (41 occurrences)

Task decomposition, constrained generation, problem-space mapping and adaptive reasoning already exist. Distinguish information complexity, reasoning structure and decision-space complexity. Structural output validity is not semantic correctness or operational safety. Constrained decoding can introduce overhead or reduce output quality. The central hypothesis is that changing task structure may make a lower-cost model configuration sufficient, not that a fixed parameter count guarantees capacity. Static decomposition, difficulty-adaptive decomposition and contextual action masking are important comparators.

## Pass 3 — Safety-critical SLM architectures (37 occurrences)

Hybrid safety architectures and runtime assurance are established. Candidate competitors include risk-triaged healthcare guidance, runtime-assured intelligent vehicle decisions, formal SLM specifications and deterministic reasoning frameworks. The analytical distinction is between output verification, action masking, solver routing and task transformation. Proposed transformation operators include evidence structuring, deterministic reasoning delegation, candidate reduction and objective transformation. Objective switching may be equivalent to existing graduated policies. Offline operation and stale evidence require separate treatment.

## Pass 4 — Functional equivalence (54 occurrences)

Q1: Existing decomposition and distillation methods restructure reasoning; distinguish training-time and inference-time interventions. Q2: Evidence motivates smaller-model sufficiency but does not prove minimum parameter requirements. Q3: Adaptive reasoning under uncertainty and compute budgets is established; operational risk differs from prediction error risk. Q4: Inference-time alignment, steering and guardrails may change behaviour without changing the underlying problem. Q5: Retrieved local–cloud studies do not establish that deterministic computation cannot replace escalation for bounded tasks. Q6: Formal refinement, safe transformations and probabilistic surrogates provide mathematical precedents.

Key implication: move from informal simplification to property-preserving abstraction. Existing state-action abstraction and formal refinement are stronger competitors than architecture-only approaches. A reported 0.6B complexity estimator must not be mistaken for a complete 0.6B solver. The CARD and VERIFY-RL preprints were identified as possible comparators; publication status and exact claims remain to be checked.

## Pass 5 — Uncertainty, formal abstraction and resources (47 occurrences)

Q1: Formal specification, model checking and theorem proving can establish specified properties, not automatically advisory utility. Q2: Possible-world and probabilistic abstraction provide uncertainty representations and safety bounds. Q3: Model-independent task structure can be measured through information, dependencies, reasoning operations and constraints. Q4: Minimum parameter budget research directly challenges broad novelty; deployment sufficiency differs from pretraining capacity. Q5: Engineering safety–cost optimization is established, but operational cost is not inference cost. Q6: SLM benchmark limitations, quantization, language disparities and task phrasing motivate evaluation controls, not separate PhD contributions.

Key implication: define an abstraction family and evaluate the feasible solver configurations for each representation. Separate environmental uncertainty, abstraction-induced loss and model error. The proposed SPATA name is provisional.

## Pass 6 — Novelty and contribution verification (50 occurrences)

Q1: The retrieved abstracts did not directly identify joint decision abstraction and language model selection under operational safety constraints; this does not prove absence of prior art. Q2: Robust satisfaction, approximation error, and bounded utility loss are distinct guarantees. Q3: Frozen-model adaptation and adaptive computation do not establish that task abstraction reduces minimum sufficient capability; prior decomposition studies remain relevant. Q4: Resource-aware abstraction, solver selection and value of computation have long-established foundations. Q5: Minimal cut sets, decision diagrams, predicate abstractions and decision table reducts minimize different objects. Q6: Abstraction fidelity, partial observability, model risk and safety–utility conflicts motivate a bounded research problem.

Key implication: conditional GO for investigating the abstraction–capability relationship. No broad novelty claim for joint optimization, abstraction or safety preservation is justified by these summaries alone.

# 4\. Established knowledge and candidate gaps

Established foundations: deterministic gating, hybrid advisory systems, task decomposition, formal abstraction/refinement, uncertainty-aware abstraction, structural complexity measurement, capacity benchmarking, resource-aware solver selection, and constrained optimization. These are supporting techniques or baselines, not standalone contributions.

## G1 — Property-preserving advisory task construction

Investigate a reduced human-facing advisory representation under uncertain operational evidence that retains admissible recommendations and sufficient utility. Risk: existing formal abstraction or constraint-based methods may already provide equivalent functionality.

## G2 — Abstraction–capability relationship

Investigate how task transformation changes the minimum sufficient tested computational configuration under equivalent operational safety and utility requirements. Risk: gains may be task-specific, explained by prompt simplification, or absent.

## G3 — Safety–utility–resource trade-offs

Investigate when joint task abstraction and configuration selection improves the feasible trade-off frontier relative to rule-only, static abstraction, and model-routing methods. Risk: a conventional baseline may dominate the proposed solution.

# 5\. Candidate SPATA mechanism

Working name: Safety-Preserving Adaptive Task Abstraction (SPATA). The original four-layer architecture remains the foundation: evidence acquisition and validation; deterministic graduated safety-state gate (SAFE, CAUTION, UNSAFE); constrained advisory; human decision. SPATA is proposed between the safety contract and advisory solver. It constructs or selects candidate representations, checks preservation requirements, and selects an eligible computational configuration. A separate output verifier checks the result before delivery. Where no operational recommendation is admissible, use an appropriate verified fallback, clarification or abstention. The SLM is optional.

Conceptual flow: operational evidence → uncertainty representation → domain-justified safety contract → candidate abstraction construction → preservation and resource checks → rule-only/SLM/reference solver → output verification → human decision.

Scope: bounded advisory decisions for low-resource coastal fisheries in Sabah. Existing maritime analysis, expert elicitation, risk contracts, counterfactual binding and the M1d-Q cluster-calibrated Pareto baseline remain relevant. The project is not autonomous vessel control or a general-purpose model training project.

# 6\. Preliminary mathematical specification

The following definitions are proposed research design, not proven theorems or established novel results.

## 6.1 Original problem and uncertainty

Let T \= (e, A, S, U), where e denotes available evidence, A the candidate recommendation set, S(x,a) a binary safety predicate for state x and action a, and U(x,a) advisory utility. Let X(e) be a nonempty set of plausible states. Define the robust admissible set:

Aₛ(e) \= { a ∈ A : S(x,a) \= 1 for every x ∈ X(e) }.

This is conditional on the validity of S and containment of the true state in X(e). Missing or inconsistent evidence requires explicit handling; an empty uncertainty set must not imply vacuous safety. A formal guarantee against the contract is not a guarantee of real-world safety.

## 6.2 Candidate abstraction and preservation

Let T′ \= F(T) with candidate set A′ and mapping h from abstract to original recommendations. Safety soundness requires h(A′) ⊆ Aₛ(e). Define robust utility Ūₑ(a) \= inf over x ∈ X(e) of U(x,a). For nonempty finite candidate sets, require max over a ∈ Aₛ(e) of Ūₑ(a) minus max over a′ ∈ A′ of Ūₑ(h(a′)) ≤ δ, where δ is an acceptable utility-loss tolerance. For empty admissible sets, define fallback behaviour separately rather than evaluating undefined maxima.

This bound concerns retained candidate utility, not the realized quality of the solver's selected answer. A conservative worst-case utility formulation is illustrative and must be justified. Structural reduction can be expressed by K(T′) ≺ K(T), where K is a vector of information attributes, candidate count, reasoning operations, dependency depth and constraint structure. Initial comparison may require no increase in the chosen dimensions and a strict decrease in at least one; this is not a validated universal complexity measure.

## 6.3 Computational sufficiency and optimization

Let F range over a defined abstraction family and M over a finite set of tested solver configurations (including deterministic rule-only). A feasible pair satisfies independently measured unsafe recommendation risk R(F,M) ≤ ε, realized advisory quality Q(F,M) ≥ τ, latency L(F,M) ≤ Lmax and peak memory RAM(F,M) ≤ B. The thresholds must be justified and specified before evaluation.

Choose (F\*, M\*) \= argmin Ctotal(F,M) over feasible pairs. Include abstraction construction, configuration selection, inference, and verification costs. Use a consistent scalar objective such as energy per request, with memory and latency as constraints, or report a Pareto frontier. Account for uncertainty in estimated performance. An infeasible set requires abstention or a verified fallback rather than relaxing safety requirements.

Minimum sufficient configuration means the lowest-cost feasible configuration among tested candidates under defined conditions, not a universal theoretical minimum parameter count. No monotonic relationship between parameter count, task representation size, and realized capability is assumed.

# 7\. Research questions, objectives and hypotheses

RQ1: How can safety-critical advisory tasks be abstracted while preserving specified operational safety and bounded advisory utility under uncertain evidence? RO1: Develop and verify a formal mechanism for safety-preserving advisory abstraction.

RQ2: How does safety-preserving task abstraction affect the minimum sufficient computational configuration for resource-constrained AI decision support? RO2: Characterize abstraction–capability relationships and investigate configuration selection.

RQ3: Under what conditions does joint task abstraction and computational configuration selection improve safety–utility–resource trade-offs compared with existing methods? RO3: Evaluate against established safety, abstraction and model-selection baselines.

H1: Property-preserving abstraction reduces selected task complexity dimensions. Refuted if no meaningful reduction can be achieved without unacceptable utility loss.

H2: Abstraction makes less resource-intensive configurations sufficient. Refuted if equivalent or higher resource requirements remain.

H3: Joint selection improves the safety–utility–resource frontier. Refuted if existing methods achieve equal or superior trade-offs.

H4: An SLM adds advisory value beyond deterministic computation. Refuted if rule-only alternatives provide equivalent utility at lower cost.

# 8\. Experimental design and baseline plan

Use matched operational scenarios and comparable safety constraints. Assess evidence completeness, staleness and uncertainty; vary model family, size, quantization, device and task representation. Separate development/calibration scenarios from held-out evaluation and avoid leakage between related scenarios. Start with offline experiments before any field deployment.

B0 — Deterministic rule-only; B1 — unrestricted SLM (offline diagnostic only); B2 — SLM with output verification; B3 — contextual action masking; B4 — static task abstraction; B5 — complexity-adaptive decomposition; B6 — resource-aware routing; B7 — established formal abstraction method selected after full-text comparison; B8 — larger reference model with equivalent safety constraints; P1 — candidate SPATA.

Safety metrics: unsafe recommendation rate, false restrictions, counterfactual binding, and contract violations. Utility metrics: useful availability, selection quality, preference satisfaction and abstention. Resource metrics: end-to-end latency, peak RAM, energy and tokens. Abstraction metrics: evidence/candidate reduction, utility loss and preservation violations. Report uncertainty intervals and performance by scenario cluster; use independent safety references, not merely gate agreement. Compare rule-only with the same deterministic preprocessing and consider conventional ranking and template explanations. Measure total overhead rather than model inference alone.

Critical circularity test: if the abstraction mechanism already solves the decision problem, invoking an SLM may be redundant. If the rule-only baseline wins, report that result and revise the mechanism. The synthetic numerical examples in the earlier chat were illustrations, not experiments; they are intentionally omitted here.

# 9\. Priority full-text comparison corpus

The following shortlist is carried forward from the earlier synthesis. Links are starting points supplied in the discussion; bibliographic details, publication status, exact algorithms and guarantees must be checked. This is not an exhaustive bibliography of the 308 occurrences.

[Larsson et al. (2020), Q-Tree Search: An Information-Theoretic Approach Toward Hierarchical Abstractions for Agents with Computational Limitations](https://www.scopus.com/pages/publications/85089292496). Resource-aware abstraction.

[Abel et al. (2020), Value Preserving State-Action Abstractions](https://proceedings.mlr.press/v108/abel20a.html). Preservation conditions.

[Abel et al. (2016), Near Optimal Behavior via Approximate State Abstraction](https://proceedings.mlr.press/v48/abel16.html). Bounded optimality loss.

[Wang et al. (2026), Finding the Minimal Parameter Budget for Implicit Reasoning](https://www.scopus.com/pages/publications/105057293983). Capacity and complexity scaling.

[Poli et al. (2023), Ideal Abstractions for Decision-Focused Learning](https://www.scopus.com/pages/publications/85165190914). Decision-focused abstraction.

[Wang et al. (2026), Conformal Thinking: Risk Control for Reasoning on a Compute Budget](https://www.scopus.com/pages/publications/105057137896). Risk-controlled compute allocation.

[Schön et al., Formal Control for Uncertain Systems via Contract-Based Probabilistic Surrogates](https://www.scopus.com/pages/publications/105020171637). Property preservation; proceedings year discrepancy to verify.

[Kwiatkowska et al. (2006), Game-Based Abstraction for Markov Decision Processes](https://www.scopus.com/pages/publications/37149003984). Uncertainty-aware abstraction.

[Pralet et al. (2007), An Algebraic Graphical Model for Decision with Uncertainties, Feasibilities, and Utilities](https://www.scopus.com/pages/publications/34748901181). Unified decision representation.

[Yan et al. (2023), From Complex to Simple: Unraveling the Cognitive Tree for Reasoning with Small Language Models](https://aclanthology.org/2023.findings-emnlp.828/). Structured reasoning.

[Chen et al. (2023), FrugalGPT](https://arxiv.org/abs/2305.05176). Cost-aware model selection.

[Ong et al., RouteLLM](https://arxiv.org/abs/2406.18665). Dynamic routing.

[Horvitz (1988), Reasoning Under Varying and Uncertain Resource Constraints](https://www.scopus.com/pages/publications/84959057080). Resource-bounded reasoning.

[Nguyen and Tran-Thanh (2026), Safety Game: Inference-Time Alignment of Black-Box LLMs via Constrained Optimization](https://www.scopus.com/pages/publications/105057049969). Inference-time constrained optimization.

[Zhang et al. (2003), A Further Study on Simplification of Decision Tables](https://www.scopus.com/pages/publications/1542315988). Minimal decision representations.

## Functional equivalence extraction protocol

For each paper record: problem definition; original and transformed representations; input/output mapping; objective; safety definition; utility definition; uncertainty assumptions; algorithm steps; theorems and proof assumptions; time/space complexity; solver dependencies; evaluation baselines; limitations. Record exact pages or sections. Classify overlap as equivalent, partial, distinct, or unknown. Do not infer absence from an abstract. Identify a counterexample or specific unmet requirement before claiming a distinct mechanism.

# 10\. Contribution and decision record

C1 (conditional formal contribution): property-preserving advisory representation under uncertain evidence. C2 (conditional algorithmic contribution): SPATA construction/selection mechanism with a demonstrable difference from established methods. C3 (empirical contribution): controlled abstraction–capability–safety characterization and performance boundaries. C2 carries the highest novelty risk; C3 has the clearest experimental path, but its originality still requires verification.

Decision: Conditional GO. Research motivation and mathematical foundations are supported by the exploration; novelty, practical feasibility, and necessity of an SLM remain unverified. The research is not ready for an unconditional claim of new algorithmic contribution.

Preferred working title: Safety-Preserving Adaptive Task Abstraction for Resource-Constrained AI Decision Support. Alternative application-specific title: Safety-Preserving Adaptive Task Abstraction for AI Decision Support in Low-Resource Coastal Fisheries. Both are provisional; do not replace approved objectives or title without supervisor discussion.

# 11\. Next phase and deliverables

Phase 1 — Full-text functional equivalence analysis of the priority corpus. Output: evidence-linked comparison matrix.

Phase 2 — Formal problem specification V1.0, including uncertainty-set assumptions, safety contract, utility and cost definitions.

Phase 3 — Reproducible baseline implementation and independent scenario evaluation protocol.

Phase 4 — Preliminary feasibility experiments on abstraction, sufficiency and total overhead. Output: empirical results and failure boundaries.

Phase 5 — Conditional SPATA development only where existing algorithms fail a defined requirement. Output: algorithm, proof obligations and comparative tests.

Phase 6 — Supervisor review and proposal finalization, including a publication roadmap. Close the broad Scopus AI exploration rather than opening another general search pass.

# 12\. Limitations and safeguards

The six-pass process used AI-generated abstract summaries and selected publication-record checks. It is not a systematic literature review, verified bibliography or full-text novelty audit. Search coverage and cross-pass deduplication are incomplete. Some summaries conflate physical operational safety with content safety, local language models with deterministic rules, robust satisfaction with utility bounds, and operational cost with inference cost. Reference inconsistencies include the AdaptiveLLM claim versus the cited tensor-swapping paper, and the year of the contract-based surrogate proceedings. These require verification.

No SPATA implementation, formal preservation proof, measured capability reduction or empirical advantage has been demonstrated. The architecture, mathematical framework, hypotheses, shortlist and go/no-go criteria are working research decisions. Their validity depends on full-text comparison, expert validation of safety specifications and controlled experiments. If prior methods are equivalent or baselines dominate, revise or abandon the algorithmic claim rather than relabel established work.

End of working findings record — V1.0.

