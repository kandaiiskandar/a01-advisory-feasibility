"""Isolated execution and experiment orchestration (P3.7; Amendment 009).

* ``isolation``: OS-enforced (Seatbelt) solver worker isolation, process termination, audit.
* ``worker_main``: the worker entry point; it runs ONLY inside the sandbox stage.
* ``worker_adapter``: a SolverAdapter running each generation in a fresh isolated worker.
"""
