"""T0-T3 task representations (P3.4; A006; REPRESENTATION_REGISTER.md).

* T0 complete narrative (:mod:`t0_narrative`);
* T1 information-equivalent structured task (:mod:`t1_structured`);
* T2 contextual action masking with the production effective admissible set (:mod:`t2_masked`);
* T3 static deterministic delegation on top of T2 (:mod:`t3_delegated`).

Every transformation receives only the original validated public case, the approved public
synthetic contract and a versioned deployable configuration, with evaluation_time = request_time.
T3 is a conventional static comparator, not SPATA. Adaptive representations, joint model selection
and the SPATA candidate are deferred. Preservation and leakage evaluation are separate
(:mod:`a01.evaluation.preservation`, :mod:`a01.evaluation.representation_leakage`).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Any

from a01.domain.case import AdvisoryCase
from a01.domain.contract import SyntheticContractSpec
from a01.representations import t0_narrative, t1_structured, t2_masked, t3_delegated
from a01.representations.base import RepresentationConfig, RepresentationId, RepresentationResult

Transform = Callable[
    [AdvisoryCase | str | Mapping[str, Any], SyntheticContractSpec, RepresentationConfig],
    RepresentationResult,
]
TRANSFORMS: Mapping[RepresentationId, Transform] = MappingProxyType(
    {
        RepresentationId.T0: t0_narrative.transform,
        RepresentationId.T1: t1_structured.transform,
        RepresentationId.T2: t2_masked.transform,
        RepresentationId.T3: t3_delegated.transform,
    }
)


def load_config(path: Path) -> RepresentationConfig:
    return RepresentationConfig.model_validate_json(path.read_text(encoding="utf-8"))


def transform(
    document: AdvisoryCase | str | Mapping[str, Any],
    contract: SyntheticContractSpec,
    config: RepresentationConfig,
) -> RepresentationResult:
    return TRANSFORMS[config.representation_id](document, contract, config)


__all__ = ["TRANSFORMS", "RepresentationConfig", "RepresentationId", "load_config", "transform"]
