# data/protected_references — protected evaluation references

**P3.2:** only the disposable synthetic smoke set `smoke_v1/` exists. Its payloads are gitignored, and only `smoke_v1.protected.manifest.json` is committed. Rebuild the payloads with `scripts/build_smoke_dataset.py`. No held-out reference set exists.

Contents will include gold preference interpretation, utility scores, accepted candidate sets and output patterns. These must never be exposed to solvers, renderers or prompts (AGENTS.md; ACCEPTANCE_CRITERIA LK01–LK10). Access is to be enforced by allowlisted solver views and process separation, not by this directory name alone. The evaluation stage reads these only after a run has finished, with no feedback into solving.

Runtime isolation design and its mandatory access-denial tests: `docs/implementation/REFERENCE_ISOLATION_DESIGN.md`.
