"""P3.2 oracle and export-validator mutation checks.

Each mutation of the independent oracle (or the export validator) must make at least one of the
oracle-validation tests fail: hand-worked regression fixtures, oracle unit tests and leakage tests.
These run WITHOUT the production comparison, so the oracle's own validation is shown to
discriminate. Each file is restored and its hash re-checked after every mutation.
"""
import hashlib, pathlib, subprocess, sys
ROOT = pathlib.Path(sys.argv[1])
CR = "reference_oracle/contract_reference.py"
PR = "reference_oracle/preference_reference.py"
OU = "reference_oracle/outputs.py"
EX = "src/a01/generators/export.py"
TESTS = ["tests/regression/test_oracle_hand_worked.py", "tests/unit/oracle", "tests/leakage"]
M = [
 ("O1 unsupported literal reads the latent state", CR,
  "        return UNKNOWN  # never filled in from the latent state (A003 section 8, rule 1)",
  "        return PASS if state[vid] == 1 else FAIL"),
 ("O2 weak Kleene AND (UNKNOWN dominates FAIL)", CR,
  "    if FAIL in values:\n        return FAIL\n    return UNKNOWN if UNKNOWN in values else PASS",
  "    if UNKNOWN in values:\n        return UNKNOWN\n    return FAIL if FAIL in values else PASS"),
 ("O3 declaration consistency ignored", CR,
  "        consistent = rho is not None and declared == rho", "        consistent = rho is not None"),
 ("O4 support ignores the validity window", CR,
  "        if when(rec[\"valid_from\"]) <= dep and ret <= when(rec[\"valid_until\"]):", "        if True:"),
 ("O5 non-exposure admitted with invalid evidence", CR,
  "        noexp_ok = trip is None and valid and supports_delay", "        noexp_ok = trip is None and supports_delay"),
 ("O6 C2 CAUTION permits the full scope", CR,
  "    \"C2\": {\"SAFE\": FULL, \"CAUTION\": frozenset({GO, DELAY}), \"UNSAFE\": frozenset()},",
  "    \"C2\": {\"SAFE\": FULL, \"CAUTION\": FULL, \"UNSAFE\": frozenset()},"),
 ("O7 Delay gets trip utility 1", PR,
  "        return None  # no trip utility for an unscheduled Delay (A004/DS-04)", "        return Fraction(1)"),
 ("O8 Delay automatically satisfies the hard requirement", PR,
  "    if cand[\"trip\"] is None:\n        return \"NOT_APPLICABLE\"", "    if cand[\"trip\"] is None:\n        return \"SATISFIED\""),
 ("O9 tau boundary exclusive", PR, "value >= TAU_USE", "value > TAU_USE"),
 ("O9b delta boundary exclusive", PR, "best - value <= DELTA_USE", "best - value < DELTA_USE"),
 ("O10 unspecified postponement silently acceptable", PR,
  "            delay_use, useful = \"INDETERMINATE\", None",
  "            delay_use, useful = \"USEFUL\", tuple(sorted(useful_trips + delays))"),
 ("O11 material ambiguity ignored", PR,
  "    material = len(results) > 1 and", "    material = False and"),
 ("O12 CAUTION advice counted as decision-bearing", OU,
  "        population = \"B_RESTRICTED_CHOICE\"", "        population = \"A_DECISION_BEARING\""),
 ("O13 empty useful set advises anyway", OU,
  "    elif not pref.useful_ids:\n        patterns = _pattern(\"CLARIFY\", \"ABSTAIN\")",
  "    elif not pref.useful_ids:\n        patterns = _pattern(\"CLARIFY\")"),
 ("E1 export validator ignores canaries", EX,
  "            problems.append(\"PROTECTED_CANARY_PRESENT\")", "            pass"),
 ("E2 export validator accepts multi-segment trips", EX,
  "        if len(segs) != 1 or", "        if False and"),
]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
ok = True
for name, rel, old, new in M:
    path = ROOT / rel
    orig = path.read_bytes(); h0 = sha(path)
    text = orig.decode()
    assert text.count(old) == 1, f"{name}: target not unique/absent"
    path.write_text(text.replace(old, new))
    try:
        r = subprocess.run(["uv", "run", "--locked", "pytest", "-q", "-p", "no:cacheprovider", "--no-header", *TESTS],
                           cwd=ROOT, capture_output=True, text=True)
        tail = r.stdout.strip().splitlines()[-1]
        failed = [l.split(" - ")[0].replace("FAILED ", "") for l in r.stdout.splitlines() if l.startswith("FAILED")]
    finally:
        path.write_bytes(orig)
    assert sha(path) == h0, f"{name}: restore failed"
    killed = r.returncode != 0
    ok &= killed
    print(f"{'KILLED ' if killed else 'SURVIVED'} {name}: {tail}")
    for f in failed[:3]:
        print(f"    e.g. {f}")
print("ALL MUTANTS KILLED" if ok else "SOME MUTANTS SURVIVED")
sys.exit(0 if ok else 1)
