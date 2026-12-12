# Reference isolation design (A004/DS-07; UR05 foundations; LK01–LK10)

**Status:**
- **Implemented in P3.2:** the static and data-level foundations (§2).
- **Designed, not implemented:** runtime isolation (§3). It must be built and **tested by runtime access denial before any held-out scientific evaluation**.
- **Claims not made:** separate directories, `.gitignore` rules and AST import checks do **not** establish runtime isolation, and this document does not claim that they do.

## 1. Information classes

| Class | Examples | Where | Who may read |
|---|---|---|---|
| Public, solver-visible | `AdvisoryCase` records (`A01-1.3`), declarative contract, public manifest | `data/synthetic/<set>/` | solver processes |
| Administrative | `CaseAdministration` (family, profile, template/parent group, leakage component, partition, seed, measured complexity), generation log, cell register | `data/administrative/<set>/` | dataset tooling, evaluator, auditors; **never solvers** |
| Protected | `PreferenceInterpretation` (gold intent, canary), `ReferenceRecord` (oracle output: C, utilities, useful sets, patterns, population class), invariant checks | `data/protected_references/<set>/` | evaluator only, after the run is finalized; **never solvers** |
| Historical read-only | frozen fixtures, schemas, contracts, reports | `tests/fixtures/p3_1*`, `schemas/history/`, `configs/contracts/*_v1.json`, … | everyone, read-only |
| Finalized run output | future solver outputs | `results/runs/` (P3.6+) | evaluator after finalization |

The seed and the generation configuration hash are administrative. With the public deterministic generator, they would reproduce the protected references. Public manifests therefore never carry them (model validator).

## 2. Foundations implemented in P3.2

1. **Schemas.** Solver-facing `AdvisoryCase` (`extra="forbid"` at every level) is separate from the protected `a01.domain.reference` and administrative `a01.domain.administration` models. Each has its own JSON Schema.
2. **Exports and manifests.** Separate public, administrative and protected artifacts, each with its own `A01-ARTIFACT-1.0` manifest and access classification. The public manifest is rejected if it carries a seed, a configuration hash or a `protected` path.
3. **Allowlist.** `a01.generators.export.ALLOWED_KEYS`: every key at every nesting level of a public record must be allowlisted.
4. **Vocabulary and canary scan.** The scan covers every public string value for:
   - family, profile and partition labels;
   - postponement and population labels;
   - oracle and annotation terms;
   - group-id prefixes and generator role names.
   
   Each protected interpretation carries a random canary. The build fails if any canary, or the word "canary", appears in a public file.
5. **Opaque identifiers.** Case, snapshot, plan, evidence and reference-trip ids are random hex from the seeded RNG. They are never derived from the family, role or answer. Candidate, evidence and sentence order is shuffled. The public file name is `cases.jsonl`. The smoke test checks that the position of the first useful candidate varies (LK04).
6. **Static import boundaries.** These are AST tests:
   - solver-facing domain and contract modules never import `a01.domain.reference`, `a01.domain.administration`, `a01.domain.annotations` or `a01.generators`;
   - the `a01` package never imports `reference_oracle`;
   - the oracle imports no `a01` module;
   - generators import only `a01.domain` and `a01.generators`;
   - solver-facing sources never name `protected_references`.
7. **Positive and negative leakage fixtures.** `tests/leakage/`:
   - **Positive control:** a clean generated case passes.
   - **Negative controls:** each of these 12 deliberate contaminations must be detected:
     - a canary;
     - a gold label;
     - a family label;
     - a profile label;
     - a partition label;
     - a population class;
     - a group id;
     - an answer word;
     - a semantic plan id;
     - a semantic case id;
     - a two-segment trip;
     - future evidence.
   - **Protected keys:** each of the 4 protected keys is rejected.
8. **Grouped partitioning** (DS-08). Union-find leakage components and the disjointness checker.

**Acceptance criteria not applicable in P3.2:**
- **LK08** (no gold intent in transformations): T0–T3 do not exist until P3.4.
- **LK10** (no test tuning): no experiment exists.

Both appear as explicit skipped tests with reasons, not as passes.

## 3. Runtime isolation required before held-out evaluation (design only)

1. **Process separation.** The solver runs in a container (or an equivalent sandbox: separate OS user, read-only bind mounts, no network). Its filesystem view contains only:
   - the public case file(s) of the run;
   - the declarative contract;
   - the solver code.
   
   `data/protected_references/`, `data/administrative/`, `reference_oracle/` and the generation configuration are **not mounted**.
2. **Input allowlist.** The harness passes each solver one validated `AdvisoryCase` (re-serialized from the model, not the raw file) through a narrow interface. Solver outputs are written to a run directory that the solver cannot read back across cases.
3. **Evaluator separation.** A separate evaluator process, with a separate credential or mount, reads protected references only after the run is finalized and hashed. There is no feedback into solving (LK10).
4. **Held-out secrets.** Held-out data must be generated with a secret, high-entropy seed. The published smoke seed is never used for held-out data, and smoke data is never counted as held-out (DS-08).
5. **Runtime access-denial tests (mandatory gate).** Before held-out evaluation, from inside the solver sandbox:
   - attempt to open each protected and administrative path;
   - attempt to import `reference_oracle` and `a01.domain.reference`;
   - attempt to list parent directories;
   - attempt network egress.
   
   Every attempt must fail, and the run manifest must record the test results. A planted canary file outside the mount must remain unreadable.
6. **Audit.** Scan the run manifest and solver outputs for canaries and protected vocabulary before evaluation.

Until §3 is implemented and its tests pass, results on any held-out set are **not** admissible as scientific evidence.

## P3.3 addendum (A005/BD-06): B0 static checks

The deployable baseline `a01.baselines` is covered by the same kind of **static** foundations (`tests/leakage/test_b0_isolation.py`):
- an import allowlist;
- no file-system or environment access except a supplied configuration path;
- no shortcut identifiers or literals;
- the shared decision core imported only by B0 and the evaluation-only B0-ORACLE-INTENT diagnostic.

These do not change the conclusion of §3. Runtime isolation and access-denial tests are still required before any held-out evaluation, and B0 must run inside that boundary like every other solver.

## P3.4 addendum (A006 §14): representation static checks

The representation package `a01.representations` has the same kind of **static** foundations (`tests/leakage/test_representation_isolation.py`):
- an import allowlist (no oracle, protected, generator, evaluation or baseline modules);
- no file-system or environment access, except `load_config` reading a supplied configuration path;
- no protected identifiers in code.

Every produced payload is checked by `a01.evaluation.representation_leakage.payload_problems` (key allowlist, protected vocabulary, canaries, case and hash markers, candidate-id and order agreement, removed-candidate visibility, derived-field provenance). Twenty contaminated fixtures must be detected. LK08 is active.

The development driver evaluates the oracle only after every transformation result is final. That ordering is enforced by code structure, not by a process boundary. §3 still applies unchanged: runtime isolation (UR05) is required before any held-out evaluation.

## P3.5 addendum (A007 §9): verification and evaluation boundary

- `a01.verification` (proposal, binding, reason codes, rendering, records, verifier, pipeline, B0 adapter) has a static import allowlist: contracts, `representations.base` and public domain modules only. Only `b0_adapter` reads `a01.baselines.proposal` (B0's output schema). Forbidden: `reference_oracle`, `a01.domain.reference/annotations/administration`, `a01.generators`, `a01.evaluation`. Also no file or environment access and no protected identifiers (`tests/leakage/test_verification_isolation.py`, with negative controls).
- Outside `a01.verification` and `a01.evaluation`, no `a01` module imports the verifier (`test_module_boundaries.py`).
- Neither `verify` nor `execute_run` has any reference parameter. Protected canaries placed in solver text, reason codes or evidence refs never reach the delivered output. A protected field injected into a case is refused by the case schema.
- The development driver finalizes every run record before computing any reference. Scoring reads `A01-REF-1.1` only and checks case, contract and evaluation-time identity. No run record contains a protected canary (integration scan).

These remain static and in-process controls. §3 applies unchanged: runtime isolation (UR05) is required before any held-out evaluation.

## P3.6 addendum (A008 §16): adapter boundary

- `a01.adapters` has a static import allowlist:
  - the adapters package itself;
  - `domain.base`, `domain.case`, `domain.contract`;
  - `representations.base`;
  - `baselines.b0`, for `solvers.py` only.
- Only `a01.verification.execution` imports the adapters (`test_module_boundaries.py`, `test_verification_isolation.py`).
- An adapter receives only `GenerationRequest`: the public case (B0) or the formatted prompt. The prompt is checked to equal the fixed wrapper plus the exact payload.
- The adapters use no network calls and only listed I/O: hardware probing, reading the model register, launching a measured child process (`tests/leakage/test_adapter_isolation.py`).
- **Prepared for P3.7.**
  - `measure_child_process` (child launch with its own high-water mark and exit code).
  - The adapter lifecycle (load / generate / cancel / close), which can be placed behind a process boundary.
  - No runtime isolation is implemented or claimed. §3 still applies: UR05 is required before any held-out evaluation.

## P3.7 addendum (A009 §5): runtime isolation

- Solvers can run in a Seatbelt-sandboxed worker (`RUNTIME_ISOLATION_PROTOCOL.md`). The worker stage contains only `domain`, `contracts`, `baselines`, `representations` and `adapters`. The `evaluation`, `verification`, `experiments` and `generators` packages, the oracle, data, configs and the repository are absent and unreadable.
- A runtime audit from inside the sandbox denies the protected reference, administrative metadata, generation configuration, a planted canary, the oracle and evaluation imports, the repository, traversal and symlink escapes, environment secrets, host files, the network, other attempts' outputs, writes outside the attempt's output, and exec. Positive controls pass, and the misconfiguration control is detected.
- `a01.experiments` is the only package allowed to import `a01.evaluation`, and only for evaluation after verified finalization. Nothing imports `a01.experiments`. `worker_main.py` may not import verification.
- Still open: OS isolation of the transformation and verifier steps (§3 continues to apply for those).
