"""P3.2 generator probe: invariant acceptance rate over master seeds 0..39 (attempt 0).

Diagnostic only (not a test): measures how often the constructive generator produces a case whose
family invariant, checked by the independent oracle, holds, and whose patterns are defined.
"""
import json, pathlib, sys
from collections import Counter
ROOT = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(ROOT))
from a01.generators.profiles import FAMILIES, INCOMPATIBLE, PROFILE_IDS
from a01.generators.synthetic import GenerationInfeasibleError, generate_case
from reference_oracle.exhaustive import evaluate_reference
from reference_oracle.family_invariants import check_family
contract = json.loads((ROOT / "configs/contracts/sc_syn_fixture_v2.json").read_text())
stats, failures = Counter(), Counter()
for master in range(40):
    for f in FAMILIES:
        for k in PROFILE_IDS:
            if (f, k) in INCOMPATIBLE:
                continue
            try:
                g = generate_case(f, k, master, 0)
            except GenerationInfeasibleError as exc:
                stats["infeasible"] += 1; failures[(f, k, str(exc)[:40])] += 1; continue
            r = evaluate_reference(g.case, contract, g.intent)
            ok, _ = check_family(f, r, g.case, g.intent)
            good = ok and r.outputs.pattern_status == "DEFINED"
            stats["accepted" if good else "rejected"] += 1
            if not good:
                failures[(f, k, "invariant" if not ok else r.outputs.pattern_status)] += 1
print(f"draws={sum(stats.values())} {dict(stats)}")
print(f"failures={failures.most_common(10)}")
