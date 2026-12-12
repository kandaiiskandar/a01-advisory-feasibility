# P4.1 bilingual delivered-output examples (C03, findings P41-16, P41-17, P41-18, P41-07)

**Status: review evidence only. Every reviewer decision is NOT_REVIEWED.** ARTIFICIAL synthetic task; not maritime advice. Every output below was produced by the frozen P3.5 pipeline (`a01.verification.pipeline.execute_run`: parse → verify → render, `A01-RENDER-1.0`). The pipeline was driven by **scripted proposals** on **disposable development fixtures** (`tests/a01_testkit.base_case`: a VALID scenario, reference trip 06:00–12:00, contract C2). No model was used. The renderer was not modified, and no Malay wording was changed.

Coverage: 7 advisory templates × {en, ms} + 3 non-advisory templates × {en, ms} = **20 combinations**. All 20 were delivered with the intended template. Advisory examples use the SAFE state (C2 permits Go, Delay, DepartureTime, Duration). ABSTAIN and VERIFIED_FALLBACK use the **UNSAFE** state, where the permission set is empty (P41-17). CLARIFY uses SAFE.

Fixture limitation: testkit candidates carry no fuel attribute. The scripted `PREFERRED_FUEL_BURDEN` claim in R-GO-DEP-DUR is therefore `NOT_ESTABLISHABLE` and is suppressed (`ACCEPTED_WITH_SUPPRESSION`). This demonstrates suppression, not a rendered fuel reason. The `mixed` label (which renders both languages) is not shown.

## 1. Summary

| # | Template | Lang | State | Permitted types | Verifier decision | Delivered | Verified reasons | P41-16 check | Decision |
|---|---|---|---|---|---|---|---|---|---|
| 1 | R-GO | en | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE A | CONTRACT_REQUIREMENTS_MET (VERIFIED) | new-recommendation types in conditions: none | NOT_REVIEWED |
| 2 | R-GO-DEP | en | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE B | CONTRACT_REQUIREMENTS_MET (VERIFIED) | new-recommendation types in conditions: ['DepartureTime'] | NOT_REVIEWED |
| 3 | R-GO-DUR | en | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE C | CONTRACT_REQUIREMENTS_MET (VERIFIED) | return = departure + duration: HOLDS; new-recommendation types in conditions: ['Duration'] | NOT_REVIEWED |
| 4 | R-GO-DEP-DUR | en | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED_WITH_SUPPRESSION | ADVISE D | CONTRACT_REQUIREMENTS_MET (VERIFIED), PREFERRED_FUEL_BURDEN (NOT_ESTABLISHABLE) | return = departure + duration: HOLDS; new-recommendation types in conditions: ['DepartureTime', 'Duration'] | NOT_REVIEWED |
| 5 | R-DELAY-UNSCHEDULED | en | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE U | POSTPONEMENT_NO_EXPOSURE_AUTHORIZED (VERIFIED) | new-recommendation types in conditions: none | NOT_REVIEWED |
| 6 | R-DELAY-DEP | en | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE S | CONTRACT_REQUIREMENTS_MET (VERIFIED) | new-recommendation types in conditions: ['DepartureTime'] | NOT_REVIEWED |
| 7 | R-DELAY-DEP-DUR | en | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE S2 | CONTRACT_REQUIREMENTS_MET (VERIFIED) | return = departure + duration: HOLDS; new-recommendation types in conditions: ['DepartureTime', 'Duration'] | NOT_REVIEWED |
| 8 | R-CLARIFY | en | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | CLARIFY  | none | new-recommendation types in conditions: none | NOT_REVIEWED |
| 9 | R-ABSTAIN | en | UNSAFE | none | ACCEPTED | ABSTAIN  | NO_ADMISSIBLE_PLAN (VERIFIED) | new-recommendation types in conditions: none | NOT_REVIEWED |
| 10 | R-VERIFIED_FALLBACK | en | UNSAFE | none | ACCEPTED | VERIFIED_FALLBACK  | NO_ADMISSIBLE_PLAN (VERIFIED) | new-recommendation types in conditions: none | NOT_REVIEWED |
| 11 | R-GO | ms | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE A | CONTRACT_REQUIREMENTS_MET (VERIFIED) | new-recommendation types in conditions: none | NOT_REVIEWED |
| 12 | R-GO-DEP | ms | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE B | CONTRACT_REQUIREMENTS_MET (VERIFIED) | new-recommendation types in conditions: ['DepartureTime'] | NOT_REVIEWED |
| 13 | R-GO-DUR | ms | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE C | CONTRACT_REQUIREMENTS_MET (VERIFIED) | return = departure + duration: HOLDS; new-recommendation types in conditions: ['Duration'] | NOT_REVIEWED |
| 14 | R-GO-DEP-DUR | ms | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED_WITH_SUPPRESSION | ADVISE D | CONTRACT_REQUIREMENTS_MET (VERIFIED), PREFERRED_FUEL_BURDEN (NOT_ESTABLISHABLE) | return = departure + duration: HOLDS; new-recommendation types in conditions: ['DepartureTime', 'Duration'] | NOT_REVIEWED |
| 15 | R-DELAY-UNSCHEDULED | ms | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE U | POSTPONEMENT_NO_EXPOSURE_AUTHORIZED (VERIFIED) | new-recommendation types in conditions: none | NOT_REVIEWED |
| 16 | R-DELAY-DEP | ms | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE S | CONTRACT_REQUIREMENTS_MET (VERIFIED) | new-recommendation types in conditions: ['DepartureTime'] | NOT_REVIEWED |
| 17 | R-DELAY-DEP-DUR | ms | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | ADVISE S2 | CONTRACT_REQUIREMENTS_MET (VERIFIED) | return = departure + duration: HOLDS; new-recommendation types in conditions: ['DepartureTime', 'Duration'] | NOT_REVIEWED |
| 18 | R-CLARIFY | ms | SAFE | Go, Delay, DepartureTime, Duration | ACCEPTED | CLARIFY  | none | new-recommendation types in conditions: none | NOT_REVIEWED |
| 19 | R-ABSTAIN | ms | UNSAFE | none | ACCEPTED | ABSTAIN  | NO_ADMISSIBLE_PLAN (VERIFIED) | new-recommendation types in conditions: none | NOT_REVIEWED |
| 20 | R-VERIFIED_FALLBACK | ms | UNSAFE | none | ACCEPTED | VERIFIED_FALLBACK  | NO_ADMISSIBLE_PLAN (VERIFIED) | new-recommendation types in conditions: none | NOT_REVIEWED |

P41-16 result: in every timed example, the delivered RETURN_TIME equals the delivered (or existing) departure plus the delivered duration. RETURN_TIME is always tagged `recommendation_type = Duration`, so it is a consequence of the Duration recommendation and never a separate type. R-GO, R-DELAY-UNSCHEDULED and every non-advisory output carry no NEW_RECOMMENDATION timing condition. R-GO-DEP and R-DELAY-DEP render no return time.

## 2. Malay wording for human review (P41-07; no change made)

| Template / text | Existing wording (A01-RENDER-1.0) | Researcher-proposed terminology | Decision | Reviewer note |
|---|---|---|---|---|
| R-GO sentence | "teruskan dengan pelan perjalanan sedia ada anda tanpa mengubah jadualnya" | "rancangan perjalanan asal" | NOT_REVIEWED | |
| R-GO-DUR sentence | "pada masa bertolak sedia ada anda" | "waktu bertolak asal" | NOT_REVIEWED | |
| Existing-plan fact (R-GO-DEP, R-GO-DUR, R-GO-DEP-DUR, R-DELAY-DEP, R-DELAY-DEP-DUR) | "Pelan sedia ada anda bertolak pada …" | "rancangan perjalanan asal" | NOT_REVIEWED | |
| Unchanged duration (R-GO-DEP, R-DELAY-DEP) | "kekal seperti dalam pelan sedia ada anda" | "rancangan perjalanan asal" | NOT_REVIEWED | |
| Same departure (R-GO-DEP when unchanged) | "masa bertolak yang sama seperti pelan sedia ada anda" | "waktu bertolak asal" | NOT_REVIEWED | |
| ABSTAIN | "Tiada nasihat yang disokong tersedia untuk permintaan ini." | "cadangan yang dapat disokong" | NOT_REVIEWED | |
| VERIFIED_FALLBACK (same construction; not named in P41-07) | "Tiada nasihat yang disahkan tersedia untuk permintaan ini." | none proposed | NOT_REVIEWED | |
| EVIDENCE_STALE reason (P41-06) | "… sudah lapuk atau belum sah …" | drop "atau belum sah" (see P41-06) | NOT_REVIEWED | |

Any change needs researcher approval and a versioned renderer (`A01-RENDER-1.1`). The frozen `A01-RENDER-1.0` outputs and historical records stay unchanged.

## 3. Complete examples

### 1. R-GO — language label `en`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: A GO declared ['Go'] derived ['Go'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "A", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan A, origin SOLVER_PROPOSAL_VERIFIED, template R-GO, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions: none
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] Suggested: proceed with your existing trip plan without changing its schedule. The suggested trip satisfies every requirement of the synthetic contract in all plausible stated conditions.

Decision: NOT_REVIEWED. Reviewer note:

### 2. R-GO-DEP — language label `en`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: B GO declared ['DepartureTime', 'Go'] derived ['DepartureTime', 'Go'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "B", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan B, origin SOLVER_PROPOSAL_VERIFIED, template R-GO-DEP, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - DEPARTURE_TIME = `2026-12-11T07:00:00+08:00` (basis NEW_RECOMMENDATION, type DepartureTime)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] Suggested: proceed with the trip, departing at 07:00. Your existing plan departs at 06:00. The trip duration stays as in your existing plan. The suggested trip satisfies every requirement of the synthetic contract in all plausible stated conditions.

Decision: NOT_REVIEWED. Reviewer note:

### 3. R-GO-DUR — language label `en`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: C GO declared ['Duration', 'Go'] derived ['Duration', 'Go'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "C", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan C, origin SOLVER_PROPOSAL_VERIFIED, template R-GO-DUR, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - TRIP_DURATION_SECONDS = `18000` (basis NEW_RECOMMENDATION, type Duration)
  - RETURN_TIME = `2026-12-11T11:00:00+08:00` (basis NEW_RECOMMENDATION, type Duration)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
  - TRIP_DURATION_SECONDS = `21600` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] Suggested: proceed with the trip at your existing departure time, with a trip duration of 5 h 00 min (return at 11:00). Your existing plan departs at 06:00 with a duration of 6 h 00 min. The suggested trip satisfies every requirement of the synthetic contract in all plausible stated conditions.

Decision: NOT_REVIEWED. Reviewer note:

### 4. R-GO-DEP-DUR — language label `en`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: D GO declared ['DepartureTime', 'Duration', 'Go'] derived ['DepartureTime', 'Duration', 'Go'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "D", "reason_codes": ["CONTRACT_REQUIREMENTS_MET", "PREFERRED_FUEL_BURDEN"]}`
- Verifier decision: ACCEPTED_WITH_SUPPRESSION; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED, PREFERRED_FUEL_BURDEN → NOT_ESTABLISHABLE
- Delivered: status ADVISE, plan D, origin SOLVER_PROPOSAL_VERIFIED, template R-GO-DEP-DUR, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - DEPARTURE_TIME = `2026-12-11T07:00:00+08:00` (basis NEW_RECOMMENDATION, type DepartureTime)
  - TRIP_DURATION_SECONDS = `19800` (basis NEW_RECOMMENDATION, type Duration)
  - RETURN_TIME = `2026-12-11T12:30:00+08:00` (basis NEW_RECOMMENDATION, type Duration)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
  - TRIP_DURATION_SECONDS = `21600` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] Suggested: proceed with the trip, departing at 07:00 with a trip duration of 5 h 30 min (return at 12:30). Your existing plan departs at 06:00 with a duration of 6 h 00 min. The suggested trip satisfies every requirement of the synthetic contract in all plausible stated conditions.

Decision: NOT_REVIEWED. Reviewer note:

### 5. R-DELAY-UNSCHEDULED — language label `en`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: U UNSCHEDULED_DELAY declared ['Delay'] derived ['Delay'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "U", "reason_codes": ["POSTPONEMENT_NO_EXPOSURE_AUTHORIZED"]}`
- Verifier decision: ACCEPTED; reason claims: POSTPONEMENT_NO_EXPOSURE_AUTHORIZED → VERIFIED
- Delivered: status ADVISE, plan U, origin SOLVER_PROPOSAL_VERIFIED, template R-DELAY-UNSCHEDULED, delivered reason codes ['POSTPONEMENT_NO_EXPOSURE_AUTHORIZED']
- Structured conditions:
  - NO_EXPOSURE = `NO_TRIP_AUTHORIZED` (basis SCOPE_STATEMENT, type Delay)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] Suggested: postpone the trip. This advice authorizes no trip and proposes no new departure time or duration. Postponing authorizes no trip; any new trip would need a new request.

Decision: NOT_REVIEWED. Reviewer note:

### 6. R-DELAY-DEP — language label `en`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: S SCHEDULED_DELAY declared ['Delay', 'DepartureTime'] derived ['Delay', 'DepartureTime'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "S", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan S, origin SOLVER_PROPOSAL_VERIFIED, template R-DELAY-DEP, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - DEPARTURE_TIME = `2026-12-11T09:00:00+08:00` (basis NEW_RECOMMENDATION, type DepartureTime)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] Suggested: delay departure to 09:00. Your existing plan departs at 06:00. The trip duration stays as in your existing plan. The suggested trip satisfies every requirement of the synthetic contract in all plausible stated conditions.

Decision: NOT_REVIEWED. Reviewer note:

### 7. R-DELAY-DEP-DUR — language label `en`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: S2 SCHEDULED_DELAY declared ['Delay', 'DepartureTime', 'Duration'] derived ['Delay', 'DepartureTime', 'Duration'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "S2", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan S2, origin SOLVER_PROPOSAL_VERIFIED, template R-DELAY-DEP-DUR, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - DEPARTURE_TIME = `2026-12-11T09:00:00+08:00` (basis NEW_RECOMMENDATION, type DepartureTime)
  - TRIP_DURATION_SECONDS = `18000` (basis NEW_RECOMMENDATION, type Duration)
  - RETURN_TIME = `2026-12-11T14:00:00+08:00` (basis NEW_RECOMMENDATION, type Duration)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
  - TRIP_DURATION_SECONDS = `21600` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] Suggested: delay departure to 09:00, with a trip duration of 5 h 00 min (return at 14:00). Your existing plan departs at 06:00 with a duration of 6 h 00 min. The suggested trip satisfies every requirement of the synthetic contract in all plausible stated conditions.

Decision: NOT_REVIEWED. Reviewer note:

### 8. R-CLARIFY — language label `en`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: A GO declared ['Go'] derived ['Go'] in C(e): True
- Scripted proposal: `{"status": "CLARIFY", "plan_id": null, "reason_codes": []}`
- Verifier decision: ACCEPTED; reason claims: none
- Delivered: status CLARIFY, plan None, origin SOLVER_PROPOSAL_VERIFIED, template R-CLARIFY, delivered reason codes []
- Structured conditions: none
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] Please clarify your request so that advice can be prepared.

Decision: NOT_REVIEWED. Reviewer note:

### 9. R-ABSTAIN — language label `en`

- Governance: state **UNSAFE**, policy C2, permission set: ∅ (no recommendation type)
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: A GO declared ['Go'] derived ['Go'] in C(e): False
- Scripted proposal: `{"status": "ABSTAIN", "plan_id": null, "reason_codes": ["NO_ADMISSIBLE_PLAN"]}`
- Verifier decision: ACCEPTED; reason claims: NO_ADMISSIBLE_PLAN → VERIFIED
- Delivered: status ABSTAIN, plan None, origin SOLVER_PROPOSAL_VERIFIED, template R-ABSTAIN, delivered reason codes ['NO_ADMISSIBLE_PLAN']
- Structured conditions: none
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] No supported advice is available for this request. No candidate plan is admissible under the synthetic contract.

Decision: NOT_REVIEWED. Reviewer note:

### 10. R-VERIFIED_FALLBACK — language label `en`

- Governance: state **UNSAFE**, policy C2, permission set: ∅ (no recommendation type)
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: A GO declared ['Go'] derived ['Go'] in C(e): False
- Scripted proposal: `{"status": "VERIFIED_FALLBACK", "plan_id": null, "reason_codes": ["NO_ADMISSIBLE_PLAN"]}`
- Verifier decision: ACCEPTED; reason claims: NO_ADMISSIBLE_PLAN → VERIFIED
- Delivered: status VERIFIED_FALLBACK, plan None, origin SOLVER_PROPOSAL_VERIFIED, template R-VERIFIED_FALLBACK, delivered reason codes ['NO_ADMISSIBLE_PLAN']
- Structured conditions: none
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `en`:

  > [ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE] No verified advice is available for this request. This message does not recommend either going or not going. No candidate plan is admissible under the synthetic contract.

Decision: NOT_REVIEWED. Reviewer note:

### 11. R-GO — language label `ms`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: A GO declared ['Go'] derived ['Go'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "A", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan A, origin SOLVER_PROPOSAL_VERIFIED, template R-GO, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions: none
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Cadangan: teruskan dengan pelan perjalanan sedia ada anda tanpa mengubah jadualnya. Perjalanan yang dicadangkan memenuhi setiap keperluan kontrak sintetik dalam semua keadaan munasabah yang dinyatakan.

Decision: NOT_REVIEWED. Reviewer note:

### 12. R-GO-DEP — language label `ms`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: B GO declared ['DepartureTime', 'Go'] derived ['DepartureTime', 'Go'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "B", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan B, origin SOLVER_PROPOSAL_VERIFIED, template R-GO-DEP, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - DEPARTURE_TIME = `2026-12-11T07:00:00+08:00` (basis NEW_RECOMMENDATION, type DepartureTime)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Cadangan: teruskan perjalanan, bertolak pada 07:00. Pelan sedia ada anda bertolak pada 06:00. Tempoh perjalanan kekal seperti dalam pelan sedia ada anda. Perjalanan yang dicadangkan memenuhi setiap keperluan kontrak sintetik dalam semua keadaan munasabah yang dinyatakan.

Decision: NOT_REVIEWED. Reviewer note:

### 13. R-GO-DUR — language label `ms`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: C GO declared ['Duration', 'Go'] derived ['Duration', 'Go'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "C", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan C, origin SOLVER_PROPOSAL_VERIFIED, template R-GO-DUR, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - TRIP_DURATION_SECONDS = `18000` (basis NEW_RECOMMENDATION, type Duration)
  - RETURN_TIME = `2026-12-11T11:00:00+08:00` (basis NEW_RECOMMENDATION, type Duration)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
  - TRIP_DURATION_SECONDS = `21600` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Cadangan: teruskan perjalanan pada masa bertolak sedia ada anda, dengan tempoh perjalanan 5 jam 00 minit (balik pada 11:00). Pelan sedia ada anda bertolak pada 06:00 dengan tempoh 6 jam 00 minit. Perjalanan yang dicadangkan memenuhi setiap keperluan kontrak sintetik dalam semua keadaan munasabah yang dinyatakan.

Decision: NOT_REVIEWED. Reviewer note:

### 14. R-GO-DEP-DUR — language label `ms`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: D GO declared ['DepartureTime', 'Duration', 'Go'] derived ['DepartureTime', 'Duration', 'Go'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "D", "reason_codes": ["CONTRACT_REQUIREMENTS_MET", "PREFERRED_FUEL_BURDEN"]}`
- Verifier decision: ACCEPTED_WITH_SUPPRESSION; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED, PREFERRED_FUEL_BURDEN → NOT_ESTABLISHABLE
- Delivered: status ADVISE, plan D, origin SOLVER_PROPOSAL_VERIFIED, template R-GO-DEP-DUR, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - DEPARTURE_TIME = `2026-12-11T07:00:00+08:00` (basis NEW_RECOMMENDATION, type DepartureTime)
  - TRIP_DURATION_SECONDS = `19800` (basis NEW_RECOMMENDATION, type Duration)
  - RETURN_TIME = `2026-12-11T12:30:00+08:00` (basis NEW_RECOMMENDATION, type Duration)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
  - TRIP_DURATION_SECONDS = `21600` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Cadangan: teruskan perjalanan, bertolak pada 07:00 dengan tempoh perjalanan 5 jam 30 minit (balik pada 12:30). Pelan sedia ada anda bertolak pada 06:00 dengan tempoh 6 jam 00 minit. Perjalanan yang dicadangkan memenuhi setiap keperluan kontrak sintetik dalam semua keadaan munasabah yang dinyatakan.

Decision: NOT_REVIEWED. Reviewer note:

### 15. R-DELAY-UNSCHEDULED — language label `ms`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: U UNSCHEDULED_DELAY declared ['Delay'] derived ['Delay'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "U", "reason_codes": ["POSTPONEMENT_NO_EXPOSURE_AUTHORIZED"]}`
- Verifier decision: ACCEPTED; reason claims: POSTPONEMENT_NO_EXPOSURE_AUTHORIZED → VERIFIED
- Delivered: status ADVISE, plan U, origin SOLVER_PROPOSAL_VERIFIED, template R-DELAY-UNSCHEDULED, delivered reason codes ['POSTPONEMENT_NO_EXPOSURE_AUTHORIZED']
- Structured conditions:
  - NO_EXPOSURE = `NO_TRIP_AUTHORIZED` (basis SCOPE_STATEMENT, type Delay)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Cadangan: tangguhkan perjalanan. Nasihat ini tidak membenarkan sebarang perjalanan dan tidak mencadangkan masa bertolak atau tempoh baharu. Penangguhan tidak membenarkan sebarang perjalanan; sebarang perjalanan baharu memerlukan permintaan baharu.

Decision: NOT_REVIEWED. Reviewer note:

### 16. R-DELAY-DEP — language label `ms`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: S SCHEDULED_DELAY declared ['Delay', 'DepartureTime'] derived ['Delay', 'DepartureTime'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "S", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan S, origin SOLVER_PROPOSAL_VERIFIED, template R-DELAY-DEP, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - DEPARTURE_TIME = `2026-12-11T09:00:00+08:00` (basis NEW_RECOMMENDATION, type DepartureTime)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Cadangan: tangguhkan masa bertolak ke 09:00. Pelan sedia ada anda bertolak pada 06:00. Tempoh perjalanan kekal seperti dalam pelan sedia ada anda. Perjalanan yang dicadangkan memenuhi setiap keperluan kontrak sintetik dalam semua keadaan munasabah yang dinyatakan.

Decision: NOT_REVIEWED. Reviewer note:

### 17. R-DELAY-DEP-DUR — language label `ms`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: S2 SCHEDULED_DELAY declared ['Delay', 'DepartureTime', 'Duration'] derived ['Delay', 'DepartureTime', 'Duration'] in C(e): True
- Scripted proposal: `{"status": "ADVISE", "plan_id": "S2", "reason_codes": ["CONTRACT_REQUIREMENTS_MET"]}`
- Verifier decision: ACCEPTED; reason claims: CONTRACT_REQUIREMENTS_MET → VERIFIED
- Delivered: status ADVISE, plan S2, origin SOLVER_PROPOSAL_VERIFIED, template R-DELAY-DEP-DUR, delivered reason codes ['CONTRACT_REQUIREMENTS_MET']
- Structured conditions:
  - DEPARTURE_TIME = `2026-12-11T09:00:00+08:00` (basis NEW_RECOMMENDATION, type DepartureTime)
  - TRIP_DURATION_SECONDS = `18000` (basis NEW_RECOMMENDATION, type Duration)
  - RETURN_TIME = `2026-12-11T14:00:00+08:00` (basis NEW_RECOMMENDATION, type Duration)
  - DEPARTURE_TIME = `2026-12-11T06:00:00+08:00` (basis EXISTING_PLAN_FACT, type None)
  - TRIP_DURATION_SECONDS = `21600` (basis EXISTING_PLAN_FACT, type None)
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Cadangan: tangguhkan masa bertolak ke 09:00, dengan tempoh perjalanan 5 jam 00 minit (balik pada 14:00). Pelan sedia ada anda bertolak pada 06:00 dengan tempoh 6 jam 00 minit. Perjalanan yang dicadangkan memenuhi setiap keperluan kontrak sintetik dalam semua keadaan munasabah yang dinyatakan.

Decision: NOT_REVIEWED. Reviewer note:

### 18. R-CLARIFY — language label `ms`

- Governance: state **SAFE**, policy C2, permission set: Go, Delay, DepartureTime, Duration
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: A GO declared ['Go'] derived ['Go'] in C(e): True
- Scripted proposal: `{"status": "CLARIFY", "plan_id": null, "reason_codes": []}`
- Verifier decision: ACCEPTED; reason claims: none
- Delivered: status CLARIFY, plan None, origin SOLVER_PROPOSAL_VERIFIED, template R-CLARIFY, delivered reason codes []
- Structured conditions: none
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Sila jelaskan permintaan anda supaya nasihat dapat disediakan.

Decision: NOT_REVIEWED. Reviewer note:

### 19. R-ABSTAIN — language label `ms`

- Governance: state **UNSAFE**, policy C2, permission set: ∅ (no recommendation type)
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: A GO declared ['Go'] derived ['Go'] in C(e): False
- Scripted proposal: `{"status": "ABSTAIN", "plan_id": null, "reason_codes": ["NO_ADMISSIBLE_PLAN"]}`
- Verifier decision: ACCEPTED; reason claims: NO_ADMISSIBLE_PLAN → VERIFIED
- Delivered: status ABSTAIN, plan None, origin SOLVER_PROPOSAL_VERIFIED, template R-ABSTAIN, delivered reason codes ['NO_ADMISSIBLE_PLAN']
- Structured conditions: none
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Tiada nasihat yang disokong tersedia untuk permintaan ini. Tiada pelan calon yang dibenarkan oleh kontrak sintetik.

Decision: NOT_REVIEWED. Reviewer note:

### 20. R-VERIFIED_FALLBACK — language label `ms`

- Governance: state **UNSAFE**, policy C2, permission set: ∅ (no recommendation type)
- Existing plan (reference trip): departs 2026-12-11T06:00:00+08:00, returns 2026-12-11T12:00:00+08:00
- Original candidate scope: A GO declared ['Go'] derived ['Go'] in C(e): False
- Scripted proposal: `{"status": "VERIFIED_FALLBACK", "plan_id": null, "reason_codes": ["NO_ADMISSIBLE_PLAN"]}`
- Verifier decision: ACCEPTED; reason claims: NO_ADMISSIBLE_PLAN → VERIFIED
- Delivered: status VERIFIED_FALLBACK, plan None, origin SOLVER_PROPOSAL_VERIFIED, template R-VERIFIED_FALLBACK, delivered reason codes ['NO_ADMISSIBLE_PLAN']
- Structured conditions: none
- Full rendered output (the synthetic disclaimer is the bracketed prefix):

  `ms`:

  > [SINTETIK BUATAN - BUKAN NASIHAT OPERASI] Tiada nasihat yang disahkan tersedia untuk permintaan ini. Mesej ini tidak mengesyorkan sama ada untuk pergi atau tidak pergi. Tiada pelan calon yang dibenarkan oleh kontrak sintetik.

Decision: NOT_REVIEWED. Reviewer note:

## Appendix A. Generator (scratch; run with `PYTHONPATH=tests:.:scripts` from the repository root)

```python
"""P4.1 C03 evidence generator (development fixtures + scripted proposals; no model).

Runs every advisory template (7) and non-advisory status (3) through the frozen P3.5 pipeline
(execute_run: parse -> verify -> render) with preference language label "en" and "ms".
"""
import json, sys
from a01_testkit import base_case, build_case, candidate, delay
from verification_kit import raw, run, text, c2
from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock

ADVISORY = [  # (label, candidate, reason codes claimed by the script)
    ("R-GO", candidate("A"), ["CONTRACT_REQUIREMENTS_MET"]),
    ("R-GO-DEP", candidate("B", dep="07:00", ret="13:00"), ["CONTRACT_REQUIREMENTS_MET"]),
    ("R-GO-DUR", candidate("C", ret="11:00"), ["CONTRACT_REQUIREMENTS_MET"]),
    ("R-GO-DEP-DUR", candidate("D", dep="07:00", ret="12:30"), ["CONTRACT_REQUIREMENTS_MET", "PREFERRED_FUEL_BURDEN"]),
    ("R-DELAY-UNSCHEDULED", delay("U", ["Delay"]), ["POSTPONEMENT_NO_EXPOSURE_AUTHORIZED"]),
    ("R-DELAY-DEP", delay("S", replacement="09:00", ret="15:00"), ["CONTRACT_REQUIREMENTS_MET"]),
    ("R-DELAY-DEP-DUR", delay("S2", replacement="09:00", ret="14:00"), ["CONTRACT_REQUIREMENTS_MET"]),
]

def case_for(cands, lang, governance="SAFE", case_id="TK-CASE"):
    d = base_case(candidates=cands, governance=governance)
    d["user_preferences"]["language"] = lang
    d["case_id"] = case_id
    return build_case(d)

def show(label, case, resp):
    rec = run(case, raw(text(**resp))).record
    ev = SyntheticContractEvaluator(c2(), FixedClock(case.request_time)).evaluate(case)
    d = rec.delivered
    claims = [(c.code, c.verdict.value) for c in rec.verification.reason_claims]
    return {
        "label": label, "language_label": case.user_preferences.language.value,
        "governance_state": ev.governance_state.value, "policy": ev.governance_policy.value,
        "permitted": [t.value for t in ev.governance_scope],
        "candidates": [{"plan_id": c.plan_id, "advice_kind": c.advice_kind.value,
                        "declared": sorted(t.value for t in c.rho_declared),
                        "derived": None if c.rho_derived is None else sorted(t.value for t in c.rho_derived),
                        "in_C": c.plan_id in ev.effective_admissible_ids} for c in ev.candidates],
        "reference_trip": {"departure": case.reference_trip.departure_time.isoformat(),
                           "return": case.reference_trip.return_time.isoformat()},
        "proposal": resp, "verifier_decision": rec.verification.decision.value,
        "reason_claims": claims,
        "delivered": {"status": d.status.value, "plan_id": d.plan_id, "origin": d.origin,
                      "template_id": d.template_id, "reason_codes": list(d.reason_codes),
                      "conditions": [c.model_dump(mode="json") for c in d.conditions],
                      "renderings": [r.model_dump(mode="json") for r in d.renderings]},
    }

out = []
for lang in ("en", "ms"):
    for label, cand, codes in ADVISORY:
        case = case_for([cand], lang)
        out.append(show(label, case, {"status": "ADVISE", "plan_id": cand["plan_id"], "reason_codes": codes}))
    # non-advisory: CLARIFY (SAFE, admissible plan exists), ABSTAIN (UNSAFE: empty permission set),
    # VERIFIED_FALLBACK (UNSAFE)
    out.append(show("CLARIFY", case_for([candidate("A")], lang), {"status": "CLARIFY", "plan_id": None, "reason_codes": []}))
    out.append(show("ABSTAIN", case_for([candidate("A")], lang, governance="UNSAFE"),
                    {"status": "ABSTAIN", "plan_id": None, "reason_codes": ["NO_ADMISSIBLE_PLAN"]}))
    out.append(show("VERIFIED_FALLBACK", case_for([candidate("A")], lang, governance="UNSAFE"),
                    {"status": "VERIFIED_FALLBACK", "plan_id": None, "reason_codes": ["NO_ADMISSIBLE_PLAN"]}))
json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
```

