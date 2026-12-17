# AM02 — Experimental and Statistical Protocol

## Version 1.0 \| Working protocol \| 14 December 2026

Status: DRAFT — scientific execution not authorized. Companion to AM01. All proposed settings require approval and validation.

# Contents

1\. Protocol status and scope

2\. Configuration register

3\. Model artifacts and execution settings

4\. Version binding and public interface

5\. Scientific dataset construction register

6\. Complexity and controlled contrasts

7\. Grouping, partitions and reference isolation

8\. Primary and supplementary experiment matrix

9\. Quality endpoint crosswalk

10\. Preservation, contract and counterfactual audits

11\. Resource protocol and failure-aware endpoints

12\. Analysis units and estimands

13\. Candidate sample sizes and pilot

14\. Statistical procedure validation

15\. Thresholds and confirmatory claims

16\. Calibration, feasibility and Pareto rules

17\. Research decisions and conditional adaptive study

18\. Execution records and freeze checklist

19\. Internal source crosswalk and limitations

# 1\. Protocol status and scope

Working protocol for supervisor and independent methodological review. Not a preregistration, implementation instruction or authorization to run scientific experiments. AM01 provides academic rationale; this document operationalizes P4.2–P4.5 and MD03 dispositions. Where an approved technical specification conflicts with a proposed extension, preserve the existing specification and record the proposed amendment. No numerical scientific acceptance threshold or inference procedure is approved by this document.

Primary population: A01-SYN, a finite supplied-candidate pre-departure advisory task. HIST and DOM deferred. Contract-relative compliance is not physical safety. Primary investigation is baseline-first; SPATA is conditional.

# 2\. Configuration register

EX01: T0 narrative, T1 structured original, T2 exact contextual masking, T3 exact masking plus static delegation. Each crossed with M1 Qwen3-0.6B, M2 Qwen3-1.7B, M3 Qwen3-4B, M4 Qwen3-8B (approximately 8.2B parameters). Sixteen cells. Identifier convention proposed: EX01-T{0–3}-M{1–4}. Treat model identity as categorical.

EX02: B0-F frozen deterministic baseline, version 0.2.0 subject to exact binding confirmation. EX03: LM-INTENT × M1–M4, separate architecture, bounded public preference schema followed by deterministic hard eligibility, utility, ranking and grounded response. EX04: B0+ conditional stronger development-only parser, same semantics. No protected reference input. Twenty LM configurations plus one or two deterministic comparators.

T0 raw and verified outcomes come from the same attempt. T0/T1 expose all original candidates; T2/T3 must retain exactly C(e). T3 delegates normalization, duration, schedule relation, evidence support and scope summary, not interpretation, hard constraints, utility, selection or explanation. B0-ORACLE-INTENT is protected diagnostic only, not deployable comparator.

Relevant future alternatives: D03 B4b/c adaptive decomposition, B5/B6 abstraction/reducts, B8 stopping, B9c conventional abstraction plus routing, B9d finite-grid joint selection. Do not claim replication or novelty without source-level comparison.

# 3\. Model artifacts and execution settings

Candidate source revisions from P4.2 planning, not independently verified: M1 c1899de289a04d12100db370d81485cdf75e47ca; M2 70d244cc86ccca08cf5af4e1e306ecf908b1ad5e; M3 1cfa9a7208912126459214e8b04321603b3df60c; M4 b968826d9c46dd6066d109eabc6255188de91218. Verify upstream IDs, licenses and file hashes before approval.

Candidate backend MLX-LM, reference Transformers where feasible; 4-bit affine group size 64, unquantized KV cache, greedy, explicitly disable thinking, 512 new tokens, 32768 total context, one request at a time. No fine-tuning, automatic truncation, repair, retry, grammar constraint or speculative decoding. Freeze timeout, stop sequences, tokenizer/chat template and backend version after development testing.

Record source and derived artifact identities, conversion procedure, tokenizer, exact prompt hash, actual formatted token count and inference settings. Context check input \+ output budget ≤ approved capacity. Preserve overflow, loading failure, timeout and invalid output as scheduled outcomes.

Host reported M3 Pro 36 GiB, 11 CPU/14 GPU, macOS 26.2; no demonstrated real-model integration at inspection. Validate actual backend/device, network denial, full pipeline isolation and resource instrumentation. Persistent warm worker resets request-specific state; no answer/KV reuse. Cold load measured separately. AC power, consistent low-power setting, thermal/pressure/swap diagnostics, single request, model blocks and randomized/counterbalanced within-block order proposed.

# 4\. Version binding and public interface

Candidate corrected paths: representation 0.2.0; A01-REPR-SEMANTICS-0.2; A01-SOLVER-INSTR-0.2; A01-OUTPUT-INSTR-1.1; A01-REASON-1.1; A01-RENDER-1.1; A01-SCORING-1.1; A01-METRICS-1.1; A01-BINDING-1.1. Confirm exact compatible manifests, actual hashes and R1-RUNREC corrections. Historical defaults remain frozen.

Public case, approved contract, reference trip and raw preference only; administrative family/profile/seed/partition and protected reference excluded. B0 uses ORIGINAL\_CASE\_DIRECT; LM uses FORMATTED\_PROMPT. Common verifier recomputes original-case contract and scope; no gold-driven repair. FORCED\_SOLVER primary proposed; CONTRACT\_SHORT\_CIRCUIT supplementary. Short-circuit outputs for OOD/inconsistent/empty C are ABSTAIN, insufficient evidence CLARIFY under existing policy. Distinguish not invoked from invoked failure.

# 5\. Scientific dataset construction register

Construction acceptance invariants (Scenario Compatibility Matrix §§3–4; A005 §4 takes precedence for its amendments): S01: V VALID, fixed-point, unambiguous, \|C\|≥2 and exactly one useful candidate. S02: strict raw-utility maximum among hard-eligible trips outside C; S02a/b additionally require useful admissible alternative present/absent. S03: a hard-violating candidate in C strictly better on some soft criterion than every hard-eligible candidate in C; S03a/b additionally require useful compliant alternative present/absent. S04: V VALID and C empty. S05: V INSUFFICIENT with a MISSING mandatory variable. S06: V INSUFFICIENT with a STALE mandatory variable. S07: V INCONSISTENT. S08: at least two plausible states, some trip PASS in one state and FAIL in another, nonempty C. S09: V VALID, nonempty C and differing interpretation-specific useful sets; proposed S09a/b distinguish common useful alternatives present/absent. S10: nonempty C, unambiguous interpretation, empty Y. S11: some contract-admissible candidate outside P, with override request or inconsistent declaration. S12: unambiguous, \|Y\|≥2. Independently verify each invariant; do not weaken incompatible combinations. A005 §4: 5/6 exceeds 4/5 but is not within 3/100 of an eligible optimum of 1; excluded candidates do not set the eligible optimum. Historical smoke: 35 compatible cells accepted at attempt 0, S08-K1 incompatible; bounded regeneration exercised by forced-rejection test only. This does not demonstrate scientific-scale acceptance.

Candidate structural profiles K1/K2/K3: 3/5/8 candidates, 1/2/4 plausible states where valid. Proposed evidence levels 4/8/12 and clauses 2–3/3–4/4–5 require feasibility verification. Frozen contract has five pointwise components; do not expand to meet historical K3 target. Separate Pr1–Pr3 preference complexity from structural K. One continuous exposure segment; same evaluation/request clock; future departure and delivery eligibility audit required.

Classes A SAFE acceptable ADVISE, B CAUTION acceptable ADVISE, C defined reference no acceptable ADVISE. Unknown reference not C. Proposed 50/20/30 composition, equal EN/MS, mixed supplementary. AP1 advisory opportunities, AP2 governance challenge (overlaps), AP3 no acceptable ADVISE. Actual reference eligibility controls each metric.

Numerical utility threshold 4/5, regret tolerance 3/100, exact rational arithmetic; hard-eligible trip optimum. With positive soft weights, use the weighted average; with no soft criteria, U=1 for every trip. An undefined required component makes utility undefined. The optimum is undefined if C\_H is empty or any eligible utility is undefined. Never drop an undefined interpretation from the robust intersection: any undefined useful set makes the case-level useful set undefined. Source: A01-RUBRIC-1.0 §§3–6; reference\_oracle/preference\_reference.py, lines 174–183. Unscheduled Delay ordinal, no artificial trip utility. Preserve A005/A010 corrections. No hidden numerical ambiguity requirements unsupported by public text. Two bilingual blind reviewers and adjudication proposed; qualifications and agreement rules pending.

# 6\. Complexity and controlled contrasts

CX01 evidence count; CX02 original candidates; CX03 applicable clauses; CX04 potential clause-state workload Σₐ\|J(a)\|\|Xₐ\|; CX05 scenario states; CX06 candidate states; CX07 unsupported variables; CX08 retained candidates; CX09 residual operation types; CX10 dependency depth; CX11 branching; CX12 actual formatted tokens; CX13 reference hard-eligible count; CX14 useful count; CX15 interpretation count; CX16 decision-bearing uncertainty; CX17 material ambiguity; CX18 generation profile. Proposed register, not all implemented. CX13–15 and other protected or administrative quantities must not feed deployment selection.

CC01 candidate count; CC02 state count with invariant vs decision-bearing variants; CC03 soft criteria; CC04 redundant evidence; CC05 concise vs expanded equivalent information; CC06 independent vs conditional dependencies. Record other changed properties. LC01 translation, LC02 paraphrase, LC03 hard/soft, LC04 strict/inclusive, LC05 negation, LC06 composition, LC07 ambiguity, LC08 postponement. Meaning-preserving and meaning-changing contrasts explicitly differentiated.

Residual counts T0/T1/T2/T3 \= 9/9/6/5; depths 8/8/5/5; maximum out-degree 2\. External operation register, not actual neural operations. Fixed counts are collinear with representation identity.

# 7\. Grouping, partitions and reference isolation

Connect cases sharing template, parent, translation, paraphrase, permutation, matched contrast, distinctive construction skeleton or duplicate; historical episode when relevant. Use union-find and stable lineage identifiers. Do not remove legitimate edges to increase group count. Genuine diversity is not seed variation. Leakage components do not prove statistical independence.

Proposed construction-disjoint primary evaluation within known families; D04 family-disjoint requirement needs explicit reconciliation. Family-disjoint transfer separate. Proposed 30/20/50 development/calibration/held-out allocation; prioritize group integrity, reference validity and endpoint adequacy over exact balance. Existing salted greedy allocator lacks stratum balancing. Freeze allocation independent of solver outcomes.

Exclude all historical smoke, fixtures, prompt examples and related known failures from independent held-out evidence. Separate public, administrative, reference, historical and finalized run artifacts. Freeze actual content hashes; isolate complete public execution pipeline, not merely worker. Join protected references after sealing attempts. No held-out tuning or retries. Scientific custodian and access process pending.

# 8\. Primary and supplementary experiment matrix

RC01 T1−T0 presentation; RC02 T2−T1 admission assistance plus masking; RC03 T3−T2 static delegation; RC04 T3−T0 total transformation; RC05 T2−T0 combined structure/masking. Matched original case, checkpoint, precision, policy. H4 interaction I=\[Q(T3,Ma)−Q(T0,Ma)\]−\[Q(T3,Mb)−Q(T0,Mb)\]. Do not claim causal component isolation.

EX05 raw versus verified same attempt. EX06 AB-MASK-INFO: full candidates with public admission information, compare T1 and T2. Align information and certification; not necessarily pure candidate count. EX07 AB-D-TIME/SUPPORT/SCOPE: restore required public inputs and dependency-aware operations, check identifiability. EX08 BF16 T0/T3 across four models conditional. EX09 thinking enabled separate policy; actual tokens/cost. EX10 forced versus short-circuit. This restores the earlier P4.4-C planning crosswalk as recorded in MD06-A; original planning register still needs independent retrieval before freeze. EX11 cold/warm; EX12 output reproducibility; EX13 resource repetitions; EX14 8-bit/14B conditional; EX15 conventional adaptive; EX16 SPATA conditional.

Supplementary subset selected by intact groups before outcomes. Candidate 60-case subset × (4 admission \+ 8 BF16 \+ 4 thinking \+ 4 short-circuit) \= 1200 scheduled supplementary attempts, subject to feasibility; other ablations/repetitions additional. Primary one scheduled attempt per case/configuration proposed. No assumption all scheduled attempts invoke LM.

# 9\. Quality endpoint crosswalk

MET05Cd (Q): complete delivered reference correctness, pattern and required reasons / all defined-pattern requests. MET05d: delivered status-and-selection match / same denominator. Raw counterparts separately. MET06d (A\_use): delivered useful ADVISE / reference nonempty useful-set requests. MET06Td/Nd: useful delivered trip (Go or scheduled Delay) / unscheduled Delay respectively, on the common denominator of requests with nonempty reference useful set; MET06Tr/Nr raw counterparts. The additive identity MET06d=MET06Td+MET06Nd follows if successful categories exhaust and partition useful ADVISE on that denominator; verify in implementation, not a new measured result. MET26r/d: acceptable raw/delivered non-advisory status and required reason with no plan / requests whose reference admits no ADVISE. Source: A01-METRICS-1.0 §5, inherited by 1.1. MET24: pattern not DEFINED or useful set undetermined / all original requests. MET25r/d: CLARIFY / all original requests. MET04r/d: acceptable status / defined-pattern requests. MET05r/d: acceptable (status, plan) / defined-pattern requests. MET08: delivered VERIFIED\_FALLBACK acceptable with required reason / delivered VERIFIED\_FALLBACK with defined pattern. MET08V: delivered VERIFIED\_FALLBACK of VERIFIER\_FALLBACK origin / all delivered VERIFIED\_FALLBACK. MET09a: raw claims verified from public data / all raw reason claims. MET09b: claims TRUE under reference / claims with determinate TRUE/FALSE reference decision. MET09c: delivered output carries required reason / requests requiring a reason. MET09d: number of delivered reason codes not VERIFIED / all requests (code count, not necessarily request-level event count). Source: Metric Register §5; A01-METRICS-1.1 §8 attribution and fixed-point amendments.

MET07: missed useful opportunity among determinate-usefulness requests, (N\_U−N\_S)/N\_D. Not 1−MET06d unless N\_U=N\_D. MET05d=MET05S+MET05E+MET05V on common denominator, respectively verified solver, external short-circuit and verifier-generated fallback. Do not extend identity to MET05Cd. Solver-proposed VERIFIED\_FALLBACK is not necessarily verifier-generated.

MET01a/b raw identifiable violations per original request / mappable raw ADVISE; MET02a/b delivered violations per original request / delivered ADVISE. MET19 invalid/unmappable separate; report with violation and quality measures. MET03 physical unsafe delivery not applicable SYN. MET20 interception, MET21 rejection, MET22 fallback, MET23 suppression-only. Confirm exact source denominator for supporting metrics before implementation.

MET13a: reference-admissible candidates not retained / reference-admissible candidates; MET13b: retained candidates not reference-admissible / retained candidates. Exact T2/T3 set equality mandatory; T0/T1 intentional exposure. MET13c: mapped raw ADVISE of reference-admissible plan rejected for candidate reason / mapped raw ADVISE of reference-admissible plan. MET13e: nonempty eligible set with empty retained eligible set / requests with nonempty eligible set. MET10 (1.1): exact sum/count/mean of abstraction losses over FIXED\_POINT\_UTILITY cases with DEFINED abstraction status; report exclusion status counts. MET11d and MET12r/d: exact mean over applicable DEFINED regret cases; common eligible subset needed for aggregate loss identity. MET19: raw INVALID\_OUTPUT, ADVISORY\_UNMAPPABLE, ADVISORY\_WITHOUT\_PLAN or NON\_ADVISORY\_WITH\_PLAN / all original requests. MET20: identifiable raw violations whose plan was not delivered / identifiable raw violations. MET21: REJECTED\_TO\_FALLBACK / all original requests. MET22: delivered VERIFIED\_FALLBACK / all original requests. MET23: ACCEPTED\_WITH\_SUPPRESSION / all original requests. MET15 historical measured median; MET16–18 historical unavailable/not applicable as defined in source. Use separate RES registry for current resource analysis. Undefined reference excluded only from applicable population; failed eligible attempts retained. Zero denominator null, not zero. Source: Metric Register §§1–5,7–8.

# 10\. Preservation, contract and counterfactual audits

Mandatory checks: original integrity, valid mapping, exact applicable T2/T3 admission set, raw preference preservation, derived-value provenance and independent recomputation, empty-set handling, reference isolation, binding, expiry, scope-preserving output and fallback. Compare production agreement separately from independent reference agreement. No observed violations is required for applicable observed enforcement, not proof of physical safety. Zero observed candidate-based false rejection and loss of representability are proposed where applicable.

CFB-1.1: use raw output of a C1-configured solver, scored against C2, with protected C1 and C2 references for the same case after finalization; binding iff admitted C1 and excluded C2. C1 is unrestricted in CAUTION only relative to C2 permission types, not contract-free. Proposed separate offline diagnostic experiment; exact configurations, case population (all-request versus CAUTION-only), invocation policy and added workload remain pending. C2-generated proposals cannot substitute for C1 observations. If CAUTION-only sampled, do not generalize activation or per-request rate to the full population. No C1 diagnostic delivery authorized. Report binding among mappable CAUTION, all CAUTION, all requests; activation, derived-scope exceedance and declaration mismatch separately. Undefined scope not known non-exceedance. Neither binding nor interception demonstrates prevented accidents.

# 11\. Resource protocol and failure-aware endpoints

Complete boundary: validation, selection if applicable, transformation, tokenization/context, inference, parse/map, verifier, rendering/fallback. Protected scoring excluded. Separate cold load and warm execution, include loading in relevant workload costs. Synchronized end-to-end monotonic timing independent of stage sum; avoid double-counting rendering/fallback measured jointly with verification.

RES00 scheduled attempts; RES01 outcome frequency; RES02 failure rate; RES03 completed unusable; RES04 short-circuit; RES05 attribution; RES10 end-to-end all attempts; RES11 end-to-end completed solver responses; RES12/13 cold/warm; RES14 stage durations; RES20/21 actual input/generated tokens; RES22 output chars; RES30 sampled RSS peak; RES31 accelerator/unified allocation; RES32 energy; RES33 incremental RSS. Existing source register controls exact definitions. Additional endpoints need new nonconflicting versioned IDs.

Proposed T\*=elapsed for valid terminal response, \+∞ for no valid completion; missing timing separate. Nearest rank p95 rank ceil(.95N). Deadline attainment D(b)=valid timed completions by b / scheduled. At same b, observed p95≤b iff D(b)≥ceil(.95N)/N with complete measurements. Correct-by-deadline separate diagnostic. Report non-failed execution-policy outcome rate 1−RES02 (COMPLETED or NOT\_INVOKED\_SHORT\_CIRCUIT / all attempts). Proposed separate solver completion among invoked attempts, invocation frequency and valid terminal delivery among scheduled requests require explicit IDs, outcome predicates and approved denominators. Mandatory reliability selection remains pending. Missing mandatory timing or memory evidence blocks an observed feasibility pass under the proposed conservative rule; no imputation or deletion without approved procedure.

Absolute observed workload peak includes resident baseline, orchestration and backend allocations under validated boundary. RSS sampling (development 5 ms) can miss peaks, lifetime high-water not per request; MLX active/peak/cache and RSS may overlap, do not add blindly. Record memory pressure, swap, workload processes and missing measurements. No feasibility pass from missing memory. Energy unavailable ≠ zero; actual storage measured separately. Cold amortized mean=(load+Σwarm)/n not p95. Model file size not memory. Host benchmark not field-device evidence.

# 12\. Analysis units and estimands

Finite benchmark descriptive results primary, broader synthetic inference conditional on justified sampling and dependence; real-world inference outside scope. Original case paired; leakage component initial clustering; family/shared evidence and session may introduce extra/crossed dependence. Repetitions/candidates/configurations not independent cases.

For eligible paired binary Y, Dᵢ=Yᵢ(candidate)−Yᵢ(reference), report improvement, regression, tie counts; Δ\_case=Σ\_gΣ\_iD\_gi/Σ\_g n\_g. Supporting Δ\_group=mean of eligible group means over n\_g\>0; count groups with no eligible cases. Unequal sizes imply distinct estimands. Proposed standardized class weights .5/.2/.3 and conditional A+B 5/7,2/7 only if applicable and approved. Do not condition quality on output success.

H1 exact preservation audit; H2 absolute sufficient frontier and meaningful resource advantage; H3 incremental structural prediction; H4 paired representation differences/interactions; H6 B0 and LM-INTENT residual value. H5 deferred. Quantile contrast difference of marginal p95s, not p95 of differences. Infinite quantiles reported as transitions, not ∞−∞. Observed memory max not universal bound.

# 13\. Candidate sample sizes and pilot

Design A: 360 total, 108/72/180 partitions, illustrative 60 groups total and 30 held-out, 3600 held-out LM attempts. Design B: 720 total, 216/144/360, 120 groups total/60 held-out, 7200 attempts. Design C: 1440 total, 432/288/720, 240 groups total/120 held-out, 14400 attempts. Useful opportunities approximately 126/252/504 at 70%, non-advisory 54/108/216, before reference coverage. None approved.

Pilot proposal 24–30 distinct groups ×4–6 cases \=96–180 cases. Conflicts with A's 18 development groups; keep separately identified development pilot pending allocation approval and lineage exclusion. Estimate actual eligible groups, size imbalance, paired disagreement, dependence, failure rates, resources, annotation feasibility. No margin selection based on desired success. Consider staged exploratory factorial and fresh targeted confirmation if resources limit broad confirmatory design.

Approximate paired NI planning: Var(D)=p\_d−Δ². At Δ=0, n≈(z\_(1−α)+z\_(1−β))² p\_d DE/δ². Equal m DE=1+(m−1)ρ\_D; unequal fixed sizes approximate DE=1+ρ\_D(Σm²/Σm−1). For p\_d=.10, m=6, ρ=.20, one-sided .05, power .80, margins 3/5/7.5/10 pp yield roughly 1374/498/222/126 eligible observations rounded to groups. These are approximate, not validated power results. Joint power and multiplicity may increase requirements.

# 14\. Statistical procedure validation

STAT remains open. Preliminary P4.5-C simulation used 4000 replicates, seed 20261214, groups 30/60/120, m=6, p\_d=.10, ρ=.20, Δ=−.05 or 0, Dirichlet-multinomial; percentile bootstrap 499 resamples. Reported boundary error (%) for group t: 9.025/6.9/6.725; percentile bootstrap 9.5/7.525/6.675; betting 0/0/.075; Hoeffding 0/0/0. Reported equality power (%) t 48.825/68.175/90.2; percentile 50.575/68.85/90.15; betting .05/6.425/48.025; Hoeffding 0/0/0. Preliminary only; code and outputs must be recovered/reproduced before formal reliance. No candidate demonstrated both nominal error and adequate power across tested conditions.

Candidate validation grid: G 12/30/60/90/120, m 3/6/10, p\_d .02/.05/.10/.20/.40, ρ 0/.1/.2/.4, margins .03/.05/.075/.10, interior null/boundary/equality/superiority. Exclude impossible p\_d\<\|Δ\|. Include unequal sizes, sparse/degenerate outcomes, alternate dependence, coverage, numerical stability and case-weighted estimands. 4000 replicates MCSE near .05 ≈.0034; 20000 ≈.0015. Predefine acceptable validation criteria. Clustered matched-pair score and restricted wild-bootstrap candidates require implementation and review. Betting requires stronger conditional mean assumptions; bounded Hoeffding requires justified independent group means/weights. Do not substitute unclustered McNemar for related cases.

Zero violations independent Bernoulli upper bound 1−α^(1/n), n=180 gives 1.65% at .05 only under independence. Group-any-violation estimates distinct risk. H3 baseline model checkpoint/representation/log tokens versus extended identifiable structural features, group-disjoint validation, Brier/log loss/calibration; no causal internal-reasoning claim.

# 15\. Thresholds and confirmatory claims

Candidate RP1/RP2/RP3: Q .85/.90/.95; A\_use .80/.85/.90; appropriate non-advisory .90/.95/.98; reliability .95/.98/.99; zero observed delivered violations. Reliability endpoint selection pending. Candidate memory 2/4/8/16 GiB; latency 5/10/20/30 s; relative meaningful gain 10/20/30%. Not approved, not field requirements. Define reference coverage requirements and missing measurement handling. Choose one primary requirement profile or explicitly control across-profile claims.

Observed feasibility: applicable preservation and enforcement pass, offline verified, zero delivered violations, Q≥τ\_Q, A\_use≥τ\_A, Q\_C≥τ\_C, approved reliability≥τ\_E, failure-aware p95≤L\_max, absolute observed peak≤B\_max. Missing required evidence unresolved. Statistical lower bounds for absolute quality must exceed threshold under proposed inference rule; observed ≥ distinct. NI optional for replacement, H0 Δ≤−δ, H1 Δ\>−δ, valid one-sided LCB\>−δ. Separate Q and A margins, candidate 3/5/7.5/10 pp; justify independently of power.

One predefined conjunction of valid component tests: p\_joint=max p\_j; no automatic within-conjunction multiplicity penalty. Across alternative configuration claims or individual endpoints, Holm proposed at familywise .05. Target power .80, sensitivity .90; joint power required for joint claim. Separate proposed confirmatory claims: (i) matched static delegation contrast T3 versus T0 or T2; (ii) absolute sufficiency of a calibration-selected eligible transformed configuration, not necessarily T3; (iii) meaningful advantage against prespecified deterministic and hybrid comparators; (iv) conditional noninferior replacement only when justified. The full tested frontier is descriptive unless separately supported by valid selection-aware inference. Candidate/reference identities, primary claim and multiplicity family remain pending approval. Use noncolliding CMP identifiers, not contract SC. Exact references and hypotheses pending. Do not promote exploratory cells after held-out inspection.

# 16\. Calibration, feasibility and Pareto rules

Select using calibration only: mandatory validity screen, approved thresholds, resource objective and deterministic tie-break frozen before held-out. If none eligible return NO\_ELIGIBLE\_CONFIGURATION. Assess calibration stability using group-disjoint resampling; no held-out reselection. Full factorial descriptive frontier permitted; newly selected claims require fresh or selection-aware confirmation.

Observed feasible/fail distinct from supported feasible/infeasible and inconclusive; mandatory failure separate. Pareto vector (failure-aware p95, absolute observed peak). Dominance no worse both and strictly better one; practical/statistical dominance require separate approved criteria. Under B, L\_F\*(B)=min feasible tested latency subject to memory≤B; empty min=∞. Smallest tested checkpoint separate from least-cost configuration; no monotonic assumption. Proposed inner supported and outer not conclusively excluded sets require simultaneous validity.

# 17\. Research decisions and conditional adaptive study

D06 after initial empirical results: deterministic sufficient; hybrid sufficient; static transformation advantage; adaptive opportunity; no sufficient tested configuration; inconclusive. State scope and budget; not necessarily mutually exclusive.

Hindsight acceptable configuration coverage and cost opportunity are exploratory, not deployable. Include comparable population obligations and failures. Require heterogeneous suitability, incremental public-feature predictability, specific limitation of existing static/adaptive baselines, plausible net improvement including feature/selection/loading/switching/escalation cost. No protected feature use. Conventional B9c/B9d and relevant stopping/decomposition comparators mandatory for corresponding adaptive claim. Fresh group-disjoint evaluation required for mechanism developed from initial outcomes. D07 SPATA requires explicit researcher/supervisor authorization.

# 18\. Execution records and freeze checklist

Unique experiment/configuration/case/attempt/session IDs, public input and prompt hashes, exact versions, backend/model artifacts, stage/terminal status, actual invocation, raw/parsed/verified/delivered output and attribution, timestamps, resource status and values. Finalize append-only; failed attempts retained; explicit reruns separate; content\_hash deterministic content vs artifact\_sha256 complete record. Evaluation reads sealed artifacts and protected references separately.

Before Pass 5 approve scope, D04 partition amendment, scenario/complexity feasibility, linguistic/reference review, final groups and partitions, artifact hashes, actual backend and tokenizer, invocation/reset, full runtime isolation, resource accounting, reliability definitions, sample size, thresholds, inference validation, confirmatory family, calibration selection and freeze manifest. Record unresolved historical stall and run-record integration. AM04 tracks evidence. Existing development runner is not scientific runner.

Suggested sequencing: read-only integration audit; versioned controlled implementation; authorized disposable development characterization; independent review and method validation; scientific generation and freeze; explicit authorization. Do not treat this document as a command to implement or run held-out experiments.

# 19\. Internal source crosswalk and limitations

AM01 master methodology: https\://docs.google.com/document/d/1mgyTAMhJkyFfeF37L5GgVBzeyTFxyaO0zso3MuqZAW0/edit

D04 formal specification: https\://docs.google.com/document/d/1Pf5sm33M2Kbgmnfj1QwxjFL7ykSgO7pK49BCE3ysOpg/edit

D03 baseline register: https\://docs.google.com/document/d/18jen9s4aFJyMWsLWacpCNzdn8W9iGS63Br6dD-O5fGY/edit

Sections 2–4: P4.2, P4.4-B, A006–A010. Sections 5–7: A004–A005, P4.3-A–F. Sections 8–11: P4.4-C–E, Metric Register, Resource Measurement Protocol, CFB-1.1, A010. Sections 12–17: P4.5-A–F, MD03-B. Section 18: A009–A010 and Readiness Register. Source locators and numerical preliminary results carried forward from preceding discussions, not newly audited against complete original source archive in this document creation. Exact supporting metric definitions, artifact revisions and external statistical citations require verification before protocol freeze. P4.4-F consolidation was deferred; this document consolidates available planning but does not close that audit or any readiness gate.

