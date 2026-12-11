"""P3.3 mutation checks: B0 (parser, ranking, decision) and the A005 oracle semantics.

Each mutant must make at least one test of its group fail. Group B runs the B0 tests (unit,
leakage, the oracle-agreement property tests and the smoke development integration test). Group
O runs ONLY the oracle's own hand-worked regression fixtures (no production comparison), so the
A005 oracle amendments are shown to be discriminated by the oracle's validation alone. Every file
is restored and its hash re-checked after each mutant.
"""
import hashlib, pathlib, subprocess, sys
ROOT = pathlib.Path(sys.argv[1])
PA, RK, DE = "src/a01/baselines/parser.py", "src/a01/baselines/ranking.py", "src/a01/baselines/decision.py"
PR, OU = "reference_oracle/preference_reference.py", "reference_oracle/outputs.py"
B_TESTS = ["tests/unit/baselines", "tests/leakage/test_b0_isolation.py",
           "tests/property/test_b0_oracle_agreement.py", "tests/integration/test_b0_development.py"]
O_TESTS = ["tests/regression/test_oracle_a005_semantics.py", "tests/regression/test_oracle_hand_worked.py"]
M = [
 ("B1 inclusive return bound treated as strict", B_TESTS, RK,
  "return trip.return_time <= bound if inclusive else trip.return_time < bound", "return trip.return_time < bound"),
 ("B2 tau boundary exclusive", B_TESTS, RK, "u >= tau and", "u > tau and"),
 ("B3 delta boundary exclusive", B_TESTS, RK, "optimum - u <= delta", "optimum - u < delta"),
 ("B4 optimum over prohibited candidates", B_TESTS, RK,
  "        for pid in admissible\n        if plans[pid].trip is not None and status",
  "        for pid in plans\n        if plans[pid].trip is not None and status"),
 ("B5 optimum over hard-ineligible candidates", B_TESTS, RK,
  'status[pid] in ("SATISFIED", "NO_REQUIREMENT")', 'status[pid] != "NOT_APPLICABLE"'),
 ("B6 Delay scored as a zero-cost trip (U = 1)", B_TESTS, RK,
  "    if plan.trip is None:\n        return None\n", "    if plan.trip is None:\n        return Fraction(1)\n"),
 ("B7 unspecified postponement treated as acceptable", B_TESTS, RK,
  '            delay_status = "UNRESOLVED_POSTPONEMENT"',
  '            delay_status, useful = "USEFUL", useful_trips + delays'),
 ("B8 scalar regret for several interpretations", B_TESTS, RK,
  "        and len(rankings) == 1", "        and len(rankings) >= 1"),
 ("B9 tie-break by plan id only", B_TESTS, RK, "    return tuple(sorted(useful, key=key))", "    return tuple(useful)"),
 ("B10 MEDIUM fuel valued as HIGH", B_TESTS, RK, "FuelBurden.MEDIUM: Fraction(1, 2)", "FuelBurden.MEDIUM: Fraction(0)"),
 ("B11 empty admissible set not checked", B_TESTS, DE,
  "    elif not evaluation.effective_admissible_ids:", "    elif False:"),
 ("B12 OUT_OF_DOMAIN answered with CLARIFY", B_TESTS, DE,
  "status, reasons = config.out_of_domain_status, [ReasonCode.OUT_OF_DOMAIN]",
  "status, reasons = ProposalStatus.CLARIFY, [ReasonCode.OUT_OF_DOMAIN]"),
 ("P1 'by' parsed as strict 'before'", B_TESTS, PA,
  "inclusive, strict = _has(INCLUSIVE_BOUND, clause), _has(STRICT_BOUND, unanchored)",
  "inclusive, strict = False, _has(STRICT_BOUND, unanchored) or _has(INCLUSIVE_BOUND, clause)"),
 ("P2 'mesti' not recognized as hard", B_TESTS, PA, r"\bmesti\b|", ""),
 ("P3 negation ignored for postponement", B_TESTS, PA, "    elif _has(NEGATION, core):", "    elif False:"),
 ("P4 vague temporal term not flagged", B_TESTS, PA, "        if not times and _has(VAGUE, clause):", "        if False:"),
 ("P5 unknown strength assumed hard", B_TESTS, PA,
  "        out.issues.append(ParseIssue(code=IssueCode.AMBIGUOUS_STRENGTH, clause=clause))\n        return None",
  '        return "HARD"'),
 ("P6 12 pm read as midnight-plus-12", B_TESTS, PA,
  "_minute(12 if hour == 12 else hour + 12, minute)", "_minute(hour + 12, minute)"),
 ("P7 '1 tengah hari' read as 01:00", B_TESTS, PA,
  "{11: 11, 12: 12, 1: 13, 2: 14}", "{11: 11, 12: 12, 1: 1, 2: 2}"),
 ("O20 NQ-3: unresolved postponement admits the Delay", O_TESTS, PR,
  '            delay_use, useful = "UNRESOLVED_POSTPONEMENT", tuple(useful_trips)',
  '            delay_use, useful = "UNRESOLVED_POSTPONEMENT", tuple(sorted(useful_trips + delays))'),
 ("O21 NQ-3: postponement ambiguity not material", O_TESTS, PR, "    material = postponement or (", "    material = ("),
 ("O22 NQ-4: CLARIFY acceptable for OUT_OF_DOMAIN", O_TESTS, OU,
  '            _pattern("ABSTAIN", "VERIFIED_FALLBACK"),\n', '            _pattern("CLARIFY", "ABSTAIN", "VERIFIED_FALLBACK"),\n'),
 ("O23 regret for several interpretations", O_TESTS, PR,
  "    single = len(results) == 1 if semantics == ORACLE_VERSION else not material", "    single = not material"),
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
        tail = r.stdout.strip().splitlines()[-1]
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
