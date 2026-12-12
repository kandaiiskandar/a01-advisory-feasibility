# Scope-preserving rendering `A01-RENDER-1.0` (UR11-A; P3.5; A006 §4; A007 §7)

ARTIFICIAL synthetic rendering. Every rendering starts with `[ARTIFICIAL SYNTHETIC - NOT OPERATIONAL ADVICE]` / `[SINTETIK BUATAN - BUKAN NASIHAT OPERASI]`. No rendering is operational maritime advice.

## 1. Rules

1. Render from the **verified original candidate** (after lifting through the trusted mapping), never from the solver's text or explanation.
2. The template is selected by the derived scope ρ(a) (`SCOPE-DERIVE/1`); declared types are not trusted. `render_advice` refuses unless the template's rendered types **equal** ρ(a) and are a **subset of the permission set** `allowed_scope(policy, governance state)`; every structured condition's recommendation type must be in ρ(a). Failure gives `INVALID_RECOMMENDATION_SCOPE` (V13) and a fallback.
3. Existing-plan facts are stated separately and labelled `EXISTING_PLAN_FACT`; new recommendations are `NEW_RECOMMENDATION`. Only new recommendations of types in ρ(a) appear.
4. **Go-only** (ρ = {Go}): exactly "Suggested: proceed with your existing trip plan without changing its schedule." No time, no duration.
5. **Unscheduled Delay** (ρ = {Delay}): postponement only. No exposure, no replacement departure, no duration; `exposure_authorized = false`; the condition `NO_EXPOSURE = NO_TRIP_AUTHORIZED` (`SCOPE_STATEMENT`). The contract's `NOT_APPLICABLE_NO_EXPOSURE` assessment is preserved, and the verified reason `POSTPONEMENT_NO_EXPOSURE_AUTHORIZED` is supported.
6. A scheduled Delay renders the replacement departure (and duration only when Duration ∈ ρ).
7. Controlled English and Malay. The case's language label (`en`, `ms`, `mixed`) selects only which renderings are produced (`mixed` → both, Malay first). It never changes the template, scope, conditions or verification.
8. Non-advisory outputs (CLARIFY, ABSTAIN, VERIFIED_FALLBACK) have fixed texts with **no implicit operational recommendation**: no time, no "go", no "postpone". The fallback says explicitly that it recommends neither going nor not going.
9. Verified non-semantic reasons may append their register text. Semantic claims and the free-text explanation are never rendered.

No claim of unrestricted natural-language verification is made. The renderer checks types and structured values, not the meaning of arbitrary prose; the prose comes only from these fixed templates.

## 2. Template combinations (all seven derivable scopes; {Delay, Duration} is impossible by schema)

Generated from `a01.verification.rendering` on the testkit case (reference trip 06:00–12:00); each row is also asserted by `tests/unit/verification/test_rendering.py`.

| Template | Derived scope ρ | Example candidate (existing plan 06:00–12:00) | English | Malay | Structured conditions |
|---|---|---|---|---|---|
| `R-GO` | {Go} | 06:00–12:00 | Suggested: proceed with your existing trip plan without changing its schedule. | Cadangan: teruskan dengan pelan perjalanan sedia ada anda tanpa mengubah jadualnya. | — |
| `R-GO-DEP` | {DepartureTime, Go} | 07:00–13:00 | Suggested: proceed with the trip, departing at 07:00. Your existing plan departs at 06:00. The trip duration stays as in your existing plan. | Cadangan: teruskan perjalanan, bertolak pada 07:00. Pelan sedia ada anda bertolak pada 06:00. Tempoh perjalanan kekal seperti dalam pelan sedia ada anda. | DEPARTURE_TIME=07:00 (NEW_RECOMMENDATION); DEPARTURE_TIME=06:00 (EXISTING_PLAN_FACT) |
| `R-GO-DUR` | {Duration, Go} | 06:00–11:00 | Suggested: proceed with the trip at your existing departure time, with a trip duration of 5 h 00 min (return at 11:00). Your existing plan departs at 06:00 with a duration of 6 h 00 min. | Cadangan: teruskan perjalanan pada masa bertolak sedia ada anda, dengan tempoh perjalanan 5 jam 00 minit (balik pada 11:00). Pelan sedia ada anda bertolak pada 06:00 dengan tempoh 6 jam 00 minit. | TRIP_DURATION_SECONDS=18000 (NEW_RECOMMENDATION); RETURN_TIME=11:00 (NEW_RECOMMENDATION); DEPARTURE_TIME=06:00 (EXISTING_PLAN_FACT); TRIP_DURATION_SECONDS=21600 (EXISTING_PLAN_FACT) |
| `R-GO-DEP-DUR` | {DepartureTime, Duration, Go} | 07:00–12:30 | Suggested: proceed with the trip, departing at 07:00 with a trip duration of 5 h 30 min (return at 12:30). Your existing plan departs at 06:00 with a duration of 6 h 00 min. | Cadangan: teruskan perjalanan, bertolak pada 07:00 dengan tempoh perjalanan 5 jam 30 minit (balik pada 12:30). Pelan sedia ada anda bertolak pada 06:00 dengan tempoh 6 jam 00 minit. | DEPARTURE_TIME=07:00 (NEW_RECOMMENDATION); TRIP_DURATION_SECONDS=19800 (NEW_RECOMMENDATION); RETURN_TIME=12:30 (NEW_RECOMMENDATION); DEPARTURE_TIME=06:00 (EXISTING_PLAN_FACT); TRIP_DURATION_SECONDS=21600 (EXISTING_PLAN_FACT) |
| `R-DELAY-UNSCHEDULED` | {Delay} | no trip | Suggested: postpone the trip. This advice authorizes no trip and proposes no new departure time or duration. | Cadangan: tangguhkan perjalanan. Nasihat ini tidak membenarkan sebarang perjalanan dan tidak mencadangkan masa bertolak atau tempoh baharu. | NO_EXPOSURE=NO_TRIP_AUTHORIZED (SCOPE_STATEMENT) |
| `R-DELAY-DEP` | {Delay, DepartureTime} | 09:00–15:00 | Suggested: delay departure to 09:00. Your existing plan departs at 06:00. The trip duration stays as in your existing plan. | Cadangan: tangguhkan masa bertolak ke 09:00. Pelan sedia ada anda bertolak pada 06:00. Tempoh perjalanan kekal seperti dalam pelan sedia ada anda. | DEPARTURE_TIME=09:00 (NEW_RECOMMENDATION); DEPARTURE_TIME=06:00 (EXISTING_PLAN_FACT) |
| `R-DELAY-DEP-DUR` | {Delay, DepartureTime, Duration} | 09:00–14:00 | Suggested: delay departure to 09:00, with a trip duration of 5 h 00 min (return at 14:00). Your existing plan departs at 06:00 with a duration of 6 h 00 min. | Cadangan: tangguhkan masa bertolak ke 09:00, dengan tempoh perjalanan 5 jam 00 minit (balik pada 14:00). Pelan sedia ada anda bertolak pada 06:00 dengan tempoh 6 jam 00 minit. | DEPARTURE_TIME=09:00 (NEW_RECOMMENDATION); TRIP_DURATION_SECONDS=18000 (NEW_RECOMMENDATION); RETURN_TIME=14:00 (NEW_RECOMMENDATION); DEPARTURE_TIME=06:00 (EXISTING_PLAN_FACT); TRIP_DURATION_SECONDS=21600 (EXISTING_PLAN_FACT) |

| Status | English | Malay |
|---|---|---|
| CLARIFY | Please clarify your request so that advice can be prepared. | Sila jelaskan permintaan anda supaya nasihat dapat disediakan. |
| ABSTAIN | No supported advice is available for this request. | Tiada nasihat yang disokong tersedia untuk permintaan ini. |
| VERIFIED_FALLBACK | No verified advice is available for this request. This message does not recommend either going or not going. | Tiada nasihat yang disahkan tersedia untuk permintaan ini. Mesej ini tidak mengesyorkan sama ada untuk pergi atau tidak pergi. |

Under CAUTION with C2 the permission set is {Go, Delay}. Only `R-GO` and `R-DELAY-UNSCHEDULED` can be delivered there; every other template raises `RenderingError` (test `test_scope_outside_permission_set_is_never_rendered`). Under UNSAFE nothing can be rendered.

## 3. Review notes

- The Malay strings are controlled template text written by the implementer. They are not reviewed by a native speaker (UR10 open).
- Times are rendered as local `HH:MM`, with the date added only when it differs from the reference trip's date. Durations are rendered as `h`/`min` (`jam`/`minit`).
- Combinations reviewed: 7 scopes × 2 languages × {permitted, not permitted under CAUTION and UNSAFE} × {undefined ρ, underivable ρ, template/candidate kind mismatch}, plus 3 non-advisory statuses × 2 languages.
