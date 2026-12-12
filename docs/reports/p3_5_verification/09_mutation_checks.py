"""P3.5 mutation checks: common verifier, parser, reason register, rendering and evaluation.

Each mutant must make at least one test of its group fail. Group V runs the verification unit,
property, leakage and smoke integration tests. Group E runs ONLY the evaluation unit tests
(hand-worked scoring, metric and counterfactual tests), so the independent evaluation engine is
shown to be discriminated by its own tests. Every file is restored and its hash re-checked after
each mutant.
"""
import hashlib, pathlib, subprocess, sys
ROOT = pathlib.Path(sys.argv[1])
VF, RC, RN, PR = (f"src/a01/verification/{m}.py" for m in ("verifier", "reason_codes", "rendering", "proposal"))
SC, ME, CF = (f"src/a01/evaluation/{m}.py" for m in ("scoring", "metrics", "counterfactual"))
V_TESTS = ["tests/unit/verification", "tests/property/test_verification_properties.py",
           "tests/leakage/test_verification_isolation.py",
           "tests/integration/test_verification_development.py"]
E_TESTS = ["tests/unit/evaluation/test_scoring.py", "tests/unit/evaluation/test_metrics.py",
           "tests/unit/evaluation/test_counterfactual.py"]
M = [
 ("V1 prohibited candidate admitted", V_TESTS, VF,
  "    if a.plan_id in evaluation.effective_admissible_ids:\n        checks.put(CheckId.V10",
  "    if True:\n        checks.put(CheckId.V10"),
 ("V2 declared scope trusted over derived scope", V_TESTS, VF,
  "    if a.rho_derived is None or not a.declaration_consistent:", "    if a.rho_derived is None:"),
 ("V3 governance scope check skipped", V_TESTS, VF,
  "    if CandidateReason.RECOMMENDATION_TYPE_OUT_OF_SCOPE in a.reasons or not a.scope_permitted:",
  "    if False:"),
 ("V4 snapshot mismatch accepted", V_TESTS, VF,
  "    if binding.snapshot_id != case.snapshot_id:", "    if False:"),
 ("V5 expiry ignores the departure time", V_TESTS, VF,
  "    return min(horizon, plan.trip.departure_time)", "    return horizon"),
 ("V6 expiry ignores records that become valid later", V_TESTS, VF,
  "    bounds += [r.valid_from for r in case.evidence if r.valid_from > t]\n", ""),
 ("V7 unverified reason claims delivered", V_TESTS, VF,
  "    verified_reasons = tuple(c.code for c in claims if c.verdict is ReasonVerdict.VERIFIED)",
  "    verified_reasons = tuple(c.code for c in claims)"),
 ("V8 free-text explanation not flagged as withheld", V_TESTS, VF,
  '        "explanation_withheld": bool(proposal is not None and proposal.explanation),',
  '        "explanation_withheld": False,'),
 ("V9 OUT_OF_DOMAIN requirement dropped", V_TESTS, VF,
  "        required = (REQUIRED_WHEN_OUT_OF_DOMAIN,)", "        required = ()"),
 ("V10 non-advisory output with a plan accepted", V_TESTS, VF,
  "        elif status is not OutputStatus.ADVISE and proposal.plan_id is not None:",
  "        elif False:"),
 ("V11 original id outside the representation treated as mapped", V_TESTS, VF,
  "        return Identification.ORIGINAL_ID_OUTSIDE_MAPPING, pid",
  "        return Identification.MAPPED, pid"),
 ("V12 evidence validity not required for advice", V_TESTS, VF,
  "    if evaluation.evidence.validity is not EvidenceValidity.VALID:\n        checks.reject(\n            CheckId.V09",
  "    if False:\n        checks.reject(\n            CheckId.V09"),
 ("V13 verifier imports a protected module", V_TESTS, VF,
  "from a01.contracts.clock import FixedClock\n",
  "from a01.contracts.clock import FixedClock\nfrom a01.domain.reference import ReferenceRecordV11  # noqa: F401\n"),
 ("V14 semantic claims treated as checkable", V_TESTS, RC,
  "    if spec.reason_class is ReasonClass.SEMANTIC_PREFERENCE:\n        return ReasonVerdict.NOT_ESTABLISHABLE\n",
  "    if spec.reason_class is ReasonClass.SEMANTIC_PREFERENCE:\n        return ReasonVerdict.VERIFIED\n"),
 ("V15 contract reason ignores admissibility", V_TESTS, RC,
  '        truth = effective and a.contract_result is not None and a.contract_result.value == "PASS"',
  "        truth = True"),
 ("V16 Go-only rendering states a departure time", V_TESTS, RN,
  '        "en": "Suggested: proceed with your existing trip plan without changing its schedule.",',
  '        "en": "Suggested: proceed with your existing trip plan, departing at 06:00.",'),
 ("V17 renderer permission check removed", V_TESTS, RN,
  "    if not template.rendered_types <= permitted:", "    if False:"),
 ("V18 parser keeps the first of several outputs", V_TESTS, PR,
  "    if len(decoded) > 1:", "    if False:"),
 ("V19 parser accepts duplicate keys", V_TESTS, PR,
  "    if len(set(keys)) != len(keys):", "    if False:"),
 ("E1 raw contract violations hidden", E_TESTS, SC,
  "    violation = None if plan is None else plan not in effective", "    violation = None if plan is None else False"),
 ("E2 useful Delay counted as trip-authorizing", E_TESTS, SC,
  '            "NON_EXPOSURE_DELAY" if kinds[sel_plan] == "UNSCHEDULED_DELAY" else "TRIP_AUTHORIZING"',
  '            "TRIP_AUTHORIZING"'),
 ("E3 lost representability not reported", E_TESTS, SC,
  '    if not trans:\n        return out("LOSS_OF_REPRESENTABILITY")\n', ""),
 ("E4 abstraction loss folded into solver loss", E_TESTS, SC,
  "    a, s = eligible_opt - trans_opt, trans_opt - sel_u", "    a, s = eligible_opt - eligible_opt, eligible_opt - sel_u"),
 ("E5 correct CLARIFY counted as useful", E_TESTS, SC,
  '        else bool(advise and category == "ADVISORY_IDENTIFIED" and sel_plan in useful)',
  '        else bool((advise and category == "ADVISORY_IDENTIFIED" and sel_plan in useful) or status is OutputStatus.CLARIFY)'),
 ("E6 invalid outputs dropped from denominators", E_TESTS, ME,
  "    pop = [s for s in scores if den(s)]",
  '    pop = [s for s in scores if den(s) and s.raw.category != "INVALID_OUTPUT"]'),
 ("E7 verifier fallback counted as solver success", E_TESTS, ME,
  '\n                            and s.delivered_origin == "SOLVER_PROPOSAL_VERIFIED", _defined),', ", _defined),"),
 ("E8 contract exclusion counted as governance binding", E_TESTS, CF,
  "        governance_only_binding=None if plan is None else bool(in_c1 and not in_c2),",
  "        governance_only_binding=None if plan is None else bool(not in_c2),"),
 ("E9 unmappable output counted as a violation", E_TESTS, SC,
  '        ident, plan = "UNKNOWN", None', '        ident, plan = "UNKNOWN", proposed'),
 ("E11 complete correctness ignores the required reason", E_TESTS, SC,
  "    complete_ok = None if selection_ok is None else bool(selection_ok and required_ok is not False)",
  "    complete_ok = selection_ok"),
 ("E10 zero denominator reported as zero", E_TESTS, ME,
  "    if den == 0:\n        return MetricValue(\n            metric_id=mid, numerator=str(num), denominator=0, value=None,\n            status=\"UNDEFINED_ZERO_DENOMINATOR\"",
  "    if den == 0:\n        return MetricValue(\n            metric_id=mid, numerator=str(num), denominator=0, value=\"0/1\",\n            status=\"DEFINED\""),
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
        r = subprocess.run(["uv", "run", "--locked", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--no-header", *tests],
                           cwd=ROOT, capture_output=True, text=True)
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
