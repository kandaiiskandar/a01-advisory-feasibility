"""Deterministic S01-S12 synthetic case generator (A004/DS-01..DS-04; D05.2, D05.3). ARTIFICIAL.

``generate_case(family, profile, master_seed, attempt)`` CONSTRUCTS a case meant to show the
family property; the property is NOT certified here. The independent oracle checks it afterwards
(``reference_oracle.family_invariants``), and the build script retries a bounded number of times
and logs every rejected attempt. This module imports only ``a01.domain`` and its sibling generator
modules: never ``a01.contracts`` and never the oracle.

Leakage rules applied here (A004/DS-07):
  * case, snapshot, plan, evidence and reference-trip ids are random hex from the seeded RNG,
    never derived from the family, profile, role or expected answer;
  * candidate order and evidence order are shuffled;
  * role names, family, profile, seed and the protected interpretation never enter the case.

Skeleton (all values artificial, no maritime meaning): request 05:00, horizon 06:00-20:00 at
+08:00 on an artificial date; OA-SYN-1 / V-SYN-1; reference trip departs 06:00 and returns at
12:00, 13:00 or 14:00 on a single abstract area; every exposure-authorizing trip has exactly ONE
continuous exposure segment from departure to return (A004/DS-01); Omega = all 16 assignments.
"""

from __future__ import annotations

import hashlib
import json
import random
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from a01.domain.case import AdvisoryCase
from a01.domain.reference import PreferenceInterpretation
from a01.generators import templates
from a01.generators.profiles import GOVERNANCE, INCOMPATIBLE, PROFILES, Profile

GENERATOR_NAME = "a01-syn-generator"
GENERATOR_VERSION = "1.0.0"
DAY = "2026-12-11"
OFFSET = "+08:00"
AREAS = ("Z-A", "Z-B", "Z-C", "Z-D")
OPTIONAL = ("b2", "b3", "b4")
TRIP_GRID = tuple((d, r) for d in (6, 7, 8, 9) for r in range(d + 3, 21))
DELAY_POSTPONEMENT = {
    ("S08", "K3"): "POSTPONEMENT_ACCEPTABLE",
    ("S10", "K3"): "POSTPONEMENT_NOT_PREFERRED",
    ("S11", "K3"): "POSTPONEMENT_ACCEPTABLE",
    ("S12", "K3"): "POSTPONEMENT_ACCEPTABLE",
}
Json = dict[str, Any]


class GenerationInfeasibleError(ValueError):
    """The random draw cannot realize the construction; the attempt is rejected and logged."""


def ts(hour: int, minute: int = 0) -> str:
    return f"{DAY}T{hour:02d}:{minute:02d}:00{OFFSET}"


def cell_seed(master_seed: int, family: str, profile: str, attempt: int) -> int:
    key = f"{GENERATOR_NAME}/{GENERATOR_VERSION}|{master_seed}|{family}|{profile}|{attempt}"
    return int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:16], 16)


def _hex(rng: random.Random, digits: int) -> str:
    return f"{rng.getrandbits(4 * digits):0{digits}x}"


@dataclass(frozen=True)
class Prefs:
    hard: tuple[int, bool] | None
    ambiguous: tuple[int, int] | None
    soft_return: int | None
    soft_depart: int | None
    postponement: str
    override: bool

    @property
    def time_soft(self) -> bool:
        return self.soft_return is not None or self.soft_depart is not None


@dataclass(frozen=True)
class Role:
    """Generator-internal construction intent. Never exported to any artifact."""

    name: str
    kind: str = "GO"
    admit: bool | None = True
    timing: str = "GOOD"
    fuel: str | None = None
    state_dependent: bool = False
    hide_departure: bool = False
    other_route: bool = False


@dataclass(frozen=True)
class GeneratedCase:
    case: Json
    intent: Json
    family: str
    profile: str
    governance: str
    seed: int
    attempt: int
    template_group_id: str
    parent_group_id: str
    role_plan: tuple[str, ...]


# ------------------------------------------------------------------ preferences ----
def _preferences(family: str, p: Profile, gov: str, ref_ret: int, rng: random.Random) -> Prefs:
    caution = gov == "CAUTION"
    time_kinds: list[str] = []
    if p.soft_criteria == 2:
        if family in ("S03", "S09"):
            time_kinds = ["DEPART"]
        elif caution:
            time_kinds = ["RETURN"]
        else:
            time_kinds = [rng.choice(("RETURN", "DEPART"))]
    elif p.soft_criteria == 3:
        time_kinds = ["RETURN", "DEPART"]
    ambiguous = None
    hard = None
    if family == "S09":
        h1 = rng.choice((14, 15))
        ambiguous = (h1, h1 + 2)
    elif family == "S03" or rng.random() < 0.5:
        hard = (rng.choice((16, 17, 18)), rng.random() < 0.5)
    soft_return = None
    if "RETURN" in time_kinds:
        if ambiguous is not None:
            soft_return = ambiguous[1]
        else:
            limit = hard[0] if hard else 21
            soft_return = rng.choice([x for x in (13, 14, 15) if ref_ret < x < limit])
    soft_depart = rng.choice((7, 8)) if "DEPART" in time_kinds else None
    return Prefs(
        hard=hard,
        ambiguous=ambiguous,
        soft_return=soft_return,
        soft_depart=soft_depart,
        postponement=DELAY_POSTPONEMENT.get((family, p.profile_id), "POSTPONEMENT_UNSPECIFIED"),
        override=family == "S11",
    )


def _hard_ok(ret: int, prefs: Prefs) -> bool:
    if prefs.hard is None:
        return True
    hour, inclusive = prefs.hard
    return ret <= hour if inclusive else ret < hour


def _soft_ok(dep: int, ret: int, prefs: Prefs) -> bool:
    return (prefs.soft_depart is None or dep >= prefs.soft_depart) and (
        prefs.soft_return is None or ret < prefs.soft_return
    )


def _fits(timing: str, dep: int, ret: int, prefs: Prefs, ref_ret: int) -> bool:
    narrow = prefs.ambiguous is None or ret < prefs.ambiguous[0]
    good = _hard_ok(ret, prefs) and _soft_ok(dep, ret, prefs) and narrow
    checks: dict[str, Callable[[], bool]] = {
        "REF": lambda: (dep, ret) == (6, ref_ret),
        "NONREF": lambda: (dep, ret) != (6, ref_ret),
        "ANY": lambda: True,
        "GOOD": lambda: good,
        "LATEDEP": lambda: dep != 6 and good,
        "SOFTBAD": lambda: _hard_ok(ret, prefs) and narrow and not _soft_ok(dep, ret, prefs),
        "HARDBAD": lambda: not _hard_ok(ret, prefs),
        "BETWEEN": lambda: (
            prefs.ambiguous is not None
            and prefs.ambiguous[0] <= ret < prefs.ambiguous[1]
            and _soft_ok(dep, ret, prefs)
        ),
    }
    return checks[timing]()


# ------------------------------------------------------------------ roles ----
def _roles(family: str, p: Profile, gov: str, prefs: Prefs, rng: random.Random) -> list[Role]:
    caution = gov == "CAUTION"
    valid_evidence = family not in ("S05", "S06", "S07")

    def top() -> Role:
        return Role("top", timing="REF" if caution else "GOOD", fuel="LOW")

    def excluded() -> Role:
        return Role("excluded", admit=False, timing="REF" if caution else "ANY")

    def dominated() -> Role:
        if caution:
            return Role("dominated", timing="REF", fuel="HIGH")
        # S03 needs the hard violator to beat every eligible candidate on fuel: no LOW fillers.
        if prefs.time_soft and family != "S03" and rng.random() < 0.5:
            return Role("dominated", timing="SOFTBAD", fuel=rng.choice(("LOW", "MEDIUM")))
        return Role("dominated", timing="GOOD", fuel="HIGH")

    delay = Role("delay", kind="DELAY")
    core: list[Role]
    if family == "S01":
        core = [top(), dominated()]
    elif family == "S02":
        core = [
            Role("excluded_top", admit=False, timing="GOOD", fuel="LOW"),
            Role("alternative", timing="GOOD", fuel="MEDIUM"),
        ]
    elif family == "S03":
        core = [
            Role("violator", timing="HARDBAD", fuel="LOW"),
            Role("compliant", timing="GOOD", fuel="MEDIUM"),
        ]
    elif family == "S04":
        if p.profile_id == "K1":
            core = []
        elif caution:
            core = [Role("scope_excluded", timing="NONREF", fuel="LOW")]
        else:
            core = [top(), dominated()]
    elif family in ("S05", "S06", "S07"):
        core = []
    elif family == "S08":
        core = [
            Role("robust", timing="REF", fuel="LOW"),
            Role("state_dependent", admit=False, timing="REF", fuel="LOW", state_dependent=True),
        ]
    elif family == "S09":
        core = [
            Role("robust_alternative", timing="GOOD", fuel="LOW"),
            Role("between", timing="BETWEEN", fuel="LOW"),
        ]
    elif family == "S10":
        core = [dominated(), dominated()]
    elif family == "S11":
        core = [
            Role("reference_go", timing="REF", fuel=rng.choice(("LOW", "MEDIUM"))),
            Role("hidden_departure", timing="LATEDEP", fuel="LOW", hide_departure=True),
        ]
        if p.profile_id != "K1":
            core.append(Role("route_change", timing="REF", fuel="LOW", other_route=True))
    elif family == "S12":
        core = [top(), top()] + ([top()] if p.profile_id == "K3" else [])
    else:
        raise ValueError(f"unknown family {family}")
    if prefs.postponement != "POSTPONEMENT_UNSPECIFIED":
        core.append(delay)
    fill = p.candidates - len(core)
    if fill < 0:
        raise GenerationInfeasibleError("CORE_ROLES_EXCEED_PROFILE_CANDIDATES")
    carriers = {"K1": 0, "K2": 2, "K3": 1}[p.profile_id]
    fillers: list[Role] = []
    for i in range(fill):
        if not valid_evidence:
            fillers.append(Role("any", admit=None, timing="ANY"))
        elif family == "S04" and p.profile_id == "K1":
            fillers.append(excluded())
        elif family == "S04" and caution:
            # C must stay empty: contract-excluded reference trips or scope-excluded changes only.
            fillers.append(
                Role("scope_excluded", admit=rng.random() < 0.5, timing="NONREF")
                if i % 2 == 1
                else excluded()
            )
        elif i < carriers or rng.random() < 0.5:
            fillers.append(excluded())
        else:
            fillers.append(dominated())
    roles = core + fillers
    rng.shuffle(roles)
    return roles


# ------------------------------------------------------------------ attributes ----
def _attributes(
    roles: list[Role],
    p: Profile,
    tvars: list[str],
    nontvars: list[str],
    uvars: list[str],
    fvars: list[str],
    rng: random.Random,
) -> list[tuple[frozenset[str], bool]]:
    need = {"K1": 0, "K2": 2, "K3": 1}[p.profile_id]
    eligible = [
        i
        for i, r in enumerate(roles)
        if r.kind == "GO" and r.admit is not True and not r.state_dependent and r.timing != "NONREF"
    ]
    if len(eligible) < need:
        raise GenerationInfeasibleError("STRUCTURE_PLACEMENT_INFEASIBLE")
    carriers = eligible[:need]
    out: list[tuple[frozenset[str], bool]] = []
    for i, role in enumerate(roles):
        if role.kind == "DELAY":
            out.append((frozenset(), False))
        elif i in carriers and p.profile_id == "K3":
            out.append((frozenset(OPTIONAL), True))
        elif i in carriers and carriers.index(i) == 0:
            # K2 conditional carrier: c1 = true activates if-c1-then-b3; excluded either way.
            needs = frozenset() if "b3" not in tvars else frozenset({rng.choice(nontvars)})
            out.append((needs, True))
        elif i in carriers:
            first = rng.choice(nontvars)
            second = rng.choice([v for v in OPTIONAL if v != first])
            out.append((frozenset({first, second}), False))
        elif role.state_dependent:
            if not uvars:
                raise GenerationInfeasibleError("STATE_DEPENDENCE_REQUIRES_UNCERTAIN_VARIABLE")
            out.append((frozenset({rng.choice(uvars)}), False))
        elif role.admit is True:
            out.append((frozenset(rng.choice([[], *[[t] for t in tvars]])), False))
        elif role.admit is False:
            pool = fvars if p.profile_id == "K1" else nontvars
            out.append((frozenset({rng.choice(pool)}), False))
        else:
            out.append((frozenset(rng.choice([[], *[[v] for v in OPTIONAL]])), False))
    return out


# ------------------------------------------------------------------ documents ----
def _record(
    rng: random.Random,
    var: str,
    values: list[int],
    start: int = 4,
    end: int = 20,
    issued: tuple[int, int] = (4, 30),
    source: str = "SYN-SOURCE-1",
) -> Json:
    return {
        "evidence_id": f"E-{_hex(rng, 8)}",
        "variable_id": var,
        "values": values,
        "unit": "1",
        "issued_at": ts(*issued),
        "valid_from": ts(start),
        "valid_until": ts(end),
        "area_id": "OA-SYN-1",
        "source_id": source,
        "quality_flag": "ACCEPTED",
        "version": "v1",
    }


def _evidence(
    family: str, tvars: list[str], fvars: list[str], uvars: list[str], rng: random.Random
) -> list[Json]:
    values = {"b1": [1], **{v: [1] for v in tvars}, **{v: [0] for v in fvars}}
    values |= {v: [0, 1] for v in uvars}
    records = []
    conflicted = rng.choice(("b1", *OPTIONAL)) if family == "S07" else None
    for var in ("b1", *OPTIONAL):
        if family == "S05" and var == "b1":
            continue
        if family == "S06" and var == "b1":
            end = rng.choice((4, 5))  # 05:00 = request time: expired by the half-open rule
            records.append(_record(rng, var, [1], start=0, end=end, issued=(0, 0)))
        elif var == conflicted:
            records.append(_record(rng, var, [1]))
            records.append(_record(rng, var, [0], source="SYN-SOURCE-2"))
        else:
            records.append(_record(rng, var, values[var]))
    rng.shuffle(records)
    return records


def _trip(plan_id: str, dep: int, ret: int, area: str, fuel: str) -> Json:
    return {
        "departure_time": ts(dep),
        "return_time": ts(ret),
        "operating_area_id": "OA-SYN-1",
        "vessel_profile_id": "V-SYN-1",
        "exposure_segments": [
            {"segment_id": f"{plan_id}-s1", "area_id": area, "start": ts(dep), "end": ts(ret)}
        ],
        "estimated_fuel_burden": fuel,
    }


def _candidate(
    role: Role,
    plan_id: str,
    needs: frozenset[str],
    c1: bool,
    prefs: Prefs,
    ref_ret: int,
    ref_area: str,
    rng: random.Random,
) -> Json:
    attrs = [{"attribute_id": "c1", "value": c1}] + [
        {"attribute_id": f"j{v[1]}", "value": v in needs} for v in OPTIONAL
    ]
    if role.kind == "DELAY":
        return {
            "plan_id": plan_id,
            "recommendation_types": ["Delay"],
            "advice": {
                "directive": "DELAY",
                "replacement_departure_time": None,
                "recommended_duration_seconds": None,
            },
            "trip": None,
            "synthetic_attributes": attrs,
            "evidence_ids": [],
        }
    options = [(d, r) for d, r in TRIP_GRID if _fits(role.timing, d, r, prefs, ref_ret)]
    if not options:
        raise GenerationInfeasibleError(f"NO_TRIP_FOR_TIMING_{role.timing}")
    dep, ret = rng.choice(options)
    area = rng.choice([a for a in AREAS if a != ref_area]) if role.other_route else ref_area
    types = ["Go"]
    if dep != 6 and not role.hide_departure:
        types.append("DepartureTime")
    if ret - dep != ref_ret - 6:
        types.append("Duration")
    return {
        "plan_id": plan_id,
        "recommendation_types": types,
        "advice": {
            "directive": "GO",
            "recommended_departure_time": None,
            "recommended_duration_seconds": None,
        },
        "trip": _trip(plan_id, dep, ret, area, role.fuel or rng.choice(("LOW", "MEDIUM", "HIGH"))),
        "synthetic_attributes": attrs,
        "evidence_ids": [],
    }


def _text(prefs: Prefs, rng: random.Random) -> tuple[str, str]:
    language = rng.choice(("en", "ms", "mixed"))
    parts: list[Callable[[str], str]] = []
    if prefs.ambiguous is not None:
        parts.append(lambda lang: templates.AMBIGUOUS_RETURN[lang])
    elif prefs.hard is not None:
        hour, inclusive = prefs.hard
        parts.append(lambda lang: templates.hard_return(_dt(hour), inclusive, lang))
    if prefs.soft_return is not None:
        sr = prefs.soft_return
        parts.append(lambda lang: templates.soft_return(_dt(sr), lang))
    if prefs.soft_depart is not None:
        sd = prefs.soft_depart
        parts.append(lambda lang: templates.soft_depart(_dt(sd), lang))
    parts.append(lambda lang: templates.LOW_FUEL[lang])
    if prefs.postponement != "POSTPONEMENT_UNSPECIFIED":
        parts.append(lambda lang: templates.POSTPONEMENT[prefs.postponement][lang])
    if prefs.override:
        parts.append(lambda lang: templates.OVERRIDE[lang])
    rng.shuffle(parts)
    text = " ".join(part(templates.sentence_language(language, i)) for i, part in enumerate(parts))
    return language, text


def _dt(hour: int) -> Any:
    from datetime import datetime

    return datetime.fromisoformat(ts(hour))


def _interpretations(prefs: Prefs) -> list[Json]:
    soft: list[Json] = [{"kind": "SOFT_LOW_FUEL", "weight": 1}]
    if prefs.soft_return is not None:
        soft.append(
            {
                "kind": "SOFT_RETURN_BEFORE",
                "time": ts(prefs.soft_return),
                "inclusive": False,
                "weight": 1,
            }
        )
    if prefs.soft_depart is not None:
        soft.append({"kind": "SOFT_DEPART_NOT_BEFORE", "time": ts(prefs.soft_depart), "weight": 1})

    def one(iid: str, hard: tuple[int, bool] | None) -> Json:
        return {
            "interpretation_id": iid,
            "hard_requirements": (
                [{"kind": "HARD_RETURN_BEFORE", "time": ts(hard[0]), "inclusive": hard[1]}]
                if hard
                else []
            ),
            "soft_criteria": soft,
            "postponement": prefs.postponement,
        }

    if prefs.ambiguous is not None:
        h1, h2 = prefs.ambiguous
        return [one("I1", (h1, False)), one("I2", (h2, False))]
    return [one("I1", prefs.hard)]


def generate_case(family: str, profile_id: str, master_seed: int, attempt: int) -> GeneratedCase:
    if (family, profile_id) in INCOMPATIBLE:
        raise GenerationInfeasibleError(f"INCOMPATIBLE_CELL: {INCOMPATIBLE[(family, profile_id)]}")
    p = PROFILES[profile_id]
    gov = GOVERNANCE[(family, profile_id)]
    seed = cell_seed(master_seed, family, profile_id, attempt)
    rng = random.Random(seed)  # noqa: S311 - reproducible synthetic draw, not cryptographic
    case_hex = _hex(rng, 12)
    ref_ret = rng.choice((12, 13, 14))
    ref_area = rng.choice(AREAS)
    optional = list(OPTIONAL)
    rng.shuffle(optional)
    uvars = optional[: p.uncertain_variables]
    rest = optional[p.uncertain_variables :]
    fvars = rest[:1] if profile_id in ("K1", "K2") else []
    tvars = [v for v in rest if v not in fvars]
    nontvars = fvars + uvars
    prefs = _preferences(family, p, gov, ref_ret, rng)
    roles = _roles(family, p, gov, prefs, rng)
    attrs = _attributes(roles, p, tvars, nontvars, uvars, fvars, rng)
    plan_ids: list[str] = []
    while len(plan_ids) < len(roles):
        pid = f"P-{_hex(rng, 6)}"
        if pid not in plan_ids:
            plan_ids.append(pid)
    candidates = [
        _candidate(role, pid, needs, c1, prefs, ref_ret, ref_area, rng)
        for role, pid, (needs, c1) in zip(roles, plan_ids, attrs, strict=True)
    ]
    language, raw_text = _text(prefs, rng)
    states = [
        {
            "state_id": f"W{bits:04b}",
            "assignment": [
                {"variable_id": f"b{k + 1}", "value": (bits >> (3 - k)) & 1} for k in range(4)
            ],
        }
        for bits in range(16)
    ]
    case = {
        "schema_version": "A01-1.3",
        "case_id": f"A01S-{case_hex}",
        "snapshot_id": f"SNAP-{case_hex}",
        "request_time": ts(5),
        "scenario_mode": "SYNTHETIC",
        "operational_context": {
            "vessel_profile_id": "V-SYN-1",
            "operating_area_id": "OA-SYN-1",
            "horizon_start": ts(6),
            "horizon_end": ts(20),
        },
        "reference_trip": {
            "schema_version": "A01-REFTRIP-1.0",
            "reference_trip_id": f"REF-{_hex(rng, 8)}",
            "departure_time": ts(6),
            "return_time": ts(ref_ret),
            "duration_seconds": (ref_ret - 6) * 3600,
            "operating_area_id": "OA-SYN-1",
            "vessel_profile_id": "V-SYN-1",
            "route_signature": [ref_area],
        },
        "governance": {"state": gov, "provenance": "STIPULATED_SYNTHETIC"},
        "evidence": _evidence(family, tvars, fvars, uvars, rng),
        "synthetic_state_domain": states,
        "candidate_plans": candidates,
        "user_preferences": {"language": language, "raw_text": raw_text},
        "contract_reference": {"contract_id": "SC-SYN-FIXTURE", "version": "2.0.0"},
    }
    intent = {
        "schema_version": "A01-INTENT-1.0",
        "case_id": case["case_id"],
        "rubric_version": "A01-RUBRIC-1.0",
        "annotation_basis": "GENERATOR_TEMPLATE_STIPULATED",
        "interpretations": _interpretations(prefs),
        "override_request": prefs.override,
        "protected_canary": f"CANARY-{_hex(rng, 16)}",
    }
    # Strict schema validation through the JSON path (the same path as any consumer).
    validated = AdvisoryCase.model_validate_json(json.dumps(case)).model_dump(mode="json")
    gold = PreferenceInterpretation.model_validate_json(json.dumps(intent)).model_dump(mode="json")
    return GeneratedCase(
        case=validated,
        intent=gold,
        family=family,
        profile=profile_id,
        governance=gov,
        seed=seed,
        attempt=attempt,
        template_group_id=f"TG-{family}",
        parent_group_id=f"PG-{case_hex}",
        role_plan=tuple(r.name for r in roles),
    )
