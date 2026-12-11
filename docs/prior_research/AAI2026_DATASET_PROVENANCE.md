# AAI2026 environmental data — provenance and integrity summary

Source: `10_A18_1_STEP2_AUDIT_REPORT.md`, A18.1 Step 2 Dataset Provenance and Integrity Audit Report, 21 November 2026, §§1–9. Reopened in Project Files; original bytes not materializable. This summarizes that audit, not a new audit or CSV reproduction. Audit tags VERIFIED_FROM_FILE, COMPUTED_FROM_FILE, DOCUMENTED_ONLY, UNKNOWN distinguish evidence. Preserve original record; obtain source audit and raw CSVs locally before HIST work.

| Path in original repository | Role | Rows |
|---|---|---:|
| data/raw_weather_sea.csv | canonical wind, precipitation, WMO | 43848 |
| data/raw_marine_era5_sea.csv | PRIMARY ERA5-Ocean waves | 43848 |
| data/raw_marine_mfwam.csv | RESOLUTION MFWAM waves | 28512 |
| data/raw_weather.csv | superseded land cell | 43848 |
| data/raw_marine.csv | superseded land cell | 43848 |
| data/raw_rainfall.csv | superseded, not canonical precip | 43848 |
| data/raw_tide_marea.csv | unused, no declared timezone/coordinates | 43855 |

Audit computed counts with independent standard-library reader: PRIMARY inner join time 43,848, zero relevant nulls, 9,135 window; RESOLUTION 28,512 minus 11 missing wave_height=28,501 usable; 5,940 window minus 5 missing=5,935. MFWAM missing wave contiguous 2021-10-01 00:00–10:00; wave_period has 35 nulls, not used. PRIMARY Jan 2020–Dec 2024, MFWAM Oct 2021–Dec 2024. Inclusive 05≤hour≤09, five slots/day, not half-open. Audit reports zero duplicates and strict hourly cadence for canonical streams. Timezone-naive stored timestamps; Asia/Kuching +08:00 metadata documented only, no conversion in pipeline. Tide unused and irregular. Original `collect_raw_v2.py` and `historical_replay.py:117–136` lineage, `condition_comparison.py:132–135` precip from sea file, skiprows=3 metadata. Relevant columns wind_speed_10m (kn), wave_height (m), precipitation (mm); do not add wave period without rederivation. Original dependency versions retrospective, not captured runtime.

## Source limitations (audit D-03, D-05–08, D-11–12)
- All retrospective reanalysis: decision_time_availability=UNKNOWN for every record. Not archived forecasts or observed fisher decisions. No marine-warning column; constant least-severe value is assumption, not absence of warning. No provider manifest, request log or published checksum: local byte integrity does not prove provider authenticity. Provider identity documented only.
- Requested point 5.98 N,116.01 E; returned wind cell 5.940246,116.025; ERA5 wave 6.0,116.0; MFWAM wave 5.958336,116.04167. Returned grid cells not exact site. Wind–wave separation 7.20 km PRIMARY vs 2.73 km RESOLUTION, product and co-location change together; no clean resolution-only attribution. No local vessel-experience validation.
- Audit GO WITH CONDITIONS for count reproduction, not new safety claims. No governance percentage reproduction in that step. Use configuration flag rather than arbitrary filename; exclude tide and superseded land data; retain evidence status and provenance. Never overwrite raw data.

## Full local SHA-256 values reported by audit (not reverified here)
```
96850d7547189ffa5ccc02a36cf69987bfae742e54b61597c2ca7d251e84c424  data/raw_weather_sea.csv
6754e2c2ee5586ee864e590f1ccf363bbd8840b364763e01e8c9eb05e5d63888  data/raw_marine_era5_sea.csv
e9f323e086a3e9dddd29129bda6dbbea7590bbdcc9a1500c0460ca18233bf60f  data/raw_marine_mfwam.csv
5574b88ea65168b6ef5e308629f3eb14fb70f8688a592fde279103ea4b37eae6  data/prediction-register.csv
```
HIST ingestion blocked until original data obtained and hash/metadata verified. Do not fabricate substitutes. SYN work can proceed independently under phase authorization.
