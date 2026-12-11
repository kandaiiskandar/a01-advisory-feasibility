"""P3.4 mutation checks: parser boundary, T0-T3 transformations, preservation and leakage.

Each mutant must make at least one test of its group fail. Group P runs the B0 parser tests.
Group R runs the representation unit, property, leakage and smoke integration tests. Group E
runs ONLY the hand-worked preservation and leakage tests, so the independent evaluators are
shown to be discriminated by their own tests. Every file is restored and its hash re-checked
after each mutant.
"""
import hashlib, pathlib, subprocess, sys
ROOT = pathlib.Path(sys.argv[1])
PA = "src/a01/baselines/parser.py"
T0, T1, T2, T3 = (f"src/a01/representations/{m}.py" for m in ("t0_narrative", "t1_structured", "t2_masked", "t3_delegated"))
BASE, PRES, LEAK = "src/a01/representations/base.py", "src/a01/evaluation/preservation.py", "src/a01/evaluation/representation_leakage.py"
P_TESTS = ["tests/unit/baselines"]
R_TESTS = ["tests/unit/representations", "tests/property/test_representation_properties.py",
           "tests/leakage/test_representation_isolation.py", "tests/leakage/test_public_export_isolation.py",
           "tests/integration/test_representations_development.py"]
E_TESTS = ["tests/unit/representations/test_preservation.py", "tests/leakage/test_representation_isolation.py"]
M = [
 ("P1 day references ignored", P_TESTS, PA,
  "    if _has(DAY_REFERENCE, clause):\n        return ParseIssue(code=IssueCode.UNSUPPORTED_DAY_REFERENCE, clause=clause)\n", ""),
 ("P2 conditions and exceptions ignored", P_TESTS, PA,
  '    if _has(CONDITION, unconditioned) or (topics != ["POSTPONE"] and _has(CONDITIONAL, clause)):',
  "    if False:"),
 ("P3 closed lexicon not enforced", P_TESTS, PA, "    unknown = unrecognized_words(clause)\n", "    unknown = []\n"),
 ("P4 negated fuel preference reversed", P_TESTS, PA,
  '    if _has(NEGATION, re.sub(NEGATED_MUCH, " ", clause)):', "    if False:"),
 ("R1 T2 keeps every candidate", R_TESTS, T2,
  "    kept = tuple(c for c in case.candidate_plans if c.plan_id in admitted)", "    kept = tuple(case.candidate_plans)"),
 ("R2 T2 drops the supported unscheduled Delay", R_TESTS, T2,
  "    kept = tuple(c for c in case.candidate_plans if c.plan_id in admitted)",
  "    kept = tuple(c for c in case.candidate_plans if c.plan_id in admitted and c.trip)"),
 ("R3 T2 shows removed candidates in the payload", R_TESTS, T2,
  "    task = structured_task(prepared, kept,", "    task = structured_task(prepared, case.candidate_plans,"),
 ("R4 T2 certification with a wrong evaluation time", R_TESTS, T2,
  "        evaluation_time=evaluation.evaluation_time,",
  "        evaluation_time=prepared.case.reference_trip.departure_time,"),
 ("R5 T3 duration measured from the reference departure", R_TESTS, T3,
  "        duration = _seconds(trip.return_time - trip.departure_time)",
  "        duration = _seconds(trip.return_time - ref.departure_time)"),
 ("R6 T3 fabricates an exposure result for an unscheduled Delay", R_TESTS, T3,
  '        exposure_contract="PASSED_ALL_PLAUSIBLE_STATES"\n        if trip is not None\n        else "NOT_APPLICABLE_NO_EXPOSURE",',
  '        exposure_contract="PASSED_ALL_PLAUSIBLE_STATES",'),
 ("R7 T3 derived value without provenance", R_TESTS, T3,
  '        record("duration_seconds", D.D02, t_dep, t_ret)\n', ""),
 ("R8 T3 derivation reads the preference text", R_TESTS, T3,
  '    record("advice_kind", D.D03, f"{src}.advice")',
  '    record("advice_kind", D.D03, f"{src}.advice", "case.user_preferences.raw_text")'),
 ("R9 T0 omits the evidence records", R_TESTS, T0, '    _evidence(n, case["evidence"])\n', ""),
 ("R10 T1 alters the raw preference text", R_TESTS, T1,
  "        user_preferences=case.user_preferences,",
  '        user_preferences=case.user_preferences.model_copy(update={"raw_text": case.user_preferences.raw_text.rstrip(".")}),'),
 ("R11 T3 configuration accepts an arbitrary delegation list", R_TESTS, BASE,
  "        if self.delegated_operations != expected:", "        if False:"),
 ("R12 T2 imports a protected module", R_TESTS, T2,
  "from a01.contracts.admissibility import SyntheticContractEvaluator\n",
  "from a01.contracts.admissibility import SyntheticContractEvaluator\nfrom a01.domain.reference import PreferenceInterpretation  # noqa: F401\n"),
 ("E1 evaluator hides false restrictions", E_TESTS, PRES,
  "        false_restrictions=tuple(sorted(reference.effective_admissible_ids - retained)),",
  "        false_restrictions=(),"),
 ("E2 evaluator never reports loss of representability", E_TESTS, PRES,
  '    elif not kept:\n        status = "LOSS_OF_REPRESENTABILITY"\n', ""),
 ("E3 scalar regret for several interpretations", E_TESTS, PRES,
  "    if reference.regret_defined and len(interps) == 1:", "    if interps:"),
 ("E4 leakage validator skips protected vocabulary", E_TESTS, LEAK,
  "        for pattern in PROTECTED_PATTERNS:", "        for pattern in PROTECTED_PATTERNS[:0]:"),
 ("E5 leakage validator ignores removed candidates", E_TESTS, LEAK,
  "        if removed.plan_id in plan_values or mentioned:", "        if False:"),
]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
ok = True
for name, tests, rel, old, new in M:
    path = ROOT / rel
    orig = path.read_bytes(); h0 = sha(path)
    text = orig.decode()
    assert text.count(old) == 1, f"{name}: target not unique/absent"
    path.write_text(text.replace(old, new))
    try:
        r = subprocess.run(["uv", "run", "--locked", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--no-header", *tests],
                           cwd=ROOT, capture_output=True, text=True)
        tail = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip().splitlines()[-1]
        failed = [l.split(" - ")[0].replace("FAILED ", "") for l in r.stdout.splitlines() if l.startswith("FAILED")]
    finally:
        path.write_bytes(orig)
    assert sha(path) == h0, f"{name}: restore failed"
    killed = r.returncode != 0
    ok &= killed
    print(f"{'KILLED ' if killed else 'SURVIVED'} {name}: {tail}")
    for f in failed[:2]:
        print(f"    e.g. {f}")
print(f"{len(M)} mutants")
print("ALL MUTANTS KILLED" if ok else "SOME MUTANTS SURVIVED")
sys.exit(0 if ok else 1)
