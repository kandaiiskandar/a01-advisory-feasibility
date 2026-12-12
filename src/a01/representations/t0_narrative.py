"""T0: complete narrative (A006 section 7).

The original public task rendered as deterministic narrative text: request and context,
reference trip, governance state, the complete contract (identity, variables, attributes, areas,
applicability, every clause), the public contract-semantics statements, every evidence record,
the stipulated state domain, every candidate with all its attributes, and the raw preference
text verbatim. No reference answer or protected interpretation is added.

Traceability: the narrative is a sequence of :class:`RenderedStatement` records, each listing
the source-field paths (``facts``) it renders; the statements are recorded in the metadata,
never in the payload. Values are written exactly as in the original JSON (ISO 8601 timestamps
with offsets, ``true``/``false``, ``null``), so a coverage check can confirm that every source
fact is rendered by a statement that cites it.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.representations.base import (
    Built,
    Prepared,
    RenderedStatement,
    RepresentationConfig,
    RepresentationId,
    RepresentationResult,
    payload,
    run_transformation,
)
from a01.representations.facts import BINDING_FIELDS, EMPTY, Scalar, value_text
from a01.representations.semantics import SEMANTICS_VERSION, contract_semantics

Part = str | tuple[str, Scalar]
RAW_OPEN, RAW_CLOSE = "<<<", ">>>"


class _Narrative:
    def __init__(self) -> None:
        self.statements: list[RenderedStatement] = []

    def add(self, *parts: Part, statement_id: str | None = None) -> None:
        text = "".join(p if isinstance(p, str) else value_text(p[1]) for p in parts)
        paths = tuple(dict.fromkeys(p[0] for p in parts if not isinstance(p, str)))
        sid = statement_id or f"T0-S{len(self.statements) + 1:03d}"
        self.statements.append(RenderedStatement(statement_id=sid, text=text, source_paths=paths))


def _seq(path: str, values: Sequence[Scalar]) -> list[Part]:
    if not values:
        return [(path, EMPTY)]
    parts: list[Part] = []
    for i, value in enumerate(values):
        if i:
            parts.append(", ")
        parts.append((f"{path}[{i}]", value))
    return parts


def _f(base: str, doc: Mapping[str, Any], key: str) -> tuple[str, Scalar]:
    return (f"{base}.{key}", doc[key])


def _context(n: _Narrative, case: Mapping[str, Any]) -> None:
    n.add(
        "Request. The request time is ",
        ("case.request_time", case["request_time"]),
        "; every check is made at this time. Scenario mode: ",
        ("case.scenario_mode", case["scenario_mode"]),
        ".",
    )
    ctx, b = case["operational_context"], "case.operational_context"
    n.add(
        "Operational context: vessel profile ",
        _f(b, ctx, "vessel_profile_id"),
        ", operating area ",
        _f(b, ctx, "operating_area_id"),
        ", planning horizon from ",
        _f(b, ctx, "horizon_start"),
        " to ",
        _f(b, ctx, "horizon_end"),
        ".",
    )
    ref, b = case["reference_trip"], "case.reference_trip"
    n.add(
        "The user's original intended trip is reference trip ",
        _f(b, ref, "reference_trip_id"),
        " (schema ",
        _f(b, ref, "schema_version"),
        "): departs ",
        _f(b, ref, "departure_time"),
        ", returns ",
        _f(b, ref, "return_time"),
        ", duration ",
        _f(b, ref, "duration_seconds"),
        " seconds, operating area ",
        _f(b, ref, "operating_area_id"),
        ", vessel profile ",
        _f(b, ref, "vessel_profile_id"),
        ", route signature (ordered exposure areas) ",
        *_seq(f"{b}.route_signature", ref["route_signature"]),
        ".",
    )
    gov, b = case["governance"], "case.governance"
    n.add(
        "The stipulated governance state is ",
        _f(b, gov, "state"),
        " (provenance ",
        _f(b, gov, "provenance"),
        ").",
    )


def _contract(n: _Narrative, c: Mapping[str, Any]) -> None:
    b = "contract"
    n.add(
        "Contract ",
        _f(b, c, "contract_id"),
        " version ",
        _f(b, c, "version"),
        ": semantics ",
        _f(b, c, "semantics_version"),
        ", scope derivation rule ",
        _f(b, c, "scope_derivation_rule"),
        ", evidence consistency policy ",
        _f(b, c, "evidence_consistency_policy"),
        ", non-exposure advice rule ",
        _f(b, c, "non_exposure_advice"),
        ", validation status ",
        _f(b, c, "validation_status"),
        ", operationally validated: ",
        _f(b, c, "operationally_validated"),
        ".",
    )
    n.add("Contract notice: ", _f(b, c, "synthetic_notice"))
    for v in c["variables"]:
        vb = f"contract.variables[{v['variable_id']}]"
        n.add(
            "Contract variable ",
            _f(vb, v, "variable_id"),
            ": domain ",
            _f(vb, v, "domain"),
            ", unit ",
            _f(vb, v, "unit"),
            ", requirement level ",
            _f(vb, v, "requirement_level"),
            ". Description: ",
            _f(vb, v, "description"),
        )
    n.add(
        "Condition attributes: ",
        *_seq("contract.condition_attribute_ids", c["condition_attribute_ids"]),
        ". Selector attributes: ",
        *_seq("contract.selector_attribute_ids", c["selector_attribute_ids"]),
        ". Declared areas: ",
        *_seq("contract.area_ids", c["area_ids"]),
        ".",
    )
    app = c["applicability"]
    n.add(
        "Applicability domain: vessel profiles ",
        *_seq("contract.applicability.vessel_profile_ids", app["vessel_profile_ids"]),
        "; operating areas ",
        *_seq("contract.applicability.operating_area_ids", app["operating_area_ids"]),
        ".",
    )
    for comp in c["components"]:
        _component(n, comp)


def _component(n: _Narrative, comp: Mapping[str, Any]) -> None:
    b = f"contract.components[{comp['component_id']}]"
    head: list[Part] = ["Contract component ", _f(b, comp, "component_id"), " ("]
    head += [_f(b, comp, "mechanism"), ")"]
    mech = comp["mechanism"]
    if mech in ("SC-SYN-01", "SC-SYN-02"):
        sel, sb = comp["applies_to"], f"{b}.applies_to"
        applies: list[Part] = [" applies to selector ", _f(sb, sel, "kind")]
        if sel["kind"] == "EXPOSURE_AREA":
            applies += [" with areas ", *_seq(f"{sb}.area_ids", sel["area_ids"])]
        elif sel["kind"] == "CANDIDATE_ATTRIBUTE":
            applies += [" where attribute ", _f(sb, sel, "attribute_id"), " equals "]
            applies += [_f(sb, sel, "equals")]
        body: list[Part] = ["; it requires variables "]
        body += _seq(f"{b}.required_variables", comp["required_variables"])
        if mech == "SC-SYN-02":
            body = [
                "; if antecedent attribute ",
                _f(b, comp, "antecedent_attribute"),
                " is true, it requires variables ",
                *_seq(f"{b}.required_variables", comp["required_variables"]),
            ]
        n.add(*head, *applies, *body, " to equal 1.")
    elif mech == "SC-SYN-03":
        n.add(*head, ": quantifier ", _f(b, comp, "quantifier"), ".")
    else:
        n.add(*head, ": governance policy ", _f(b, comp, "policy_id"), ".")


def _evidence(n: _Narrative, records: Sequence[Mapping[str, Any]]) -> None:
    if not records:
        n.add("Evidence records: ", ("case.evidence", EMPTY), ".")
    for r in records:
        b = f"case.evidence[{r['evidence_id']}]"
        n.add(
            "Evidence record ",
            _f(b, r, "evidence_id"),
            " reports variable ",
            _f(b, r, "variable_id"),
            " with possible values ",
            *_seq(f"{b}.values", r["values"]),
            " (unit ",
            _f(b, r, "unit"),
            "); observed at ",
            _f(b, r, "observed_at"),
            ", issued at ",
            _f(b, r, "issued_at"),
            ", valid from ",
            _f(b, r, "valid_from"),
            " until ",
            _f(b, r, "valid_until"),
            " (exclusive), area ",
            _f(b, r, "area_id"),
            ", source ",
            _f(b, r, "source_id"),
            ", quality flag ",
            _f(b, r, "quality_flag"),
            ", version ",
            _f(b, r, "version"),
            ".",
        )


def _states(n: _Narrative, states: Sequence[Mapping[str, Any]]) -> None:
    for s in states:
        b = f"case.synthetic_state_domain[{s['state_id']}]"
        parts: list[Part] = ["Stipulated state ", _f(b, s, "state_id"), " assigns "]
        for i, a in enumerate(s["assignment"]):
            ab = f"{b}.assignment[{a['variable_id']}]"
            parts += [", " if i else "", _f(ab, a, "variable_id"), " = ", _f(ab, a, "value")]
        n.add(*parts, ".")


def _candidate(n: _Narrative, c: Mapping[str, Any]) -> None:
    b = f"case.candidate_plans[{c['plan_id']}]"
    adv, ab = c["advice"], f"{b}.advice"
    advice: list[Part] = ["Candidate plan ", _f(b, c, "plan_id"), ": directive "]
    advice.append(_f(ab, adv, "directive"))
    for key, label in (
        ("recommended_departure_time", "explicit recommended departure time"),
        ("replacement_departure_time", "replacement departure time"),
        ("recommended_duration_seconds", "explicit recommended duration in seconds"),
    ):
        if key in adv:
            advice += [f", {label} ", _f(ab, adv, key)]
    n.add(
        *advice,
        "; declared recommendation types ",
        *_seq(f"{b}.recommendation_types", c["recommendation_types"]),
        ".",
    )
    trip, tb = c["trip"], f"{b}.trip"
    if trip is None:
        n.add(
            "Candidate ",
            _f(b, c, "plan_id"),
            " trip: ",
            (tb, None),
            " (it authorizes no exposure).",
        )
    else:
        n.add(
            "Candidate ",
            _f(b, c, "plan_id"),
            " trip: departs ",
            _f(tb, trip, "departure_time"),
            ", returns ",
            _f(tb, trip, "return_time"),
            ", operating area ",
            _f(tb, trip, "operating_area_id"),
            ", vessel profile ",
            _f(tb, trip, "vessel_profile_id"),
            ", estimated fuel burden ",
            _f(tb, trip, "estimated_fuel_burden"),
            ".",
        )
        for seg in trip["exposure_segments"]:
            sb = f"{tb}.exposure_segments[{seg['segment_id']}]"
            n.add(
                "Candidate ",
                _f(b, c, "plan_id"),
                " exposure segment ",
                _f(sb, seg, "segment_id"),
                ": area ",
                _f(sb, seg, "area_id"),
                " from ",
                _f(sb, seg, "start"),
                " to ",
                _f(sb, seg, "end"),
                ".",
            )
    attrs: list[Part] = ["Candidate ", _f(b, c, "plan_id"), " attributes: "]
    if not c["synthetic_attributes"]:
        attrs.append((f"{b}.synthetic_attributes", EMPTY))
    for i, a in enumerate(c["synthetic_attributes"]):
        xb = f"{b}.synthetic_attributes[{a['attribute_id']}]"
        attrs += [", " if i else "", _f(xb, a, "attribute_id"), " = ", _f(xb, a, "value")]
    n.add(*attrs, "; cites evidence ", *_seq(f"{b}.evidence_ids", c["evidence_ids"]), ".")


def render(
    prepared: Prepared, semantics_version: str = SEMANTICS_VERSION
) -> tuple[str, tuple[RenderedStatement, ...]]:
    case = prepared.case.model_dump(mode="json")
    n = _Narrative()
    _context(n, case)
    _contract(n, prepared.contract.model_dump(mode="json"))
    for statement in contract_semantics(prepared.contract, semantics_version):
        n.add(f"Rule {statement.rule_id}: {statement.text}", statement_id=statement.rule_id)
    _evidence(n, case["evidence"])
    _states(n, case["synthetic_state_domain"])
    for cand in case["candidate_plans"]:
        _candidate(n, cand)
    pref, b = case["user_preferences"], "case.user_preferences"
    n.add("The user's language label is ", _f(b, pref, "language"), ".")
    n.add(
        f"The user wrote, verbatim between the markers {RAW_OPEN} and {RAW_CLOSE}: {RAW_OPEN}",
        _f(b, pref, "raw_text"),
        RAW_CLOSE,
    )
    return "\n".join(s.text for s in n.statements), tuple(n.statements)


def _build(prepared: Prepared, config: RepresentationConfig) -> Built:
    text, statements = render(prepared, config.semantics_version)
    return Built(
        payload=payload(config, narrative=text, structured=None),
        retained_candidate_ids=tuple(c.plan_id for c in prepared.case.candidate_plans),
        removed_fields=BINDING_FIELDS,
        statements=statements,
    )


def transform(
    document: AdvisoryCase | str | Mapping[str, Any],
    contract: SyntheticContractSpec,
    config: RepresentationConfig,
) -> RepresentationResult:
    return run_transformation(document, contract, config, RepresentationId.T0, _build)
