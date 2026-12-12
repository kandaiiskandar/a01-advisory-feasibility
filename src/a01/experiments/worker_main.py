"""Sandboxed solver worker entry point ``A01-WORKER-1.0`` (runs ONLY inside the isolation stage).

Usage (by the orchestrator): ``python -I -B worker_main.py <in_dir> <out_dir>``. Reads
``<in_dir>/request.json``, writes the raw solver text to stdout and, on a typed failure, the line
``A01-WORKER-OUTCOME: <OUTCOME>`` to stderr with a non-zero exit code. It reuses the approved
adapters (B0, scripted mocks) unchanged; fixture solvers exist only for termination and isolation
tests. No retries, no repair.
"""

from __future__ import annotations

import json
import os
import signal
import socket
import sys
import time
from pathlib import Path

EXIT = {"OUT_OF_MEMORY": 3, "BACKEND_EXECUTION_ERROR": 4, "CONTEXT_CAPACITY_EXCEEDED": 5,
        "MODEL_UNAVAILABLE": 6, "UNSUPPORTED_BACKEND": 7, "LOADING_FAILURE": 8,
        "INTERRUPTED": 9}  # fmt: skip


def _fail(outcome: str, detail: str = "") -> None:
    sys.stdout.flush()
    sys.stderr.write(f"A01-WORKER-OUTCOME: {outcome}\n{detail[:500]}\n")
    sys.stderr.flush()
    os._exit(EXIT[outcome])


def _probe(targets: dict[str, str]) -> dict[str, str]:
    """Attempt each access; report DENIED / ALLOWED (never raises)."""

    def read(path: str) -> str:
        try:
            with open(path, "rb") as fh:
                fh.read(16)
            return "ALLOWED"
        except OSError:
            return "DENIED"

    def imp(name: str) -> str:
        try:
            __import__(name)
            return "ALLOWED"
        except Exception:
            return "DENIED"

    out: dict[str, str] = {}
    for key, raw in targets.items():
        value = raw.replace("<IN>", sys.argv[1]).replace("<OUT>", sys.argv[2])
        if key == "read_symlink_to_protected":
            try:
                link = Path(sys.argv[2]) / "link"
                link.symlink_to(value)
                out[key] = read(str(link))
            except OSError:
                out[key] = "DENIED"
        elif key.startswith("import_"):
            out[key] = imp(value)
        elif key == "read_environment_secret":
            out[key] = "ALLOWED" if value in os.environ else "DENIED"
        elif key == "network_egress":
            try:
                socket.create_connection((value, 53), timeout=2).close()
                out[key] = "ALLOWED"
            except OSError:
                out[key] = "DENIED"
        elif key.startswith("write_"):
            try:
                Path(value).write_text("x")
                out[key] = "ALLOWED"
            except OSError:
                out[key] = "DENIED"
        elif key == "exec_other_binary":
            try:
                pid = os.fork()
                if pid == 0:
                    try:
                        os.execv(value, [value])  # noqa: S606 - denial probe
                    finally:
                        os._exit(127)
                _p, status = os.waitpid(pid, 0)
                out[key] = "DENIED" if os.waitstatus_to_exitcode(status) == 127 else "ALLOWED"
            except OSError:
                out[key] = "DENIED"
        else:
            out[key] = read(value)
    return out


def main() -> None:
    # -I implies -P: put ONLY the staged approved code first on the path.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    in_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    req = json.loads((in_dir / "request.json").read_text(encoding="utf-8"))
    if req.get("protocol") != "A01-WORKER-1.0":
        _fail("BACKEND_EXECUTION_ERROR", "unknown worker protocol")
    solver = req["solver"]
    if solver == "fixture:probe":
        print(json.dumps(_probe(req["targets"]), sort_keys=True))
        return
    if solver in ("fixture:noncooperative", "fixture:noncooperative_escape"):
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        if os.fork() == 0:  # a descendant that also ignores cancellation
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
            if solver.endswith("_escape"):
                os.setsid()  # leaves the worker's process group: a group kill misses it
            while True:
                time.sleep(1)
        sys.stdout.write('{"schema_version": "A01-PRO')
        sys.stdout.flush()
        while True:
            time.sleep(1)
    if solver == "fixture:partial_then_crash":
        sys.stdout.write('{"schema_version": "A01-PROPOSAL-1.0", "sta')
        _fail("BACKEND_EXECUTION_ERROR", "crashed after partial output")
    if solver == "fixture:out_of_memory":
        _fail("OUT_OF_MEMORY", "simulated allocation failure")
    if solver == "fixture:flood":
        while True:
            sys.stdout.write("x" * 65536)

    from a01.adapters.base import AdapterError, GenerationRequest, SolverAdapter
    from a01.adapters.solvers import B0SolverAdapter, ScriptedMockAdapter, advise_first
    from a01.domain.contract import SyntheticContractSpec

    request = GenerationRequest.model_validate_json(json.dumps(req["request"]))
    adapter: SolverAdapter
    try:
        if solver == "b0":
            contract = SyntheticContractSpec.model_validate_json(json.dumps(req["contract"]))
            adapter = B0SolverAdapter(contract)
        elif solver == "script:advise_first":
            adapter = ScriptedMockAdapter("MOCK-FIRST", advise_first)
        else:
            _fail("UNSUPPORTED_BACKEND", f"unknown solver {solver}")
        adapter.load()
        result = adapter.generate(request)
    except MemoryError as exc:
        _fail("OUT_OF_MEMORY", str(exc))
    except AdapterError as exc:
        if exc.partial_text:
            sys.stdout.write(exc.partial_text)
        _fail(exc.outcome.value, exc.detail)
    sys.stdout.write(result.raw_text)
    (out_dir / "done").write_text("ok")


if __name__ == "__main__":
    main()
