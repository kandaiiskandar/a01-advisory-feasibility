"""P4.1-R1 (Amendment 010) rescoring of FINALIZED historical development attempts.

Reads a finalized P3.7 experiment directory (attempts verified by their content hashes), loads
references only afterwards, and scores every attempt twice into SEPARATE versioned outputs:

* ``scoring_1_0/``: A01-SCORING-1.0 + A01-METRICS-1.0 (historical reproduction; the existing
  ``evaluation.jsonl`` in the input directory is compared score-by-score and never rewritten);
* ``scoring_1_1/``: A01-SCORING-1.1 + A01-METRICS-1.1 (three-valued delivery attribution,
  MET05S/E/V identity, MET10 restricted to FIXED_POINT_UTILITY, numerical coverage).

The input directory is read-only for this script. DEVELOPMENT EVIDENCE ONLY: scripted mocks and
the deterministic B0, disposable smoke_v1; no model; not held-out.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import run_experiment_development as edev  # noqa: E402
import run_verification_development as vdev  # noqa: E402
from a01.domain.case import AdvisoryCase  # noqa: E402
from a01.domain.reference import ReferenceRecordV11  # noqa: E402
from a01.evaluation.metrics import METRIC_REGISTRY_VERSION, compute_all  # noqa: E402
from a01.evaluation.metrics_v11 import (  # noqa: E402
    METRIC_REGISTRY_VERSION_V11,
    compute_all_v11,
    numerical_coverage,
)
from a01.evaluation.scoring import SCORING_VERSION, RunScore, score_run  # noqa: E402
from a01.evaluation.scoring_v11 import SCORING_VERSION_V11, RunScoreV11, score_run_v11  # noqa: E402
from a01.experiments.artifacts import canonical_bytes  # noqa: E402
from a01.experiments.runner import project_for_scoring, read_attempts  # noqa: E402
from a01.verification.records import finalize  # noqa: E402

NOTICE = (
    "DEVELOPMENT EVIDENCE ONLY: historical P3.7 scripted-mock/B0 attempts on disposable "
    "smoke_v1 and hand-worked fixtures; no model invoked; not held-out; rescored into separate "
    "versioned outputs; historical outputs unchanged"
)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write(path: Path, rows: list[dict[str, Any]]) -> str:
    body = b"".join(canonical_bytes(r) + b"\n" for r in rows)
    path.write_bytes(body)
    return _sha(body)


def _metric_rows(values: Any) -> dict[str, Any]:
    return {v.metric_id: v.model_dump(mode="json") for v in values}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--attempts-dir", type=Path, required=True)
    ap.add_argument("--smoke-root", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    attempts_before = (args.attempts_dir / "attempts.jsonl").read_bytes()
    historical_eval = (args.attempts_dir / "evaluation.jsonl").read_bytes()
    arts = read_attempts(args.attempts_dir)  # integrity verified before any reference is read
    c2, c1 = vdev.contracts()
    data = edev.items(args.smoke_root)
    refs: dict[str, ReferenceRecordV11] = {}
    for art in arts:
        cid = art.identity.request_id
        if cid not in refs:
            case = AdvisoryCase.model_validate_json(data[cid][0])
            refs[cid] = vdev.references(case, data[cid][1], c2, c1)[0]

    old: list[tuple[Any, RunScore]] = []
    new: list[tuple[Any, RunScoreV11]] = []
    for art in arts:
        record = art.finalized.record
        projected = finalize(project_for_scoring(record))
        ref = refs[art.identity.request_id]
        old.append((art, score_run(projected, ref)))
        new.append((art, score_run_v11(projected, ref, record.delivery_attribution)))

    # historical reproduction: 1.0 scores equal the stored P3.7 evaluation, line by line
    stored = {
        row["attempt_id"]: row["score"]
        for row in (json.loads(x) for x in historical_eval.decode().splitlines() if x)
    }
    mismatches = [
        a.identity.attempt_id
        for a, s in old
        if stored.get(a.identity.attempt_id) != s.model_dump(mode="json")
    ]

    configs = sorted({a.identity.configuration_id for a, _ in old})
    out_old, out_new = args.out / "scoring_1_0", args.out / "scoring_1_1"
    out_old.mkdir(parents=True, exist_ok=True)
    out_new.mkdir(parents=True, exist_ok=True)

    def row(art: Any, score: Any) -> dict[str, Any]:
        return {
            "attempt_id": art.identity.attempt_id,
            "request_id": art.identity.request_id,
            "configuration_id": art.identity.configuration_id,
            "score": score.model_dump(mode="json"),
        }

    sha_old = _write(out_old / "evaluation.jsonl", [row(a, s) for a, s in old])
    sha_new = _write(out_new / "evaluation.jsonl", [row(a, s) for a, s in new])
    m_old = {c: _metric_rows(compute_all([s for a, s in old if a.identity.configuration_id == c]))
             for c in configs}  # fmt: skip
    m_new = {c: _metric_rows(compute_all_v11(
        [s for a, s in new if a.identity.configuration_id == c])) for c in configs}  # fmt: skip
    (out_old / "metrics.json").write_bytes(canonical_bytes(m_old) + b"\n")
    (out_new / "metrics.json").write_bytes(canonical_bytes(m_new) + b"\n")

    short = [
        (a, s0, s1)
        for (a, s0), (_, s1) in zip(old, new, strict=True)
        if a.finalized.record.execution.response_origin == "EXTERNAL_SHORT_CIRCUIT"
    ]
    ordinal_met10 = [
        (a, s0, s1)
        for (a, s0), (_, s1) in zip(old, new, strict=True)
        if s0.utility_mode != "FIXED_POINT_UTILITY"
        and s0.representation.abstraction_loss is not None
    ]
    coverage = {
        c: numerical_coverage([s for a, s in new if a.identity.configuration_id == c]).model_dump(
            mode="json"
        )
        for c in configs
    }

    def pick(metrics: dict[str, Any], ids: tuple[str, ...]) -> dict[str, Any]:
        return {
            m: {k: metrics[m][k] for k in ("numerator", "denominator", "value", "status")}
            for m in ids
            if m in metrics
        }

    summary = {
        "notice": NOTICE,
        "input_attempts_sha256": _sha(attempts_before),
        "input_historical_evaluation_sha256": _sha(historical_eval),
        "attempts": len(arts),
        "requests": len(refs),
        "versions": {
            "scoring_1_0": [SCORING_VERSION, METRIC_REGISTRY_VERSION],
            "scoring_1_1": [SCORING_VERSION_V11, METRIC_REGISTRY_VERSION_V11],
        },
        "historical_reproduction_mismatches": mismatches,
        "outputs": {
            "scoring_1_0/evaluation.jsonl": sha_old,
            "scoring_1_1/evaluation.jsonl": sha_new,
        },
        "short_circuit_records": [
            {
                "attempt_id": a.identity.attempt_id,
                "condition": a.finalized.record.execution.short_circuit.condition_id,
                "frozen_origin": s0.delivered_origin,
                "delivery_attribution": s1.delivery_attribution,
                "delivered_status": s0.delivered.status.value if s0.delivered.status else None,
                "delivered_correct": s0.delivered.selection_correct,
            }
            for a, s0, s1 in short
        ],
        "ordinal_met10_records_1_0": [
            {
                "attempt_id": a.identity.attempt_id,
                "utility_mode": s0.utility_mode,
                "abstraction_loss_1_0": s0.representation.abstraction_loss,
                "abstraction_status_1_1": s1.abstraction_status,
                "abstraction_loss_1_1": s1.abstraction_loss,
            }
            for a, s0, s1 in ordinal_met10
        ],
        "ordinal_met10_requests": sorted({a.identity.request_id for a, _, _ in ordinal_met10}),
        "met05_met10_by_configuration": {
            c: {
                "1.0": pick(m_old[c], ("MET05d", "MET05S", "MET05V", "MET10")),
                "1.1": pick(m_new[c], ("MET05d", "MET05S", "MET05E", "MET05V", "MET10")),
            }
            for c in configs
        },
        "numerical_coverage_1_1": coverage,
        "attribution_counts": dict(Counter(s.delivery_attribution for _, s in new)),
    }
    (args.out / "summary.json").write_bytes(canonical_bytes(summary) + b"\n")
    if (args.attempts_dir / "attempts.jsonl").read_bytes() != attempts_before:
        raise SystemExit("input attempts changed")  # pragma: no cover - defensive
    if (args.attempts_dir / "evaluation.jsonl").read_bytes() != historical_eval:
        raise SystemExit("historical evaluation changed")  # pragma: no cover - defensive
    print(json.dumps(summary, indent=1, sort_keys=True))
    return 1 if mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
