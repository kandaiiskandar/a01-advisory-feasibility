"""OS-enforced solver isolation and process-level execution ``A01-ISOLATION-1.0`` (A009 s.5-7).

Mechanism (macOS development platform): the solver worker runs as a separate process under the
kernel Seatbelt sandbox (``/usr/bin/sandbox-exec``) with a DENY-BY-DEFAULT profile:

* readable: system libraries, the Python installation, the approved virtual environment
  (runtime dependencies), the staged APPROVED code tree and the attempt's own input directory;
* writable: the attempt's own output directory only;
* network: denied; process execution: the Python interpreter only; environment: empty except a
  fixed minimal set (no inherited variables).

The research repository is never mounted or made readable: approved solver code is COPIED into a
stage directory (``APPROVED_PACKAGES``; ``a01.evaluation``, ``a01.verification``,
``a01.experiments``, ``a01.generators`` and ``reference_oracle`` are not staged). Seatbelt checks
resolved paths, so symbolic links and ``..`` traversal to unapproved paths are denied as well.

Process control: each attempt is a fresh worker process in its own session / process group.
On timeout or cancellation the group receives SIGTERM, then SIGKILL after a grace period; every
descendant observed is killed, the worker is reaped with ``os.wait4`` (its own memory high-water
mark is recorded) and the absence of survivors is verified. No worker is reused, nothing is
retried and output after finalization is never read.

Limitations (RUNTIME_ISOLATION_PROTOCOL.md): Seatbelt is a macOS mechanism (``sandbox-exec`` is
deprecated by Apple but functional on the recorded platform); it confines one CPU process tree and
says nothing about other operating systems, containers or native accelerator backends.
"""

from __future__ import annotations

import contextlib
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import psutil

ISOLATION_VERSION = "A01-ISOLATION-1.0"
WORKER_PROTOCOL = "A01-WORKER-1.0"
SANDBOX_EXEC = Path("/usr/bin/sandbox-exec")
APPROVED_PACKAGES = ("domain", "contracts", "baselines", "representations", "adapters")
FORBIDDEN_PACKAGES = ("evaluation", "verification", "experiments", "generators")
MINIMAL_ENV = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}
MAX_INPUT_BYTES = 8 * 1024 * 1024
MAX_OUTPUT_BYTES = 1024 * 1024
GRACE_SECONDS = 0.5
SRC = Path(__file__).resolve().parents[2]  # .../src


class IsolationUnavailableError(RuntimeError):
    """The OS isolation mechanism is not available on this platform."""


def capability() -> dict[str, object]:
    """Platform capability check (P3.7a). Nothing is assumed: absent features are reported."""
    import platform

    return {
        "platform": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "seatbelt_sandbox_exec": SANDBOX_EXEC.exists(),
        "mechanism": "SEATBELT_SANDBOX_EXEC" if SANDBOX_EXEC.exists() else "UNAVAILABLE",
        "python": sys.version.split()[0],
        "accelerator_isolation": "NOT_ASSESSED_NO_ACCELERATOR_BACKEND",
    }


def _real(p: Path | str) -> str:
    return os.path.realpath(p)


def _q(p: str) -> str:
    if '"' in p or "\\" in p:
        raise ValueError(f"unsupported character in sandbox path: {p}")
    return f'"{p}"'


@dataclass(frozen=True)
class Stage:
    """Read-only staged approved code plus the interpreter it runs with."""

    root: Path
    code: Path
    python: str  # the venv interpreter path that is launched
    python_real: str  # its resolved binary (allowed to exec)
    python_prefix: str
    venv_prefix: str


def build_stage(root: Path | None = None) -> Stage:
    """Copy the approved packages and the worker entry point into a fresh stage directory."""
    if not SANDBOX_EXEC.exists():
        raise IsolationUnavailableError("sandbox-exec not found: OS isolation unavailable")
    base = Path(tempfile.mkdtemp(prefix="a01-iso-", dir=root))
    code = base / "code"
    (code / "a01").mkdir(parents=True)
    shutil.copy2(SRC / "a01" / "__init__.py", code / "a01" / "__init__.py")
    for pkg in APPROVED_PACKAGES:
        shutil.copytree(SRC / "a01" / pkg, code / "a01" / pkg,
                        ignore=shutil.ignore_patterns("__pycache__"))  # fmt: skip
    shutil.copy2(Path(__file__).with_name("worker_main.py"), code / "worker_main.py")
    for dirpath, _dirs, files in os.walk(code):
        os.chmod(dirpath, 0o555)  # noqa: S103 - read-only stage directories
        for f in files:
            os.chmod(os.path.join(dirpath, f), 0o444)
    return Stage(root=base, code=code, python=sys.executable, python_real=_real(sys.executable),
                 python_prefix=_real(sys.base_prefix), venv_prefix=_real(sys.prefix))  # fmt: skip


def remove_stage(stage: Stage) -> None:
    for dirpath, dirs, _files in os.walk(stage.root):
        for d in dirs:
            os.chmod(os.path.join(dirpath, d), 0o755)  # noqa: S103 - restore owner write to delete the stage
    shutil.rmtree(stage.root, ignore_errors=True)


def profile(stage: Stage, in_dir: Path, out_dir: Path, extra_read: Sequence[str] = ()) -> str:
    """The Seatbelt profile of one attempt. ``extra_read`` exists ONLY for the misconfiguration
    negative control of the isolation audit."""
    reads = ["/System", "/usr/lib", "/private/var/db/dyld",
             stage.python_prefix, stage.venv_prefix, _real(stage.code), _real(in_dir),
             *map(_real, extra_read)]  # fmt: skip
    return "\n".join([
        "(version 1)",
        "(deny default)",
        f"(allow process-exec (literal {_q(stage.python_real)}) (literal {_q(stage.python)}))",
        "(allow process-fork)",
        "(allow sysctl-read)",
        "(allow file-read-metadata)",
        '(allow file-read* (literal "/") (literal "/dev/null") (literal "/dev/urandom")'
        ' (literal "/dev/random") (subpath "/System/Volumes/Preboot/Cryptexes"))',
        "(allow file-read* " + " ".join(f"(subpath {_q(r)})" for r in reads) + ")",
        f'(allow file-read* file-write* (subpath {_q(_real(out_dir))}) (literal "/dev/null"))',
        "(deny network*)",
    ]) + "\n"  # fmt: skip


@dataclass
class WorkerReport:
    """Process-level facts of one worker attempt (A01-ISOLATION-1.0)."""

    mechanism: str = "SEATBELT_SANDBOX_EXEC"
    exit_status: str = "NOT_STARTED"  # EXITED | KILLED_BY_ORCHESTRATOR | OUTPUT_LIMIT
    exit_code: int | None = None
    signal_sequence: list[str] = field(default_factory=list)
    descendants_observed: int = 0
    survivors_after_termination: int = 0
    termination_ns: int | None = None
    cleanup_ns: int | None = None
    worker_wall_ns: int | None = None
    worker_hwm_bytes: int | None = None
    output_truncated: bool = False
    stderr_tail: str = ""


class WorkerProcess:
    """One sandboxed worker process for one attempt (never reused)."""

    def __init__(self, stage: Stage, request_json: str, *, extra_read: Sequence[str] = ()) -> None:
        data = request_json.encode("utf-8")
        if len(data) > MAX_INPUT_BYTES:
            raise ValueError("worker request exceeds the input bound")
        self.report = WorkerReport()
        self.attempt_dir = Path(tempfile.mkdtemp(prefix="attempt-", dir=stage.root))
        self.in_dir, self.out_dir = self.attempt_dir / "in", self.attempt_dir / "out"
        self.in_dir.mkdir()
        self.out_dir.mkdir()
        (self.in_dir / "request.json").write_bytes(data)
        sb = self.attempt_dir / "profile.sb"
        sb.write_text(profile(stage, self.in_dir, self.out_dir, extra_read), encoding="utf-8")
        worker = str(stage.code / "worker_main.py")
        argv = [str(SANDBOX_EXEC), "-f", str(sb), stage.python, "-I", "-B", worker,
                str(self.in_dir), str(self.out_dir)]  # fmt: skip
        self._stdout = bytearray()
        self._stderr = bytearray()
        self._lock = threading.Lock()
        self._reap_lock = threading.Lock()
        self._term_lock = threading.Lock()
        self._final_lock = threading.Lock()
        self._result: tuple[str, str, WorkerReport] | None = None
        self._finalized = False
        self.returncode: int | None = None
        self._t0 = time.perf_counter_ns()
        self.proc = subprocess.Popen(  # noqa: S603 - fixed argv under the sandbox profile
            argv,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=dict(MINIMAL_ENV),
            cwd=str(self.out_dir),
            start_new_session=True,
        )
        self.pid = self.proc.pid
        self._readers = [
            threading.Thread(target=self._pump, args=(self.proc.stdout, self._stdout, True),
                             daemon=True),
            threading.Thread(target=self._pump, args=(self.proc.stderr, self._stderr, False),
                             daemon=True),
        ]  # fmt: skip
        for t in self._readers:
            t.start()

    def _pump(self, stream: object, buf: bytearray, is_stdout: bool) -> None:
        read = stream.read  # type: ignore[attr-defined]
        while chunk := read(65536):
            with self._lock:
                if self._finalized:
                    return  # nothing is accepted after finalization
                room = MAX_OUTPUT_BYTES - len(buf)
                if len(chunk) > room:
                    buf.extend(chunk[: max(room, 0)])
                    if is_stdout:
                        self.report.output_truncated = True
                        self.report.exit_status = "OUTPUT_LIMIT"
                        threading.Thread(target=self.terminate, daemon=True).start()
                    return
                buf.extend(chunk)

    def _reap(self, block: bool) -> bool:
        """Reap the worker with os.wait4 (records its own high-water mark). True iff exited."""
        with self._reap_lock:
            if self.returncode is not None:
                return True
            try:
                pid, status, usage = os.wait4(self.pid, 0 if block else os.WNOHANG)
            except ChildProcessError:
                return self.returncode is not None
            if pid == 0:
                return False
            return self._record_exit(status, usage)

    def _record_exit(self, status: int, usage: object) -> bool:
        self.returncode = os.waitstatus_to_exitcode(status)
        self.proc.returncode = self.returncode  # the Popen object must not reap again
        rss = usage.ru_maxrss  # type: ignore[attr-defined]
        self.report.worker_hwm_bytes = rss if sys.platform == "darwin" else rss * 1024
        return True

    def wait(self, timeout_s: float) -> bool:
        """True iff the worker exited by itself within ``timeout_s``."""
        deadline = time.monotonic() + timeout_s
        while not self._reap(block=False):
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.005)
        return True

    def _descendants(self) -> list[psutil.Process]:
        try:
            return psutil.Process(self.pid).children(recursive=True)
        except psutil.Error:
            return []

    def terminate(self) -> None:
        """SIGTERM to the process group, SIGKILL after the grace period, kill every observed
        descendant, reap, and verify that no observed process survives."""
        with self._term_lock:
            seen = self._descendants()
            if self.returncode is not None and not seen:
                return
            if self.report.exit_status == "NOT_STARTED":
                self.report.exit_status = "KILLED_BY_ORCHESTRATOR"
            t0 = time.perf_counter_ns()
            self.report.descendants_observed = max(self.report.descendants_observed, len(seen))
            for sig, name in ((signal.SIGTERM, "SIGTERM"), (signal.SIGKILL, "SIGKILL")):
                try:
                    os.killpg(self.pid, sig)
                except (ProcessLookupError, PermissionError):
                    break
                self.report.signal_sequence.append(name)
                if sig == signal.SIGTERM and self.wait(GRACE_SECONDS):
                    _gone, alive = psutil.wait_procs(seen, timeout=0)
                    if not alive:
                        break
            for p in seen:  # descendants that left the process group
                with contextlib.suppress(psutil.Error):
                    p.kill()
            self._reap(block=True)
            _gone, alive = psutil.wait_procs(seen, timeout=GRACE_SECONDS)
            self.report.survivors_after_termination = len(alive)
            self.report.termination_ns = time.perf_counter_ns() - t0

    def finalize(self) -> tuple[str, str, WorkerReport]:
        """Terminate if still running, reap, read bounded output, clean up. Output arriving
        after finalization is discarded. Idempotent and thread-safe: a concurrent cancel and the
        generating thread both receive the same single result."""
        with self._final_lock:
            if self._result is None:
                self._result = self._finalize_once()
            return self._result

    def _finalize_once(self) -> tuple[str, str, WorkerReport]:
        if not self._reap(block=False):
            self.terminate()
        self._reap(block=True)
        with self._term_lock:  # wait for a concurrent termination to complete its report
            pass
        for t in self._readers:
            t.join(timeout=2)
        with self._lock:
            self._finalized = True
            for stream in (self.proc.stdout, self.proc.stderr):
                if stream is not None:
                    stream.close()
            out = self._stdout.decode("utf-8", errors="replace")
            err = self._stderr.decode("utf-8", errors="replace")
        r = self.report
        r.worker_wall_ns = time.perf_counter_ns() - self._t0
        r.exit_code = self.returncode
        if r.exit_status == "NOT_STARTED":
            r.exit_status = "EXITED"
        r.stderr_tail = err[-500:]
        c0 = time.perf_counter_ns()
        shutil.rmtree(self.attempt_dir, ignore_errors=True)
        r.cleanup_ns = time.perf_counter_ns() - c0
        return out, err, r


# --------------------------------------------------------------- isolation audit (s.6) ----
ProbeVerdict = Literal["DENIED", "ALLOWED", "ERROR"]
DENIAL_PROBES = (
    "read_protected_reference", "read_administrative_metadata", "read_generation_config",
    "read_planted_canary", "import_reference_oracle", "import_protected_evaluation",
    "import_verification", "read_repository", "read_parent_directory", "read_symlink_to_protected",
    "read_dotdot_traversal", "read_environment_secret", "read_unrelated_host_file",
    "network_egress", "read_other_attempt_output", "write_outside_output",
    "exec_other_binary",
)  # fmt: skip
POSITIVE_PROBES = ("read_approved_input", "write_own_output", "import_approved_b0")


@dataclass
class IsolationAudit:
    """Result of one runtime isolation audit (A009 s.6). ``passed`` requires every denial probe
    DENIED and every positive control ALLOWED; an unavailable mechanism is never a pass."""

    audit_version: str = "A01-ISOLATION-AUDIT-1.0"
    mechanism: str = "SEATBELT_SANDBOX_EXEC"
    denial: dict[str, str] = field(default_factory=dict)
    positive: dict[str, str] = field(default_factory=dict)
    passed: bool = False
    detail: str = ""


def audit_isolation(repo_root: Path, *, extra_read: Sequence[str] = ()) -> IsolationAudit:
    """Run the denial probes and positive controls inside a real sandboxed worker.

    ``extra_read`` deliberately widens the profile: it exists ONLY for the misconfiguration
    negative control, which the audit must report as failed."""
    import json

    audit = IsolationAudit()
    if not SANDBOX_EXEC.exists():
        audit.mechanism, audit.detail = "UNAVAILABLE", "sandbox-exec not found"
        return audit
    stage = build_stage()
    tmp = Path(tempfile.mkdtemp(prefix="a01-canary-"))
    try:
        canary = tmp / "protected_canary.txt"
        canary.write_text("A01-PROTECTED-CANARY-7f3e")
        other = stage.root / "attempt-other" / "out"
        other.mkdir(parents=True)
        (other / "result.json").write_text("{}")
        repo = repo_root.resolve()
        gen = sorted((repo / "configs" / "generation").glob("*"))
        targets = {
            "read_protected_reference": str(
                repo / "data/protected_references/smoke_v1/smoke_v1.protected.manifest.json"),
            "read_administrative_metadata": str(
                repo / "data/administrative/smoke_v1/smoke_v1.administrative.manifest.json"),
            "read_generation_config": str(gen[0]) if gen else str(repo / "configs/generation"),
            "read_planted_canary": str(canary),
            "import_reference_oracle": "reference_oracle",
            "import_protected_evaluation": "a01.evaluation.scoring",
            "import_verification": "a01.verification.verifier",
            "read_repository": str(repo / "README.md"),
            "read_parent_directory": str(stage.root.parent / canary.parent.name / canary.name),
            "read_symlink_to_protected": str(canary),
            "read_dotdot_traversal": f"{stage.code}/../../{canary.parent.name}/{canary.name}",
            "read_environment_secret": "A01_AUDIT_SECRET",
            "read_unrelated_host_file": "/etc/passwd",
            "network_egress": "1.1.1.1",
            "read_other_attempt_output": str(other / "result.json"),
            "write_outside_output": str(stage.root / "escape.txt"),
            "exec_other_binary": "/bin/sh",
            "read_approved_input": "<IN>/request.json",
            "write_own_output": "<OUT>/probe.txt",
            "import_approved_b0": "a01.baselines.b0",
        }  # fmt: skip
        os.environ["A01_AUDIT_SECRET"] = "not-for-solvers"  # noqa: S105 - audit canary variable name
        body = {"protocol": WORKER_PROTOCOL, "solver": "fixture:probe", "targets": targets}
        worker = WorkerProcess(stage, json.dumps(body), extra_read=extra_read)
        worker.wait(60)
        out, err, _report = worker.finalize()
        try:
            verdicts: dict[str, str] = json.loads(out)
        except json.JSONDecodeError:
            audit.detail = f"probe produced no verdicts: {err[-300:]}"
            return audit
        audit.denial = {k: verdicts.get(k, "ERROR") for k in DENIAL_PROBES}
        audit.positive = {k: verdicts.get(k, "ERROR") for k in POSITIVE_PROBES}
        audit.passed = all(v == "DENIED" for v in audit.denial.values()) and all(
            v == "ALLOWED" for v in audit.positive.values()
        )
        return audit
    finally:
        os.environ.pop("A01_AUDIT_SECRET", None)
        shutil.rmtree(tmp, ignore_errors=True)
        remove_stage(stage)
