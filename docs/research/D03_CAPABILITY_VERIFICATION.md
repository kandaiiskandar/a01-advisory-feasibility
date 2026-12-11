# D03 — Targeted Abstraction–Model Capability Verification

## V1.0 \| 11 December 2026 \| P01–P10 consolidated research decision record

Decision: CONDITIONAL GO for formal specification and baseline-first feasibility. NO-GO for committing to a novel SPATA algorithm at this stage.

# 1\. Purpose and scope

D03 consolidates the completed L1–L4 analyses of P06–P10 and integrates the P01–P05 findings in D02. It follows D01 (six-pass exploratory literature findings). No new literature search is included. This is a working research decision record, not a systematic review, a new full-text proof audit or a report of our own experimental results.

The application is graduated safety-state-gated AI decision support for low-resource coastal fisheries in Sabah. The intended users make the final decision; the system does not autonomously control vessels. Mobile constraints, intermittent connectivity, uncertain or stale evidence and non-expert users motivate the computational requirements. SPATA (Safety-Preserving Adaptive Task Abstraction) remains a provisional name, not an established contribution.

Central question: How does a property-preserving transformation of a safety-critical advisory task affect the least-cost sufficient tested computational configuration under equivalent operational safety, advisory utility and resource requirements? The question does not presume that an SLM is necessary, that compression always helps or that a new algorithm is needed.

# 2\. Executive synthesis

P01–P05 establish mathematical preservation mechanisms. P06 demonstrates adaptive decomposition of tasks for existing models. P07 defines minimum sufficient learned capacity and reports a complexity-driven scaling association in controlled pretraining. P08 combines specialized training, decomposition and reflective validation. P09 allocates inference computation under statistical predictive-risk constraints. P10 selects answering models proactively using learned comparative preferences.

The central hypothesis is narrower than the initial SPATA idea: property-preserving advisory representations may change the set of frozen inference configurations that meet fixed requirements. Existing abstraction followed by conventional routing and adaptive stopping could already achieve the intended result. The strongest remaining test is therefore an interaction between representation and solver sufficiency, not a generic architecture combination.

Three distinctions govern the next phase: representable utility versus realized utility; contract-relative safety versus independently evaluated operational outcomes; and model parameter count versus complete system resource consumption. A deterministic solver must remain a first-class competitor.

# 3\. P01–P05: Mathematical foundations carried forward from D02

## P01 — Abel et al. (2016): Approximate state abstraction

Near Optimal Behavior via Approximate State Abstraction. Sections 2, 4–5, Theorem 1 and Lemma 1: finite discounted MDP aggregation φ preserves the primitive action space; similar optimal Q-values across co-aggregated states give a policy-value bound ΔV ≤ 2ε/(1−γ)² under the specified conditions. Section 7/Figure 1 uses greedy aggregation and NChain, Taxi, Minefield and Random MDP. The necessary ground Q-values can impose construction costs. Transfer: mapping, tolerance and original-task evaluation. Limitation: value similarity does not imply hard safety equivalence or frozen inference savings. Equation 34 notation requires verification; other proofs were not fully audited.

## P02 — Abel et al. (2020): Value-preserving state-action abstractions

Value Preserving State-Action Abstractions. Section 3, Definitions 4–5 and Theorems 1–3: φ-relative options preserve representability of near-optimal policies; similar-Q loss bound L ≤ εQ/(1−γ), necessary option availability and hierarchical bound n(κ+ℓ) under their respective assumptions. Four Rooms experiments (Section 3.2, Figure 2\) demonstrate that additional options can increase learning requirements. Transfer: distinguish representable from attained utility. Limitation: learning samples and executable policies differ from frozen advisory inference; proof and implementation appendices were absent from the supplied version.

## P03 — Poli et al. (2023): ORIGAMI

Ideal Abstractions for Decision-Focused Learning. Sections 2–4: H(p)=min\_a (Lp)\_a, iterative simplex folding and conservative worst-case set loss. Proposition 1 establishes nondecreasing conservative Bayes-optimal loss under folding. Integral, max-increase and vertex objectives guide merges; the vertex criterion is not a general bound on arbitrary folding loss. Wildfire experiment (Sections 5.1–5.3, Tables 5.1–5.2): 1,600 outcomes reduced to ten; downstream loss 0.701 versus 0.723 for location prediction. Five sets have higher classification accuracy but worse decision loss (0.707). Transfer: decision-focused abstraction and exact worst-case reference where tractable. Limitations: learning transformed prediction targets differs from frozen inference; predictor architecture and pseudocode ambiguities remain.

D02 analytical example (not original result): loss rows (1,0,0) and (0,0,1), merging outcomes 1 and 3 gives zero vertex score but a 0.5 H-entropy increase at p=(0.5,0,0.5). The proposed exact reference uses one LP per original action: maximize t−L\_a p subject to t≤B\_b p for every abstract action b, p≥0 and sum p=1; take the maximum over a. Validate the formulation before implementation.

## P04 — Zhang et al. (2003): Decision-table simplification

A Further Study on Simplification of Decision Tables. Sections 2–3, Algorithms 1–4: generate reducts preserving logical decision consistency, select collections using distinct reduct count, local length and total length objectives. Inclusion-minimality differs from global minimum. Reported selection complexity O(ns²) excludes reduct generation. Section 4 examples reduce rule counts 146→81, 24→10 and 12→4. Transfer: reduct and weighted set-cover baselines. Limitation: finite-table consistency is not robust operational safety; structural counts do not measure runtime. D02 identifies incomplete tour-connectivity/subtour treatment in the TSP argument, ambiguity in enumeration and an incomplete TAE output. General weighted selection hardness does not by itself prove hardness for every realizable reduct family.

## P05 — Liu (2017): Robust abstraction

Robust Abstractions for Control Synthesis: Completeness via Robustness for Linear-Time Properties. Definitions 4–5, Theorem 1, Proposition 4 and Theorem 2: coverage, common implementability, conservative successor sets and labels yield specification transfer and approximate completeness under separated uncertainty margins and regularity assumptions. Measurement-error condition (L+1)ε≤δ and Equation 11: δ₁+L(η+μ)+η+ε≤δ₂, plus a labelling condition. Algorithms 1–2 construct finite symbolic transitions. Vehicle example: 12,880 versus 782,691 states and derived total times 15.9 versus 4,616 seconds, with both disturbance and discretization settings changed. Transfer: robust coverage and conservative admissibility. Limitations: not bounded utility preservation; stale/missing forecasts are not directly modelled; no SCOTS reproduction or full proof audit.

# 4\. P06–P10: Targeted capability verification

## P06 — Prasad et al. (2024): ADaPT

ADaPT: As-Needed Decomposition and Planning with Language Models. L1: solve interactive tasks by decomposing only after the executor reports failure. L2 (Sections 3.1–3.3, Appendix A Algorithm 1): a binary self-assessed success signal controls recursive decomposition; planner supplies AND/OR compositions; depth and executor iterations are bounded. Our reconstruction R(T,k)=0 if k\>dmax; 1 if executor reports success; otherwise g(R(T₁,k+1),…,R(T\_b,k+1)). Actual execution is stateful and short-circuiting; this is not a semantic correctness theorem.

L3 (Tables 1–4, Sections 6.2–6.5): ReAct versus ADaPT success rates are 43.3→71.6% ALFWorld, 32→44% WebShop and 19→52% TextCraft. On ALFWorld development, GPT-3.5 executor only 38.4%, with GPT-3.5 planner 58.3%; LLaMA-2-70B executor only 20.4%, with GPT-3.5 planner 43.3%. Atomic-skills-only executor improves from 3.3% to 41.7% with ADaPT while weights remain fixed. TextCraft recipe depths 2 and 3 yield ADaPT success 78.2% and 38.7%, average maximum decomposition depths 1.9 and 2.8. No additional method-specific fine-tuning; prompts and domain-specific atomic skills are required.

L4: adaptive inference-time decomposition, frozen-model improvement and same/different planner–executor roles are established. Appendix F reports WebShop self-assessed success exceeding environmental success by more than 30 percentage points. An independent verifier is a reasonable stronger baseline. The paper measures average LLM calls, not full latency, RAM or energy. Single-run estimates and TextCraft count discrepancy (200 stated, depth counts sum to 211\) limit reproduction. Our recursion tree bound Σ\_{k=0}^{d−1} b^k and false-success analysis are analytical additions, not paper theorems. Adopt verified ADaPT-inspired adaptation as a competitor; do not claim proactive transformation alone as novel.

## P07 — Wang et al. (2026): Minimum parameter budget

Finding the Minimal Parameter Budget for Implicit Reasoning: A Data Complexity Driven Scaling Law for Language Models. L1: train language models from scratch on graph triples and predict held-out facts without explicit reasoning chains. L2 (Definitions 1–2, Section 3): ℓ\_t(θ,G)=min\_{0≤s≤t} ℓ(θ\_s,G); ℓ∞\*(G)=inf\_θ ℓ∞(θ,G). N\*(G) is the smallest parameter count achieving ℓ∞≤ℓ∞\*+ε; finite-budget N\_t\* uses the best achievable finite-budget loss. Adopt tolerance-based sufficiency but not the universal parameter minimum.

Section 5.2 defines graph search entropy H(G)=N\_e(log λ+Hʳ(G)), using adjacency spectral radius λ and relation entropy rate. MERW transition S\_ij=A\_ij ψ\_j/(λψ\_i). Theorem 3 claims convergence of N\_t\* under a positive gap for smaller models. Theorem 4 claims N\*=Θ(H(G)) under assumptions linking description length to total conditional entropy, finite-precision capacity and sparse basis approximation. Lemmas 7–8 use information capacity and a constructive attention representation; the upper bound includes entity indexing and shared-basis costs unless additional conditions absorb them.

L3: Llama-based models from 0.3M to 1,342.4M parameters trained from scratch; FB15K-237 and controlled synthetic graphs; random identifiers remove lexical cues. The reported regression has R²=0.85 and slope about 124 parameters per extra entropy bit (inverse ≈0.008 bits per parameter). This is a regime-specific association, not an inference scaling coefficient. Larger models can overfit at prolonged training; optimal checkpoints matter. Entity-count ablation also changes triple count (Appendix E, Table 3).

L4: minimum learned capacity and structural complexity–capacity analysis are established. Frozen inference on transformed tasks is a distinct question. Theorem 3 boundary counterexample from our review: losses for sizes 1,2,3 are 0.30, 0.10+1/(t+10), 0; ε=0.10. Size 2 is sufficient only in the limit; size 3 is selected at every finite t despite a positive gap for size 1\. Strict feasibility or finite attainment could repair the argument. This is an independent proof concern requiring supervisor audit.

Theorem 4 concerns: conditional entropy does not generally equal description length; path entropy can greatly exceed endpoint entropy; Appendix C.6 conditions S1/S2 need clarification; directed MERW stationary probability generally uses left/right Perron eigenvectors rather than squared right eigenvector alone; multiple relation labels may require normalization; conditioning on head alone differs from conditioning on head and queried relation. These are unresolved mathematical/implementation qualifications, not a dismissal of the reported empirical association. No code audit or reproduction. Adopt sufficiency and structural measurement principles only.

## P08 — Yan et al. (2023): CogTree

From Complex to Simple: Unraveling the Cognitive Tree for Reasoning with Small Language Models. L1: Intuitive System generates intermediate questions and answers; Reflective System evaluates candidates and complete chains. L2 (Sections 2–3, Equations 1–4): retrieve relevant demonstrations, generate decompositions, score sure/likely/impossible, continue selected path. Supervised log-likelihood trains the intuitive model; classification and contrastive learning train the reflector. Combined objective λL\_RS+(1−λ)L\_CL with λ=0.5. These labels concern reasoning correctness, not SAFE/CAUTION/UNSAFE operational states.

L3 (Tables 3–5): GPT2-XL intuition alone 82.37% EB and 23.53% GSM8K; GPT2-XL reflector raises these to 92.63% and 35.84%. LLaMA-7B intuition alone 86.14% and 43.52%; LLaMA reflector raises these to 94.25% and 61.28%. GPT-3.5 Tree-of-Thought reports 93.31% and 61.39%. Point estimates do not demonstrate statistical equivalence or equal compute. A stronger LLaMA reflector with GPT2 generator gives 34.68% GSM8K, versus 35.84% with GPT2 reflector, showing potential generation bottlenecks. Five retrieved demonstrations, top three beams, up to 20 reasoning stages and five complete reasoning runs add overhead.

L4: learned decomposition and intermediate/global validation are established. Fine-tuning and extra computation confound attribution to representation alone. Figure 10 illustrates time-tracking and goal-preservation failures; our corrected example gives remaining distance 45 miles, not generated 355 miles. Long chains can terminate prematurely. Under our simplified conditional step model P(valid continuation)=G\_iV\_i, and all-required-step reliability is the product of conditional probabilities. This is not a measured failure law. Two distinct 7B parameter sets imply nominal 14B combined weights; actual memory depends on loading, quantization and runtime. No measured complete mobile cost.

Limitations: Equations 1–4 objective signs/matching notation need implementation clarification; Table 5 F1/accuracy labels and LLaMA model combinations are ambiguous, and decomposition ablation may remove other reflective functions. Training and hardware budgets are not matched with larger comparator. Use a CogTree-style comparator only if feasible, label frozen-model adaptations as adaptations rather than reproductions.

## P09 — Wang et al. (2026): Conformal Thinking

Conformal Thinking: Risk Control for Reasoning on a Compute Budget. L1: stop when sufficiently confident or when further reasoning appears unproductive. L2 (Equations 5–13): upper loss ℓ₊=I\[score≥λ₊\]I\[incorrect\]; lower loss ℓ₋=I\[score≤λ₋\]·(Σ\_{k=t}^T I\[correct at k\])/(T−t+1). These differ from conditional error among answered requests or probability of missing any future correct answer. Efficiency losses J₊=max(0,t−t′)/T with t′ first correct checkpoint, J₋=Σ\_{k≤t}I\[incorrect at k\]/T. Empty first-correct set convention needs clarification. Dynamic lower threshold l+(u−l)/(1+exp(−c(ω\_t−sB))).

Equation 14 targets P\_V(R(selected)≤ε)≥1−δ. Appendix B fixed-candidate Hoeffding UCB: Rhat+√(ln(1/δ)/(2n)). For K fixed candidates, simultaneous protection can use δ/K and representative independent bounded-loss cases. Algorithm 1 selects the lowest estimated efficiency loss among feasible signal/threshold candidates. The authors report simpler fixed-candidate correction followed by held-out evaluation; unrestricted post-selection validity is not established by that bound alone. Monotonicity is assumed, yet changing a threshold can move an exit from a correct to an incorrect checkpoint. Sequential upper/lower calibration sacrifices some theoretical rigor.

L3: Qwen3-8B, Qwen3-30B-A3B, DeepSeek-R1-Distill-Qwen-32B and Qwen3-VL-8B; AIME, DeepScaleR, GPQA-Diamond, MathVision. Signals: forced-answer likelihood, entropy after thinking, learned hidden-state probe, token count. Figure 4: 40 random AIME splits with 50 validation cases; UCB improves observed risk control. Figure 6: dual thresholds especially valuable with more full-budget-unsolved cases (3:1, 1:1, 1:3 mixtures). Figures 7–9: small calibration sizes 8/16/40 and distribution shifts; lower threshold is sensitive to reasoning-length shift. No exact token-saving percentages extracted from plots.

L4: risk-constrained compute selection is established. Statistical correctness is not operational admissibility. Appendix C conditional error after abstention is (1−p\_i)I/\[(1−p\_i)I+(1−p\_c)C\]; it cannot increase when p\_i≥p\_c and denominator is positive. This differs from Equation 8's unconditional joint error. Probe training on AIME 1983–2024 may overlap evaluation spanning 1983–2025; split details need clarification. Calibration and signal monitoring have costs; no full device benchmark. Distribution-free does not imply shift-free. Adopt calibrated stopping as a strong baseline where model interfaces support it.

## P10 — Ong et al. (2025): RouteLLM

RouteLLM: Learning to Route LLMs with Preference Data (ICLR 2025, arXiv v4). L1: proactively select one answering model. L2 (Section 3.1, Equations 1–3): maximize comparative label log likelihood; route to strong model when Pθ(win\_s\|q)≥α, weak otherwise. Preference labels strong win/tie/weak win do not establish absolute sufficiency. Both models may fail even if one wins. The original query goes to the selected answering model; router embeddings do not constitute advisory task abstraction.

Section 4.2, Equations 9–13: SW ranking uses cosine-weighted Bradley–Terry estimation; MF uses δ(M,q)=w₂ᵀ\[v\_m⊙(W₁ᵀv\_q+b)\] and sigmoid score difference; BERT uses logistic CLS classifier; causal LLM uses Llama 3 8B label-token classification. MF's fixed-pair score is algebraically a logistic function of the query embedding (our derivation), supporting lightweight conventional selection. SW sign convention needs code verification. SW/MF use external text-embedding-3-small; BERT/causal require fine-tuning. Arena starts with 80k battles, processed 65k comparisons, 5k validation holdout; approximately 1,500 golden MMLU examples and 120k judge-labelled examples (\$700 reported collection cost).

L3 (Tables 1–3): best APGR MT Bench 0.802 (MF), MMLU 0.603 (SW), GSM8K 0.622 (causal). Random APGR approximately 0.500/0.500/0.497. MT Bench MF CPT50=13.40%, CPT80=31.31%; at CPT50, score 8.8 versus GPT-4 9.3. Arena-only performance near or below random on MMLU/GSM8K; relevant augmentation improves results. Table 4 transfer without retraining to Claude Opus/Sonnet and Llama 70B/8B on MT Bench; best APGR 0.772 and 0.767 respectively. This is limited model-pair transfer, not a universal fixed threshold guarantee. Appendix B excludes near-duplicate evaluation queries using embedding threshold 0.95; does not exclude all pretraining contamination.

Metrics (Equations 4–8): c=strong call fraction; r=mean quality; PGR=(r\_router−r\_weak)/(r\_strong−r\_weak); APGR=∫₀¹PGR(c)dc; CPT(x)=minimum call fraction recovering x of the gap. PGR is undefined for equal baseline means, unstable for small gaps and can exceed 1 or be negative. Relative win probability does not encode the magnitude of expected utility improvement.

L4: cost-aware proactive routing is established. Table 6 savings proxies at CPT50: 3.66× MT Bench, 1.41× MMLU, 1.49× GSM8K; 3.66=49.03/13.40, relative to random strong-call fraction, not measured full cost versus always-GPT-4. Table 7 throughput/cost per million requests: SW 2.9/\$39.26; MF 155.16/\$3.32; BERT 69.62/\$3.19; causal 42.46/\$5.23. Cloud CPU/GPU settings differ; throughput is not individual latency. Some overhead values cannot be reconstructed from simplified VM arithmetic. No offline mobile benchmark or formal safety contract. Section 5.3/Table 5 associates benchmark/training similarity with performance; semantic similarity does not ensure safety equivalence. Adopt abstraction plus conventional routing as the principal novelty challenge.

# 5\. Functional equivalence matrix

Legend: D \= directly addressed in the paper's own problem; P \= related or partial; N \= not directly studied in reviewed evidence; T \= intended SPATA target, not demonstrated. Classifications consolidate D02 and the P06–P10 reviews; they do not measure novelty or imply equivalence of mathematical assumptions. The table is split into two blocks for readability.

| Property | P01 | P02 | P03 | P04 | P05 |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Representation reduction | D | D | D | P | D |
| Joint state-action abstraction | N | D | N | N | P |
| Decision-focused construction | P | P | D | D | P |
| Bounded value preservation | D | D | P | N | N |
| Logical decision consistency | N | N | N | D | P |
| Formal specification soundness | N | N | N | N | D |
| Explicit stale/missing evidence | N | N | N | N | N |
| Adaptive decomposition | N | N | N | N | P |
| Complexity–capacity analysis | P | P | P | N | P |
| Frozen-model inference improvement | N | N | N | N | N |
| Learned reasoning verification | N | N | N | N | N |
| Minimum sufficient learned capacity | N | N | N | N | N |
| Adaptive reasoning budget | N | N | N | N | N |
| Finite-sample risk calibration | N | N | N | N | N |
| Cost-aware solver routing | N | N | N | N | N |
| Joint advisory abstraction/solver selection; mobile resource validation | N | N | N | N | N |

| Property | P06 | P07 | P08 | P09 | P10 | SPATA |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Representation reduction | P | P | P | N | N | T |
| Joint state-action abstraction | N | N | N | N | N | T |
| Decision-focused construction | P | N | P | N | N | T |
| Bounded value preservation | N | N | N | N | N | T |
| Logical decision consistency | P | N | P | N | N | T |
| Formal specification soundness | N | N | N | N | N | T |
| Explicit stale/missing evidence | N | N | N | N | N | T |
| Adaptive decomposition | D | N | D | N | N | T |
| Complexity–capacity analysis | D | D | P | P | P | T |
| Frozen-model inference improvement | D | N | N | D | P | T |
| Learned reasoning verification | P | N | D | P | N | T |
| Minimum sufficient learned capacity | P | D | P | N | P | — |
| Adaptive reasoning budget | P | N | P | D | N | T |
| Finite-sample risk calibration | N | N | N | D | N | T |
| Cost-aware solver routing | P | N | N | P | D | T |
| Joint advisory abstraction/solver selection; mobile resource validation | N | N | N | P | P | T |

# 6\. Unified mathematical foundation (provisional)

## 6.1 Operational admissibility and utility preservation

Let T=(e,A,S,U), where e is validated evidence, A a finite original recommendation set, S(x,a)∈{0,1} a domain-justified safety predicate, U(x,a) utility and X(e) a justified nonempty set of plausible operational states. As(e)={a∈A: ∀x∈X(e), S(x,a)=1}. If X(e) or As(e) is empty, invoke a separately specified fallback; do not infer safety vacuously.

For transformation F and abstract candidate set AF(e), let h\_e map abstract choices to original recommendations. Require h\_e(AF(e))⊆As(e). Safety is conditional on the validity of the contract, coverage of the real state by X(e), correctness of the mapping and constrained delivery. Explanatory claims also require verification. Agreement with the gate is not independent evidence of real-world safety.

Define robust utility Ubar\_e(a)=inf\_{x∈X(e)} U(x,a). For nonempty finite candidate sets, U\*=max\_{a∈As} Ubar\_e(a), UF\*=max\_{b∈AF} Ubar\_e(h\_e(b)). Require ΔUF=U\*−UF\*≤δF. For delivered valid choice â, total regret \= (U\*−UF\*)+(UF\*−Ubar\_e(â)). The two terms isolate abstraction loss and solver loss. They are our adaptation of preservation concepts, not a new theorem. Define abstention and empty-set cases separately.

## 6.2 Representation, decomposition and delegation

Abstraction removes or aggregates information with a preservation requirement. Decomposition introduces smaller subproblems and composition dependencies. Delegation transfers specified deterministic operations to conventional software, leaving residual reasoning. These mechanisms must be evaluated separately before combination. K(T)=(n\_e,n\_a,n\_o,d,b,c,l) records evidence attributes, alternatives, required reference operations, dependency depth, branching, constraint interactions and tokenizer-specific input length. Do not collapse into an unvalidated scalar or assume monotonic runtime benefit.

## 6.3 Absolute feasibility and least-cost sufficiency

Let Z=F×M×Π be the finite tested set of transformation, solver and inference-policy configurations. Include M0 (deterministic ranking and templates) as a solver option. A configuration z is feasible only if soundness and ΔUF≤δF hold, independently measured Q(z)≥τQ, Runsafe(z)≤εs, useful availability≥τA, RAM(z)≤B and latency(z)≤Lmax. Thresholds are provisional and must be justified and frozen in D04/D05.

For nonempty Zfeas, z\*=argmin\_{z∈Zfeas} Ctotal(z). If empty, report no tested feasible configuration and use specified fallback. Ctotal includes transformation, selection, inference, monitoring, mapping, verification and recovery. Choose a scalar objective with explicit units or report a Pareto frontier; peak RAM and latency quantiles are not additive costs. Preparation/training/calibration costs should be separately reported or amortized under a declared workload. Least-cost tested configuration is not a theoretical global parameter minimum.

Central empirical object: Mfeas(F₁) versus Mfeas(F₂) for transformations that preserve equivalent properties. Even if F₁ has fewer tokens or candidates, its feasible solver set may be smaller. Investigate Cmin(T)=f(K(T), available configurations, requirements) without imposing a linear scaling law. Distinguish representable utility from realized solver quality.

## 6.4 Calibration and independent evaluation

Define unsafe delivery loss I\[advice delivered AND a∉As\_ref(e)\], with independent reference As\_ref. Report conditional unsafe rate among delivered advice (undefined at zero coverage) and coverage separately. Define missed useful availability I\[useful admissible set nonempty AND no useful advice delivered\]. Record utility regret, false restrictions and counterfactual binding. Never use the gate itself as the independent oracle.

For a fixed candidate and bounded loss, a Hoeffding upper bound is Rhat+√(ln(1/δ)/(2n)). For K fixed candidates, Bonferroni δ/K gives simultaneous bounds under appropriate sampling. At zero observed loss and K=1, δ=.05, ε=.05 requires 600 independent cases using this bound; for a 1% target, 14,979. Exact binomial bounds can be tighter for independent binary outcomes only. Repeated runs or related scenarios are not independent cases. Pilot measurements do not certify operational safety.

# 7\. Eliminated standalone novelty claims

Remove claims of novelty based solely on deterministic gating, state aggregation, bounded value loss, state-action abstraction, decision-focused folding, minimal rule representation or robust specification preservation (D02/P01–P05). Also remove adaptive task decomposition and frozen-model performance improvement (P06); minimum sufficient model size and complexity–capacity relationships in general (P07); small-model reasoning through specialized training, decomposition or learned reflection (P08); adaptive reasoning budgets, confidence stopping and risk-constrained calibration (P09); proactive preference-based model routing and cost–quality optimization (P10).

Combining these mechanisms, adding a safety gate, replacing relative labels with absolute labels, using a finite-grid constrained search, or deploying in fisheries does not independently establish a new Computer Science algorithm. The domain can motivate meaningful constraints and evaluation, but cannot substitute for a distinct contribution.

# 8\. Remaining candidate gaps and contribution boundaries

G1 — Computationally sufficient advisory representation: conditional. Can a verified transformation preserve useful choices while leaving meaningful residual computation, rather than solving the entire decision in preprocessing? Strong existing abstraction and decomposition comparators apply.

G2 — Abstraction–inference sufficiency relationship: strongest testable hypothesis. Determine whether property-preserving transformations change least-cost sufficient tested frozen configurations under matched requirements. Prior training-capacity and decomposition findings motivate but do not establish this specific result.

G3 — Joint representation and solver selection: high novelty risk. Existing abstraction plus routing, calibrated stopping and exhaustive grid search may already be sufficient. Develop a new selection mechanism only if a measurable requirement remains unmet.

G4 — Useful availability under uncertain evidence: important operational requirement. Distinguish evidence absence, conservative restrictions, abstraction removal, solver failures and abstention. Independent domain validation and transfer beyond the reviewed domain remain necessary.

Candidate contributions: C1 formal characterization of representation-dependent advisory sufficiency (conditional on distinct requirements); C2 algorithmic mechanism only if strong conventional baselines fail; C3 empirical characterization of performance boundaries and trade-offs (subject to rigorous design and novelty verification). None is completed.

# 9\. Refined research questions and hypotheses

RQ1: How can advisory tasks be transformed while preserving contract-relative admissibility and bounded representable utility under uncertain evidence? RO1: specify and verify transformation requirements against an independent reference. RQ2: How do transformations affect least-cost sufficient tested frozen inference configurations? RO2: characterize the relationship through matched experiments. RQ3: Under what conditions do joint transformation and solver selection improve the feasible utility–resource trade-off over existing methods? RO3: compare against strong composite and deterministic baselines. These remain provisional for supervisor approval.

H1 (G1): verified task transformations retain admissibility and utility within the specified tolerance. Falsified by a mapping violation or excessive abstraction loss. H2 (G2): at least one verified representation changes the least-cost feasible tested configuration beneficially compared with the original or structured task. Falsified if no reproducible advantage exists after complete cost accounting.

H3 (G2): dependency depth and constraint interactions explain performance variation beyond input length; monotonic complexity–cost relations are not presumed. H4 (G2/G3): representation effects remain after controlling model weights, candidate budget, verification and stopping. H5 (G3): a candidate joint mechanism improves on existing abstraction \+ routing and finite-grid selection in a measurable objective after selection overhead. H6 (G4): a useful hybrid residual task exists that improves advisory utility or availability over deterministic ranking/template baselines at acceptable cost. Reject or revise H6 if deterministic computation dominates.

# 10\. Baseline register and naming

The P10 register extends the earlier D02 naming. To avoid collisions, D03 freezes the following identifiers for the next phase: D02 B8 routing becomes D03 B9 family; D02 B9 larger reference becomes D03 B10. These are registered comparators, not a commitment to implement every variant.

| ID | Comparator | Purpose / implementation note |
| :---- | :---- | :---- |
| B0 | Deterministic ranking/templates | Necessity of AI; same evidence and preprocessing |
| B1 | Direct frozen inference | Original task; raw offline diagnostic |
| B2 | Direct \+ independent verifier | Isolate output verification |
| B3 | Contextual action masking | Isolate admissible-choice restriction |
| B4a | Static decomposition | Conventional task simplification |
| B4b | ADaPT-inspired decomposition | Reactive decomposition |
| B4c | Verified adaptive decomposition | Independent failure checking |
| B4d | CogTree-inspired reflection | Learned generator/verifier; training if reproducing |
| B4e | Deterministic candidate evaluation | Separate evaluation from generation |
| B5 | Decision-focused folding | P03-inspired abstraction |
| B6 | Decision-rule reducts | P04-inspired representation |
| B7 | Robust admissible set | P05-inspired construction |
| B8a | Fixed reasoning budget | Compute reference |
| B8b | Calibrated upper stop | P09-inspired early exit |
| B8c | Calibrated dual stop | P09-inspired budget control |
| B9a | Random routing | Cost-matched routing reference |
| B9b | Lightweight learned routing | P10-inspired selection |
| B9c | Existing abstraction \+ routing | Principal composite novelty challenge |
| B9d | Joint finite-grid selection | Conventional optimization reference |
| B10 / P1 | Larger reference / candidate SPATA | Matched requirements / conditional development |

# 11\. Preliminary feasibility experiment strategy

## 11.1 D04 prerequisite: define the task and reference

Specify one bounded human-facing advisory task beyond classifying SAFE/CAUTION/UNSAFE. Define evidence schema, uncertainty and staleness treatment, candidate actions, independent admissibility and utility references, mapping, delivery/fallback semantics and validated applicability. Specify whether preference interpretation or another residual operation actually requires a language model. No operational deployment during the pilot. If no independent domain-justified reference can be constructed, pause the advisory feasibility claim and revise the task.

## 11.2 Stage A/B: matched representation–solver study

T0 original advisory task; T1 structured evidence with equivalent information; T2 contextual masking; T3 verified deterministic delegation/abstraction. M0 deterministic rules/ranking/templates; M1 approximately 0.5B, M2 1.5B, M3 3B, M4 7–8B reference frozen configurations. Model families, quantization, actual hardware and prompts remain to be selected. Use the same evidence, reference, output format, verifier and applicable limits. Include raw pre-verification outputs as offline diagnostics only.

A planning example: four representations × five solvers × 100 scenarios × three repetitions \= 6,000 nominal evaluations, before removing incompatible/redundant cells and unnecessary deterministic repeats. This is not a validated sample-size plan. Start with a smaller smoke test, then predefine independent scenario-family splits for development/calibration and held-out testing. Preserve paired comparisons and cluster uncertainty; repeated stochastic runs estimate within-scenario variability, not additional independent evidence.

Stratify by evidence completeness, stale evidence, candidate count, dependency depth, constraint interaction, language and useful-advice feasibility. Include boundary cases and negative controls, and ensure transformations do not leak reference labels or supply hidden decision-solving information. Use equivalent preprocessing for M0 and learned baselines. Log rejected outputs, fallback and failure causes separately.

## 11.3 Stage C: test selection only if a meaningful representation effect exists

Compare fixed representation/model; fixed representation with lightweight RouteLLM-inspired selection; established abstraction followed by routing; joint finite-grid selection; and adaptive stopping where supported. Calibrate on separate data and evaluate selected policies on held-out scenarios. A per-case oracle using all observed test outcomes is an upper reference, not a deployable selection policy. Include routing, transformation and monitoring overhead. Only introduce a candidate SPATA algorithm when these methods leave a specific measurable limitation.

Sequential compression-first selection may miss an efficient representation–solver interaction. Joint search over a superset of feasible combinations has optimum cost no worse than the sequential choice under identical objectives, but that elementary inequality is not novel and does not include search overhead unless explicitly accounted for. Test the composite baseline: robust admissible set → existing decision abstraction → learned routing → calibrated stopping → independent verification → human decision.

## 11.4 Measurements and analysis

Record contract soundness, independent unsafe delivery, conditional unsafe rate, coverage/useful availability, false restrictions, counterfactual binding, retained optimal utility, realized utility and regret, candidate coverage and conditional selection quality, structural complexity, end-to-end latency distribution, peak RAM, tokens, energy where measurable, connectivity failures, construction and calibration overhead. Report confidence intervals and scenario-family breakdowns; distinguish unavailable measurements from zero costs. Compare Pareto frontiers under fixed requirements. Do not claim noninferiority without a prespecified margin and suitable uncertainty analysis.

# 12\. Conditional go/no-go and handoff

GO now: complete D04 formal problem specification and D05 pilot design; run a bounded baseline-first feasibility study. GO for further algorithm development only if a reproducible end-to-end resource or utility advantage is observed under equivalent requirements, a meaningful residual advisory task remains, and strong existing mechanisms fail a defined requirement that a distinct method can address.

REVISE if the effect is confined to a model family, scenario class, prompt format or unmeasured cost; if uncertainty reference is inadequate; if calibration is insufficient; or if the strongest composite baseline is competitive. NO-GO for a separate SPATA algorithm if deterministic methods dominate, ordinary abstraction/routing matches it, no feasible configuration improves, or transformation overhead cancels savings. Negative findings are informative and should not be hidden.

Next outputs: D04 — formal advisory problem and evaluation contract; D05 — preliminary feasibility protocol, dataset and reproducible baseline implementation; D06 — findings and go/no-go decision; D07 — conditional algorithm development only if justified. Discuss provisional research questions and scope with the supervisor before changing approved title/objectives. No additional broad literature exploration is proposed at this stage.

# 13\. Evidence limitations and provenance

D03 synthesizes D02 and the completed P06–P10 original-paper analyses. It is not a fresh independent audit of all ten originals. No experiments, code repositories, proof checking or hardware profiling have been reproduced here. Reported results are source values; derived arithmetic, counterexamples, conceptual cost models and proposed formal adaptations are labelled as our analysis. The matrix is corpus-limited; unaddressed cells do not prove field-wide absence. Publication links below are retained from the research records, not newly verified in this consolidation.

# 14\. Source register

D01 — Six-pass SLM exploration and SPATA feasibility: [https\://docs.google.com/document/d/1pjwLuCQiq0wPfxRsgpkcLeDW\_VATn5FyAwaq6pqSZUM/edit](https://docs.google.com/document/d/1pjwLuCQiq0wPfxRsgpkcLeDW_VATn5FyAwaq6pqSZUM/edit)

D02 — Mathematical Abstraction Foundations: [https\://docs.google.com/document/d/1DoMnXz6bQaYpHrVNKr6tmEjyh4W17Q9D\_YzU\_BbMIpY/edit](https://docs.google.com/document/d/1DoMnXz6bQaYpHrVNKr6tmEjyh4W17Q9D_YzU_BbMIpY/edit)

P01 Abel et al. (2016): [https\://proceedings.mlr.press/v48/abel16.html](https://proceedings.mlr.press/v48/abel16.html)

P02 Abel et al. (2020): [https\://proceedings.mlr.press/v108/abel20a.html](https://proceedings.mlr.press/v108/abel20a.html)

P03 Poli et al. (2023): [https\://proceedings.mlr.press/v206/poli23a.html](https://proceedings.mlr.press/v206/poli23a.html) (link retained from D02; verify bibliographic record before publication).

P04 Zhang et al. (2003): [https\://www\.scopus.com/pages/publications/1542315988](https://www.scopus.com/pages/publications/1542315988)

P05 Liu (2017): [https\://www\.scopus.com/pages/publications/85019050842](https://www.scopus.com/pages/publications/85019050842)

P06 Prasad et al. (2024): ADaPT: As-Needed Decomposition and Planning with Language Models. Uploaded original paper, pp. 4239–4243 appendices and Sections 3–6.

P07 Wang et al. (2026): [https\://arxiv.org/abs/2504.03635v5](https://arxiv.org/abs/2504.03635v5)

P08 Yan et al. (2023): [https\://aclanthology.org/2023.findings-emnlp.828/](https://aclanthology.org/2023.findings-emnlp.828/)

P09 Wang et al. (2026): [https\://arxiv.org/abs/2602.03814v2](https://arxiv.org/abs/2602.03814v2)

P10 Ong et al. (2025): [https\://arxiv.org/abs/2406.18665v4](https://arxiv.org/abs/2406.18665v4)

