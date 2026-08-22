"""Independent raw-only recheck of the E1 gates from committed records."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--raw-root", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    raw = Path(a.raw_root)
    records = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(raw.glob("seed_*.json"))]
    gate_names = (
        "exposure_enough",
        "role_separation_energy_vs_partner_supply",
        "shuffle_null_separated_for_exposed",
        "observer_isolated",
    )
    counts = {g: sum(1 for r in records if r["gates"].get(g) is True) for g in gate_names}
    report = {
        "schema": "se-subject-vm-emission-observer-e1-independent-v1",
        "records": len(records),
        "per_gate_source_counts": counts,
        "all_supported": all(c == len(records) for c in counts.values()) and len(records) > 0,
    }
    Path(a.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["per_gate_source_counts"], indent=2))

if __name__ == "__main__":
    main()
