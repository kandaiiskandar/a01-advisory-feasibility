"""Generate docs/review/HUMAN_REVIEW_PACKET.md (A009 s.13). Deterministic; no evaluator output.

The packet is assembled from the committed, reviewed-by-nobody sources: the T0 rule register,
the reason-code register, the rendering templates (EN/MS), SYN-EXPIRY/1, the metric register
denominators, the CFB-1.1 definitions, two representative fixture cases rendered as T0 and T1
solver text by the actual transformation, and delivered-output examples from the frozen P3.5
example records. Every review decision is NOT_REVIEWED: Claude's own checks are not human review.

Usage: ``python scripts/build_human_review_packet.py [--check]``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "docs" / "review" / "HUMAN_REVIEW_PACKET.md"
IMPL = ROOT / "docs" / "implementation"
DECISIONS = "ACCEPT / CORRECTION_REQUIRED / UNCERTAIN / NOT_REVIEWED"
CASES = (
    ("tests/fixtures/p3_1_r1/case_governance_caution_v2.json", "governance caution"),
    ("tests/fixtures/p3_2/case_d05_3_utility.json", "D05.3 utility"),
)


def _section(path: Path, start: str, stop: str | None) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    i = next(n for n, x in enumerate(lines) if x.startswith(start))
    j = next(
        (n for n in range(i + 1, len(lines)) if stop and lines[n].startswith(stop)), len(lines)
    )
    return lines[i + 1 : j]


def _demote(lines: list[str]) -> list[str]:
    """Embedded headings become level-4 so the packet's own outline stays intact."""
    return ["#### " + x.lstrip("#").strip() if x.startswith("#") else x for x in lines]


def _table_with_decision(rows: list[str], keep: int | None = None) -> list[str]:
    """Copy a Markdown table, optionally keeping the first ``keep`` columns, and add the
    review columns."""
    out = []
    for line in rows:
        if not line.startswith("|"):
            continue
        cells = (
            line.strip().strip("|").split(" | ") if " | " in line else line.strip("|").split("|")
        )
        cells = cells[:keep] if keep else cells
        if set("".join(cells)) <= set("-| "):
            out.append("|" + "---|" * (len(cells) + 2))
        elif not out:
            out.append(
                "| " + " | ".join(c.strip() for c in cells) + " | Decision | Reviewer note |"
            )
        else:
            out.append("| " + " | ".join(c.strip() for c in cells) + " | NOT_REVIEWED | |")
    return out


def _payloads() -> list[str]:
    from a01.domain.case import AdvisoryCase
    from a01.domain.contract import SyntheticContractSpec
    from a01.representations import load_config, transform

    contract_path = ROOT / "configs/contracts/sc_syn_fixture_v2.json"
    contract = SyntheticContractSpec.model_validate_json(contract_path.read_text(encoding="utf-8"))
    out: list[str] = []
    for rel, label in CASES:
        case = AdvisoryCase.model_validate_json((ROOT / rel).read_text(encoding="utf-8"))
        for rep in ("t0_v0_1.json", "t1_v0_1.json"):
            result = transform(case, contract, load_config(ROOT / "configs/representations" / rep))
            payload = result.payload
            text = "TRANSFORMATION REFUSED" if payload is None else (
                payload.narrative if payload.narrative is not None
                else json.dumps(payload.structured.model_dump(mode="json")  # type: ignore[union-attr]
                                , indent=1, ensure_ascii=False))  # fmt: skip
            out += [f"#### {case.case_id} ({label}) - {rep.split('_')[0].upper()}", "",
                    "Decision: NOT_REVIEWED. Reviewer note:", "",
                    "```text", text, "```", ""]  # fmt: skip
    return out


def _delivery_examples() -> list[str]:
    path = ROOT / "docs/reports/p3_5_examples/fixture_run_records.jsonl"
    out = ["| Run | Raw status | Delivered status | Origin | Template | English text | Decision | "
           "Reviewer note |", "|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for line in path.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)["record"]
        proposal = rec["parse_result"].get("proposal") or {}
        d = rec["delivered"]
        english = next(
            (r["text"] for r in d.get("renderings", []) if r["language"] == "en"), "(no rendering)"
        ).replace("|", "/")
        out.append(f"| `{rec['binding']['run_id']}` | {proposal.get('status', 'NOT_PARSED')} | "
                   f"{d['status']} | {d['origin']} | {d.get('template_id') or '-'} | {english} | "
                   "NOT_REVIEWED | |")  # fmt: skip
    return out


def build() -> str:
    t0 = _section(IMPL / "T0_SEMANTIC_REVIEW.md", "## 2. Rule-relation register", "A test checks")
    reasons = _section(IMPL / "REASON_CODE_REGISTER.md", "## 3. Register", "## 4.")
    templates = _section(IMPL / "SCOPE_PRESERVING_RENDERING.md", "## 2. Template", "## 3.")
    expiry = _section(IMPL / "VERIFIER_PROTOCOL.md", "## 3. Output expiry", "## 4.")
    metrics = _section(IMPL / "METRIC_REGISTER.md", "## 5. Register", "## 6.")
    cfb = _section(IMPL / "COUNTERFACTUAL_BINDING_PROTOCOL_V1_1.md", "## 2. Per-recommendation",
                   "## 4.")  # fmt: skip
    lines = [
        "# Human review packet (A009 s.13)",
        "",
        "> **Generated** by `scripts/build_human_review_packet.py` from committed sources; do "
        "not edit the tables by hand: record decisions in a reviewed copy and cite this file's "
        "commit.",
        "> **Status: NOT_REVIEWED throughout.** Claude's tests, mutation checks and self-review "
        "are NOT human review. ARTIFICIAL synthetic task; not operational maritime advice.",
        "",
        f"Allowed decisions per item: {DECISIONS}. Pass 4 readiness requires that every item "
        "below is ACCEPT or has a recorded correction (see `PASS_4_READINESS_REGISTER.md`).",
        "",
        "Reviewer: ____  Date: ____  Independence from the implementation: ____",
        "",
        "## 1. T0 rule meanings (44; `T0_SEMANTIC_REVIEW.md` s.2)",
        "",
        *_table_with_decision(t0, keep=4),
        "",
        "## 2. Representative cases: actual T0 and T1 solver text",
        "",
        "Check that each text states the T0 rules faithfully and that T1 preserves the decision-"
        "relevant content without hints or protected information.",
        "",
        *_payloads(),
        "## 3. Reason predicates (`A01-REASON-1.0`)",
        "",
        *_table_with_decision(reasons, keep=7),
        "",
        "## 4. Rendering templates EN/MS (`A01-RENDER-1.0`; seven derivable scopes)",
        "",
        "Malay wording needs a fluent reviewer; scope must not be widened by the text.",
        "",
        *_table_with_decision(templates),
        "",
        "## 5. `SYN-EXPIRY/1` (artificial; `VERIFIER_PROTOCOL.md` s.3)",
        "",
        *_demote(expiry),
        "",
        "Decision: NOT_REVIEWED. Reviewer note:",
        "",
        "## 6. Metric denominators (`A01-METRICS-1.0`)",
        "",
        *_table_with_decision(metrics, keep=7),
        "",
        "## 7. Counterfactual binding definitions (`A01-CFB-1.1`)",
        "",
        *_demote(cfb),
        "",
        "Decision: NOT_REVIEWED. Reviewer note:",
        "",
        "## 8. Delivered-output examples (frozen P3.5 fixture records)",
        "",
        *_delivery_examples(),
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    text = build()
    if args.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("review packet up to date" if ok else "review packet STALE")
        return 0 if ok else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
