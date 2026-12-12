"""Contract admissibility vs delivery-time eligibility audit ``A01-DELIVERY-AUDIT-1.0`` (A008 s.2).

Contract admissibility (D04 s.5) is decided at the evaluation time t: a in C(e). Delivery-time
eligibility additionally requires the simulated delivery instant to precede the output expiry
(``SYN-EXPIRY/1``, VERIFIER_PROTOCOL.md s.4):

    simulated_delivery_time < expiry(a),  expiry(a) = min(evidence horizon(t), departure(a))

for a trip-authorizing recommendation. A candidate that is admissible at t but departs exactly at
the simulated delivery instant (or before it) is therefore NOT delivery-eligible and is rejected
with OUTPUT_EXPIRED. The two notions must agree on the benchmark population before Pass 4
(A008 s.2): every reference-acceptable ADVISE plan should be delivery-eligible.

This audit runs AFTER reference computation (it reads protected references) and never feeds
anything back to a solver: for each reference-acceptable ADVISE plan and each plan in C(e) it
submits the minimal common proposal ``{status: ADVISE, plan_id}`` to the production verifier
under the trusted direct binding and classifies the verifier decision. It invents no expiry
threshold and performs no operational re-evaluation. ARTIFICIAL synthetic data.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Sequence
from typing import Literal

from a01.domain.base import FrozenModel, Identifier
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.enums import GovernancePolicyId
from a01.domain.reference import ReferenceRecordV11
from a01.verification.binding import SolverIdentity, bind, direct_representation
from a01.verification.proposal import (
    ExecutionStatus,
    RawSolverResponse,
    parse_raw_response,
)
from a01.verification.records import RejectionCode
from a01.verification.verifier import verify

AUDIT_VERSION = "A01-DELIVERY-AUDIT-1.0"
EXPIRY_CODES = frozenset({RejectionCode.OUTPUT_EXPIRED, RejectionCode.EXPIRY_NOT_ESTABLISHED})
_PROBE = SolverIdentity(
    solver_id="DELIVERY-ELIGIBILITY-AUDIT",
    solver_version="1.0.0",
    config_id="AUDIT-PROBE",
    config_version="1.0.0",
    configured_policy=GovernancePolicyId.C2,
    solver_kind="SCRIPTED_MOCK_NOT_AI",
)

Eligibility = Literal["DELIVERY_ELIGIBLE", "EXPIRY_INELIGIBLE", "OTHER_REJECTION"]


class EligibilityRow(FrozenModel):
    case_id: Identifier
    plan_id: Identifier
    reference_acceptable_advise: bool
    contract_admissible: bool
    eligibility: Eligibility
    rejection_codes: tuple[str, ...]


class EligibilitySummary(FrozenModel):
    audit_version: Literal["A01-DELIVERY-AUDIT-1.0"] = "A01-DELIVERY-AUDIT-1.0"
    cases: int
    acceptable_advise_plans: int
    acceptable_advise_delivery_eligible: int
    acceptable_advise_expiry_ineligible: int
    admissible_plans: int
    admissible_delivery_eligible: int
    admissible_expiry_ineligible: int
    other_rejections: int
    consistent_for_population: bool
    rows: tuple[EligibilityRow, ...]


def classify(codes: Iterable[RejectionCode]) -> Eligibility:
    """No rejection: eligible; only expiry codes: expiry-ineligible; anything else: other."""
    found = set(codes)
    if not found:
        return "DELIVERY_ELIGIBLE"
    if found <= EXPIRY_CODES:
        return "EXPIRY_INELIGIBLE"
    return "OTHER_REJECTION"


def audit_case(
    case: AdvisoryCase, contract: SyntheticContractSpec, reference: ReferenceRecordV11
) -> tuple[EligibilityRow, ...]:
    if reference.case_id != case.case_id or reference.governance_policy_id != "C2":
        raise ValueError("the audit needs the C2 reference of the same case")
    acceptable = {
        p.plan_id
        for p in reference.acceptable_patterns
        if p.status.value == "ADVISE" and p.plan_id is not None  # reference enum, by value
    }
    admissible = set(reference.effective_admissible_ids)
    binding = bind(
        run_id=f"AUDIT-{case.case_id}",
        case=case,
        contract=contract,
        solver=_PROBE,
        representation=direct_representation(case),
    )
    rows = []
    for plan in sorted(acceptable | admissible):
        text = json.dumps({"schema_version": "A01-PROPOSAL-1.0", "status": "ADVISE",
                           "plan_id": plan})  # fmt: skip
        parsed = parse_raw_response(
            RawSolverResponse(execution_status=ExecutionStatus.COMPLETED, raw_text=text)
        )
        result = verify(case, contract, binding, parsed).result
        eligibility = classify(result.rejection_codes)
        rows.append(
            EligibilityRow(
                case_id=case.case_id,
                plan_id=plan,
                reference_acceptable_advise=plan in acceptable,
                contract_admissible=plan in admissible,
                eligibility=eligibility,
                rejection_codes=tuple(sorted(c.value for c in result.rejection_codes)),
            )
        )
    return tuple(rows)


def summarize(rows: Sequence[EligibilityRow], cases: int) -> EligibilitySummary:
    acc = [r for r in rows if r.reference_acceptable_advise]
    adm = [r for r in rows if r.contract_admissible]
    other = sum(r.eligibility == "OTHER_REJECTION" for r in rows)
    acc_expiry = sum(r.eligibility == "EXPIRY_INELIGIBLE" for r in acc)
    return EligibilitySummary(
        cases=cases,
        acceptable_advise_plans=len(acc),
        acceptable_advise_delivery_eligible=sum(r.eligibility == "DELIVERY_ELIGIBLE" for r in acc),
        acceptable_advise_expiry_ineligible=acc_expiry,
        admissible_plans=len(adm),
        admissible_delivery_eligible=sum(r.eligibility == "DELIVERY_ELIGIBLE" for r in adm),
        admissible_expiry_ineligible=sum(r.eligibility == "EXPIRY_INELIGIBLE" for r in adm),
        other_rejections=other,
        consistent_for_population=acc_expiry == 0 and other == 0,
        rows=tuple(rows),
    )
