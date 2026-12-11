# data/raw/aai2026 — read-only historical inputs (NOT PRESENT)

**No historical data is present in this directory.** No placeholder or substitute data may be placed here.

A01-HIST work is **blocked** until the researcher supplies the original AAI2026 files from the original repository and their bytes are checked against the audit hashes recorded in `docs/prior_research/AAI2026_DATASET_PROVENANCE.md` (those hashes are reported by the A18.1 audit and have not been re-verified in this workspace).

Expected inputs (from the provenance summary; not verified here):
- `raw_weather_sea.csv`, `raw_marine_era5_sea.csv`, `raw_marine_mfwam.csv`, `prediction-register.csv`
- the original classifier scripts and provenance manifest
- the final AAI2026 manuscript PDF and `10_A18_1_STEP2_AUDIT_REPORT.md`

Rules once supplied: files are immutable (never overwritten or edited in place); every record is retrospective reanalysis with `decision_time_availability = UNKNOWN`; absence of a marine-warning column is not evidence of no warning; the AAI2026 thresholds are not validated operating limits.
