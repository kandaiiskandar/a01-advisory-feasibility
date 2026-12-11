# data/administrative — administrative dataset metadata (never solver-visible)

Contents: `CaseAdministration` records (family, profile, template/parent group, leakage component, partition, seed, measured complexity), the generation log with every attempt, and the cell register.

These files are never solver inputs. With the public deterministic generator, the seed and configuration would reproduce the protected references (A004/DS-07).

**P3.2:** only the disposable smoke set `smoke_v1/` exists. Its payloads are gitignored; `smoke_v1.administrative.manifest.json` is committed. Rebuild with `scripts/build_smoke_dataset.py`.
