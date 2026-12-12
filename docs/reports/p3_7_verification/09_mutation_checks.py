"""P3.7 mutation checks: isolation profile, worker termination, artifact integrity, runner,
evaluation boundary and A01-BINDING-1.1.

Each mutant must make at least one test of its own group fail. Groups run only their own tests:
I (isolation and worker process; real sandbox), A (artifacts and LM binding), E (runner and
evaluation boundary). Every file is restored and its hash re-checked after each mutant.
Usage: python 09_mutation_checks.py <repo root>
"""
import hashlib, pathlib, subprocess, sys
import psutil
TIMEOUT = 240  # a hang (e.g. an unkillable worker) is a detected mutant; strays are killed
ROOT = pathlib.Path(sys.argv[1])
ISO, ART, RUN, LMB = (f"src/a01/experiments/{m}.py" for m in
                      ("isolation", "artifacts", "runner", "lm_binding"))
I = ["tests/integration/test_isolated_execution.py"]
A = ["tests/unit/experiments/test_artifacts_and_lm_binding.py"]
E = ["tests/integration/test_experiment_runner.py"]
M = [
 ("I1 network egress allowed", I, ISO, '        "(deny network*)",', '        "(allow network*)",'),
 ("I2 whole stage root readable", I, ISO,
  "_real(stage.code), _real(in_dir),", "_real(stage.root.parent), _real(in_dir),"),
 ("I3 orchestrator environment inherited", I, ISO,
  "            env=dict(MINIMAL_ENV),", "            env=dict(os.environ),"),
 ("I4 any binary executable", I, ISO,
  "        f\"(allow process-exec (literal {_q(stage.python_real)}) (literal {_q(stage.python)}))\",",
  "        \"(allow process-exec)\","),
 ("I5 no forced kill after SIGTERM", I, ISO,
  '((signal.SIGTERM, "SIGTERM"), (signal.SIGKILL, "SIGKILL"))', '((signal.SIGTERM, "SIGTERM"),)'),
 ("I6 descendants not killed individually", I, ISO,
  "                    p.kill()\n", "                    pass\n"),
 ("I7 output limit not enforced", I, ISO,
  '                        self.report.exit_status = "OUTPUT_LIMIT"\n', ""),
 ("A1 worker report outside the artifact hash", A, ART,
  '        "worker_report": worker_report,\n', ""),
 ("A2 measurements outside the artifact hash", A, ART,
  '        "finalized": finalized.model_dump(mode="json"),',
  '        "finalized": finalized.model_dump(mode="json", exclude={"record": {"timing", "resources"}}),'),
 ("A3 repeated attempt without authorization", A, ART,
  "    if identity.attempt_index > 1 and not identity.rerun_authorization:", "    if False:"),
 ("A4 bound object hashes not compared", A, LMB, "            if recorded != actual:", "            if False:"),
 ("A5 mock template accepted for a model", A, LMB,
  '        if p.template_source != "MODEL_TOKENIZER_CHAT_TEMPLATE":', "        if False:"),
 ("A6 artificial manifest approvable", A, LMB,
  "            if not artificial or self.approval is not None:", "            if not artificial:"),
 ("A7 approval registry not consulted", A, LMB,
  ' or binding.approval not in approvals:', ' or binding.approval is None:'),
 ("E1 finalized failures retried on resume", E, RUN, "                    if prior and (auth is None or any(",
  "                    if False and (auth is None or any("),
 ("E2 duplicate attempts accepted", E, RUN,
  "    ids = [a.identity.attempt_id for a in arts]\n    if len(set(ids)) != len(ids):",
  "    ids = [a.identity.attempt_id for a in arts]\n    if False:"),
 ("E3 changed configuration overwrites the run", E, RUN,
  "        if bound.sha256 != config.sha256:", "        if False:"),
 ("E4 failed isolation audit ignored", E, RUN, "        if not isolation_audit.passed:", "        if False:"),
 ("E5 evaluation ignores post-manifest changes", E, RUN,
  '    if _sha(attempts_bytes) != manifest["outputs"]["attempts_sha256"]:', "    if False:"),
 ("E6 reference loaded once per attempt", E, RUN,
  "        if case not in refs:\n            refs[case] = references(case)",
  "        if True:\n            refs[case] = references(case)"),
]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
ok = True
for name, tests, rel, old, new in M:
    path = ROOT / rel
    orig = path.read_bytes(); h0 = sha(path)
    text = orig.decode()
    assert text.count(old) == 1, f"{name}: target not unique/absent ({text.count(old)})"
    path.write_text(text.replace(old, new))
    hung = False
    try:
        r = subprocess.run(["uv", "run", "--locked", "pytest", "-q", "-x", "-p", "no:cacheprovider",
                            "--no-header", *tests], cwd=ROOT, capture_output=True, text=True,
                           timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        hung = True
    finally:
        path.write_bytes(orig)
    assert sha(path) == h0, f"{name}: restore failed"
    if hung:  # kill this run's pytest and sandboxed workers (identified by their command lines)
        for proc in psutil.process_iter(["cmdline"]):
            args = proc.info["cmdline"] or []
            if any(x.endswith("worker_main.py") for x in args) or (
                    any(x.endswith("pytest") for x in args) and tests[0] in args):
                try:
                    proc.kill()
                except psutil.Error:
                    pass
        print(f"KILLED  {name}: test run did not finish within {TIMEOUT} s (hang detected)")
        continue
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
