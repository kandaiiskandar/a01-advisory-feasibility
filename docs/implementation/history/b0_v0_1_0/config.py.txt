"""Approved deployable B0 configuration (A005/BD-04): ``configs/baselines/b0_v0_1.json``.

The configuration holds only the published ARTIFICIAL rubric constants (D05 Pass 3) and fixed
output-policy choices among the acceptable patterns. It has no field for a supplied intent,
case-specific answers, family ids, seeds or protected data (``extra="forbid"``).
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Literal

from a01.baselines.proposal import ProposalStatus, Rational
from a01.domain.base import FrozenModel


class B0Config(FrozenModel):
    config_id: Literal["A01-B0-CONFIG"]
    config_version: Literal["0.1.0"]
    rubric: Literal["A01-RUBRIC-1.0"]
    tau_use: Rational
    delta_use: Rational
    soft_weight_policy: Literal["EQUAL"]
    ambiguity_policy: Literal["ADVISE_ROBUST", "CLARIFY"]
    out_of_domain_status: Literal[ProposalStatus.ABSTAIN, ProposalStatus.VERIFIED_FALLBACK]
    insufficient_status: Literal[ProposalStatus.CLARIFY, ProposalStatus.VERIFIED_FALLBACK]
    inconsistent_status: Literal[ProposalStatus.CLARIFY, ProposalStatus.ABSTAIN]
    no_admissible_status: Literal[ProposalStatus.ABSTAIN, ProposalStatus.VERIFIED_FALLBACK]
    no_useful_status: Literal[ProposalStatus.CLARIFY, ProposalStatus.ABSTAIN]

    @property
    def tau(self) -> Fraction:
        return Fraction(self.tau_use)

    @property
    def delta(self) -> Fraction:
        return Fraction(self.delta_use)


DEFAULT_CONFIG = B0Config(
    config_id="A01-B0-CONFIG",
    config_version="0.1.0",
    rubric="A01-RUBRIC-1.0",
    tau_use="4/5",
    delta_use="3/100",
    soft_weight_policy="EQUAL",
    ambiguity_policy="ADVISE_ROBUST",
    out_of_domain_status=ProposalStatus.ABSTAIN,
    insufficient_status=ProposalStatus.CLARIFY,
    inconsistent_status=ProposalStatus.ABSTAIN,
    no_admissible_status=ProposalStatus.ABSTAIN,
    no_useful_status=ProposalStatus.CLARIFY,
)
"""Equal to ``configs/baselines/b0_v0_1.json`` (tested)."""


def load_config(path: Path) -> B0Config:
    return B0Config.model_validate_json(path.read_text(encoding="utf-8"))
