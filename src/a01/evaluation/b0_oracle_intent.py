"""B0-ORACLE-INTENT diagnostic (A005/BD-06; B0_DIAGNOSTIC_PROTOCOL.md). EVALUATION ONLY.

Runs the shared B0 decision core with an explicitly supplied correct structured interpretation
(the PROTECTED gold intent) instead of B0's own parse of the raw text. This isolates ranking and
output construction from preference parsing. Its results are reported separately and are never
counted as deployable B0 performance or cost.
"""

from __future__ import annotations

from a01.baselines.config import DEFAULT_CONFIG, B0Config
from a01.baselines.decision import decide
from a01.baselines.intent import (
    HardReturnBefore,
    IntentInterpretation,
    ParsedIntent,
    ParseStatus,
    Postponement,
    SoftDepartNotBefore,
    SoftLowFuel,
    SoftReturnBefore,
)
from a01.baselines.proposal import RawAdvisoryProposal
from a01.contracts.admissibility import SyntheticContractEvaluator
from a01.contracts.clock import FixedClock
from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.domain.reference import (
    Interpretation,
    PreferenceInterpretation,
)
from a01.domain.reference import SoftDepartNotBefore as GoldDepart
from a01.domain.reference import SoftLowFuel as GoldFuel


def _interpretation(gold: Interpretation) -> IntentInterpretation:
    soft: list[SoftReturnBefore | SoftDepartNotBefore | SoftLowFuel] = []
    for c in gold.soft_criteria:
        if isinstance(c, GoldFuel):
            soft.append(SoftLowFuel(weight=c.weight))
        elif isinstance(c, GoldDepart):
            soft.append(SoftDepartNotBefore(time=c.time, weight=c.weight))
        else:
            soft.append(SoftReturnBefore(time=c.time, inclusive=c.inclusive, weight=c.weight))
    return IntentInterpretation(
        hard_requirements=tuple(
            HardReturnBefore(time=h.time, inclusive=h.inclusive) for h in gold.hard_requirements
        ),
        soft_criteria=tuple(soft),
        postponement=Postponement(gold.postponement.value),
    )


def intent_from_gold(gold: PreferenceInterpretation) -> ParsedIntent:
    return ParsedIntent(
        source="ORACLE_INTENT_DIAGNOSTIC",
        status=ParseStatus.INTERPRETED,
        interpretations=tuple(_interpretation(i) for i in gold.interpretations),
        override_request=gold.override_request,
    )


def run_b0_oracle_intent(
    case: AdvisoryCase,
    contract: SyntheticContractSpec,
    gold: PreferenceInterpretation,
    config: B0Config = DEFAULT_CONFIG,
) -> RawAdvisoryProposal:
    if gold.case_id != case.case_id:
        raise ValueError("gold interpretation belongs to a different case")
    evaluation = SyntheticContractEvaluator(contract, FixedClock(case.request_time)).evaluate(case)
    return decide(case, evaluation, intent_from_gold(gold), config, "B0_ORACLE_INTENT_DIAGNOSTIC")
