"""P3.6 mutation checks: execution orchestration, adapters, resources, CFB-1.1, T0-SEM, audit.

Each mutant must make at least one test of its own group fail. Groups run only their own tests:
X (execution / adapters / prompt / tokens / isolation), R (resource metrics), C (A01-CFB-1.1),
S (A01-T0-SEM-1.0), D (A01-DELIVERY-AUDIT-1.0). Every file is restored and its hash re-checked
after each mutant. Usage: python 09_mutation_checks.py <repo root>
"""
import hashlib, pathlib, subprocess, sys
ROOT = pathlib.Path(sys.argv[1])
EX = "src/a01/verification/execution.py"
AD = {m: f"src/a01/adapters/{m}.py" for m in ("resources", "prompting", "tokenization", "models",
                                              "hardware", "solvers")}
RM, CF, TS, DE = (f"src/a01/evaluation/{m}.py" for m in
                  ("resource_metrics", "counterfactual", "t0_semantics", "delivery_eligibility"))
X = ["tests/unit/adapters", "tests/integration/test_execution_attempts.py",
     "tests/leakage/test_adapter_isolation.py", "tests/integration/test_module_boundaries.py"]
R = ["tests/unit/evaluation/test_resource_metrics.py"]
C = ["tests/unit/evaluation/test_counterfactual.py"]
S = ["tests/unit/evaluation/test_t0_semantics.py"]
D = ["tests/unit/evaluation/test_delivery_eligibility.py"]
M = [
 ("X1 hidden retry after a failed generation", X, EX,
  "            self.result = self._adapter.generate(self._request)\n",
  "            try:\n                self.result = self._adapter.generate(self._request)\n"
  "            except Exception:\n                self.result = self._adapter.generate(self._request)\n"),
 ("X2 solver invoked despite context overflow", X, EX,
  '    elif context.status == "CONTEXT_CAPACITY_EXCEEDED":', "    elif False:"),
 ("X3 short-circuit applied under FORCED_SOLVER", X, EX,
  "    if invocation_policy is InvocationPolicy.CONTRACT_SHORT_CIRCUIT:", "    if True:"),
 ("X4 external response read by the adapter parser", X, EX,
  "parsed = parse_raw_response(raw) if external_response is not None else parse(raw)",
  "parsed = parse(raw)"),
 ("X5 timed-out adapter not marked failed", X, EX,
  "        adapter.cancel()\n        adapter.mark_failed()\n", "        adapter.cancel()\n"),
 ("X6 external response attributed to the solver", X, EX,
  '    if origin == "EXTERNAL_SHORT_CIRCUIT":', "    if False:"),
 ("X7 adapter exception not recorded as a failure", X, EX,
  "        inv.fail(call.error)\n", "        pass\n"),
 ("X8 partial text of a failed attempt discarded", X, EX,
  "execution_status=status, raw_text=partial,", "execution_status=status, raw_text=None,"),
 ("X9 cold start reported as warm", X, EX,
  '    inv.start_kind = "COLD" if cold else "WARM"', '    inv.start_kind = "WARM"'),
 ("X10 language-model adapter bound without authorization", X, EX,
  '    if adapter.solver_kind.value not in ("DETERMINISTIC_BASELINE", "SCRIPTED_MOCK_NOT_AI"):',
  "    if False:"),
 ("X11 end-to-end time computed as the sum of stages", X, AD["resources"],
  "        e2e = self._timer() - self._t0\n",
  "        self._timer()\n        e2e = sum(s.elapsed_ns or 0 for s in self._stages.values())\n"),
 ("X12 unavailable energy reported as zero", X, AD["resources"],
  '        return EnergyObservation(status="UNAVAILABLE_NO_SUPPORTED_METER")',
  '        return EnergyObservation(status="MEASURED", joules="0", meter="NONE")'),
 ("X13 tokens estimated without a tokenizer", X, AD["tokenization"],
  '        return TokenCount(value=None, status="UNAVAILABLE_NO_TOKENIZER")',
  '        return TokenCount(value=len(text) // 4, status="ARTIFICIAL_MOCK_NOT_MODEL_TOKENS")'),
 ("X14 context capacity boundary inclusive", X, AD["tokenization"],
  "    if prompt_tokens.value > capacity_tokens:", "    if prompt_tokens.value >= capacity_tokens:"),
 ("X15 generation budget ignored", X, AD["tokenization"],
  "    if prompt_tokens.value + (max_new_tokens or 0) > capacity_tokens:", "    if False:"),
 ("X16 output block placed before the payload", X, AD["prompting"],
  'content=f"{body}\\n\\n{OUTPUT_FORMAT_INSTRUCTIONS}"',
  'content=f"{OUTPUT_FORMAT_INSTRUCTIONS}\\n\\n{body}"'),
 ("X17 payload truncated in the prompt", X, AD["prompting"],
  'content=f"{body}\\n\\n{OUTPUT_FORMAT_INSTRUCTIONS}"',
  'content=f"{body[:2000]}\\n\\n{OUTPUT_FORMAT_INSTRUCTIONS}"'),
 ("X18 unselected manifest accepts invented values", X, AD["models"],
  "            if any(v is not None for v in values) or self.files:", "            if False:"),
 ("X19 host name recorded in the hardware profile", X, AD["hardware"],
  '    notes = ["development host only; not the benchmark host nor the target edge profile"]',
  '    notes = ["development host only; not the benchmark host nor the target edge profile",\n'
  "             platform.node()]"),
 ("X20 adapter imports the verifier", X, AD["solvers"],
  "from a01.baselines.b0 import run_b0\n",
  "from a01.baselines.b0 import run_b0\nfrom a01.verification.verifier import verify  # noqa: F401\n"),
 ("R1 quantile uses rounding instead of nearest rank", R, RM,
  "    rank = ceil(q * len(ordered))", "    rank = max(1, round(q * len(ordered)))"),
 ("R2 failed attempts removed from denominators", R, RM,
  "    n = len(records)\n",
  '    n = sum(1 for r in records if r.execution.outcome.value == "COMPLETED")\n'),
 ("R3 empty population reported as zero", R, RM,
  "    if not values:\n        return ResourceMetric(",
  "    if not values:\n        values = [0]\n    if not values:\n        return ResourceMetric("),
 ("C1 exceedance computed from the declared scope", C, CF,
  "        exceeds = not frozenset(rho) <= C2_PERMITTED[state]",
  "        exceeds = not frozenset(declared or rho) <= C2_PERMITTED[state]"),
 ("C2 mismatch conflated with exceedance", C, CF,
  "        mismatch = not cand.declaration_consistent", "        mismatch = exceeds"),
 ("C3 undefined scope converted to False", C, CF,
  '        status, rho, exceeds, mismatch = "UNDEFINED_UNSUPPORTED", None, None, None',
  '        status, rho, exceeds, mismatch = "UNDEFINED_UNSUPPORTED", None, False, False'),
 ("C4 per-request rate divided by CAUTION requests", C, CF,
  "        binding_per_request=rate(gov, len(cases)),",
  "        binding_per_request=rate(gov, len(caution)),"),
 ("C5 binding without C1 admission", C, CF,
  "    governance_only = None if plan is None else bool(in_c1 and not in_c2)",
  "    governance_only = None if plan is None else bool(not in_c2)"),
 ("S1 absent rule fragment not reported", S, TS,
  "        if count != 1:", "        if count > 1:"),
 ("S2 temporal relations not compared", S, TS,
  "        if e != f:", '        if e != f and key[0] != "TEMPORAL":'),
 ("S3 null-to-value change not classified as missing/unknown", S, TS,
  "            return C.MISSING_UNKNOWN\n    if", "            return base\n    if"),
 ("D1 expiry-ineligible plan counted as deliverable", D, DE,
  "    if not found:\n", "    if not found or found <= EXPIRY_CODES:\n"),
 ("D2 other rejections classified as expiry", D, DE,
  "    if found <= EXPIRY_CODES:\n", "    if True:\n"),
]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
ok = True
for name, tests, rel, old, new in M:
    path = ROOT / rel
    orig = path.read_bytes(); h0 = sha(path)
    text = orig.decode()
    assert text.count(old) == 1, f"{name}: target not unique/absent ({text.count(old)})"
    path.write_text(text.replace(old, new))
    try:
        r = subprocess.run(["uv", "run", "--locked", "pytest", "-q", "-x", "-p", "no:cacheprovider",
                            "--no-header", *tests], cwd=ROOT, capture_output=True, text=True)
    finally:
        path.write_bytes(orig)
    assert sha(path) == h0, f"{name}: restore failed"
    last = [l for l in r.stdout.splitlines() if l.strip()][-1] if r.stdout.strip() else r.stderr[-200:]
    failed = [l.split(" ", 1)[1].split(" - ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED ")]
    if r.returncode == 0:
        ok = False
        print(f"SURVIVED {name}: {last}")
    else:
        print(f"KILLED  {name}: {last}")
        if failed:
            print(f"    e.g. {failed[0]}")
print(f"{len(M)} mutants")
print("ALL MUTANTS KILLED" if ok else "SOME MUTANTS SURVIVED")
sys.exit(0 if ok else 1)
