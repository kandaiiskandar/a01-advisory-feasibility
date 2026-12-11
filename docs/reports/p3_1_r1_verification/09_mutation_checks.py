"""P3.1-R1 mutation sanity checks: each mutation must make at least one test fail."""
import hashlib, pathlib, subprocess, sys
ROOT = pathlib.Path(sys.argv[1])
ADM = "src/a01/contracts/admissibility.py"
SCO = "src/a01/contracts/semantic_scope.py"
M = [
 ("M1 derive rho from the DECLARED types (bypass)", SCO,
  "        rho = frozenset(types)\n", "        rho = cand.recommendation_type_set\n"),
 ("M2 drop the implicit duration rule", SCO,
  "        if advice.recommended_duration_seconds is not None or (\n            trip is not None and trip.duration != ref.duration\n        ):",
  "        if advice.recommended_duration_seconds is not None:"),
 ("M3 drop the implicit departure rule", SCO,
  "        if explicit_departure is not None or (\n            trip is not None and trip.departure_time != ref.departure_time\n        ):",
  "        if explicit_departure is not None:"),
 ("M4 ignore route signature changes", SCO,
  "    if trip.route_signature != ref.route_signature:", "    if False:"),
 ("M5 scheduled Delay need not strictly postpone (> becomes >=)", SCO,
  "not advice.replacement_departure_time > ref.departure_time", "not advice.replacement_departure_time >= ref.departure_time"),
 ("M6 non-exposure branch recorded as exposure PASS", ADM,
  "        elif not contract.supports_unscheduled_delay:\n            reasons.append(Reason.NON_EXPOSURE_ADVICE_NOT_SUPPORTED)",
  "        elif not contract.supports_unscheduled_delay:\n            reasons.append(Reason.NON_EXPOSURE_ADVICE_NOT_SUPPORTED)\n        else:\n            contract_result = PASS"),
 ("M7 unscheduled Delay ignores the contract support flag", ADM,
  "            else evidence_valid and contract.supports_unscheduled_delay\n", "            else evidence_valid\n"),
 ("M8 unscheduled Delay admitted with invalid evidence (E-b)", ADM,
  "            else evidence_valid and contract.supports_unscheduled_delay\n", "            else contract.supports_unscheduled_delay\n"),
 ("M7b As_noexp ignores the contract support flag (authoritative path)", ADM,
  "        and contract.supports_unscheduled_delay\n    )", "    )"),
 ("M7c no NON_EXPOSURE_ADVICE_NOT_SUPPORTED exclusion reason", ADM,
  "            reasons.append(Reason.NON_EXPOSURE_ADVICE_NOT_SUPPORTED)\n", "            pass\n"),
 ("M8b As_noexp computed although evidence is invalid (authoritative path)", ADM,
  "            tuple(a.plan_id for a in assessments if _in_as_noexp(a, contract))\n            if evidence_valid",
  "            tuple(a.plan_id for a in assessments if _in_as_noexp(a, contract))\n            if True"),
 ("M8c unscheduled Delay not blocked by invalid evidence (decision)", ADM,
  "    if not evidence_valid:\n        return CandidateDecision.BLOCKED_BY_EVIDENCE",
  "    if not evidence_valid and contract_result is not None:\n        return CandidateDecision.BLOCKED_BY_EVIDENCE"),
 ("M9 unsupported literal reads the latent state", ADM,
  "    if variable_id not in supported:\n        return UNKNOWN\n", ""),
 ("M10 weak Kleene OR (UNKNOWN dominates)", ADM,
  "    if PASS in (left, right):\n        return PASS\n    if UNKNOWN in (left, right):\n        return UNKNOWN\n",
  "    if UNKNOWN in (left, right):\n        return UNKNOWN\n    if PASS in (left, right):\n        return PASS\n"),
 ("M11 remove the P-05 mandatory-clause guard", ADM,
  "        if not any(isinstance(c, ConjunctiveRequirement) for c in applicable):",
  "        if not applicable:"),
 ("M12 scope ignores declaration consistency", ADM,
  "        scope_ok = derivation.declaration_consistent and is_permitted(", "        scope_ok = is_permitted("),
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
        r = subprocess.run(["uv", "run", "--locked", "pytest", "-q", "-p", "no:cacheprovider", "--no-header"],
                           cwd=ROOT, capture_output=True, text=True)
        tail = r.stdout.strip().splitlines()[-1]
        failed = [l.split(" - ")[0].replace("FAILED ", "") for l in r.stdout.splitlines() if l.startswith("FAILED")]
    finally:
        path.write_bytes(orig)
    restored = sha(path) == h0
    killed = r.returncode != 0
    ok &= killed and restored
    print(f"{'KILLED ' if killed else 'SURVIVED'} | {name} | {tail} | restored={restored}")
    for f in failed[:4]: print(f"           e.g. {f}")
sys.exit(0 if ok else 1)
