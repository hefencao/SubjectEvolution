"""Independent raw-only assessment for the SUBJECT-NN-R5 stage-b panel.

Re-evaluates every gate from the raw per-seed records without importing any
runner logic or trusting its gate block.  Development-level only; fresh
formal seeds stay unauthorized until canonical target freeze.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

INTENT_A = 0
INTENT_B = 1
G5M_EPISODES = 12
CORE_GATES = (
    "G1_learning_occurred",
    "G2_ordinal_reduction",
    "G3_B_reversal_recovery",
    "G4_permutation_preserved",
    "G5_selective_damage",
)


def assess_record(record: dict) -> dict:
    arms = record["arms"]
    intact = arms["intact"]
    probe = intact["heldout_probe"]

    g1 = (
        intact["consumed_units"] > 0
        and intact["bindings_total"] > 0
        and intact["bindings_matched"] == intact["bindings_total"]
        and any(intent == INTENT_B for intent in intact["first_intents"])
    )
    g2 = bool(
        probe["ordinal"] is not None
        and probe["ordinal"] < intact["ordinal_baseline"]
        and sum(1 for v in intact["ordinals"] if v is not None and v == 1) >= 3
    )

    rprobe = arms["B-reversal"]["heldout_probe"]
    g3 = bool(
        rprobe["reversal"]
        and (
            (rprobe["first_intent"] == INTENT_A and rprobe["ordinal"] is not None)
            or (rprobe["ordinal"] is not None and rprobe["ordinal"] > 1)
        )
    )

    permuted = arms["relation-permutation"]
    g4 = bool(
        permuted["bindings_total"] > 0
        and permuted["bindings_matched"] == permuted["bindings_total"]
        and permuted["heldout_probe"]["ordinal"] is not None
    )

    credit_cut = arms["credit-cut"]
    memory_cut = arms["memory-cut"]
    g5_credit = bool(
        probe["ordinal"] == 1
        and (
            credit_cut["heldout_probe"]["ordinal"] is None
            or credit_cut["heldout_probe"]["ordinal"] > 1
        )
    )
    # G5M block: arena evidence is the only viability source; intact and
    # credit-cut complete every one-step episode, memory-cut completes none.
    g5_memory = bool(
        arms["intact"]["g5m"]["completed_count"] == G5M_EPISODES
        and memory_cut["g5m"]["completed_count"] == 0
        and credit_cut["g5m"]["completed_count"] == G5M_EPISODES
    )
    return {
        "seed": int(record["seed"]),
        "gates": {
            "G1_learning_occurred": bool(g1),
            "G2_ordinal_reduction": g2,
            "G3_B_reversal_recovery": g3,
            "G4_permutation_preserved": g4,
            "G5_credit_cut_direction": g5_credit,
            "G5_memory_cut_direction": g5_memory,
            "G5_selective_damage": bool(g5_credit and g5_memory),
        },
        "supported": all(
            bool(g)
            for name, g in {
                "G1_learning_occurred": g1,
                "G2_ordinal_reduction": g2,
                "G3_B_reversal_recovery": g3,
                "G4_permutation_preserved": g4,
                "G5_selective_damage": bool(g5_credit and g5_memory),
            }.items()
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--records-root", required=True)
    args = parser.parse_args()
    root = Path(args.records_root)
    seeds = sorted(int(p.stem.split("_")[1]) for p in root.glob("seed_*.json"))
    assessments = []
    for seed in seeds:
        record = json.loads((root / f"seed_{seed}.json").read_text(encoding="utf-8"))
        if record.get("schema") != "se-subject-vm-r5-stage-b-record-v2":
            raise SystemExit(f"unexpected record schema for seed {seed}")
        assessments.append(assess_record(record))
    report = {
        "schema": "se-subject-vm-r5-stage-b-independent-assessment-v1",
        "assessments": assessments,
        "all_supported": all(a["supported"] for a in assessments),
        "per_gate_all_seeds": {
            gate: all(a["gates"][gate] for a in assessments) for gate in CORE_GATES
        },
        "partial_gate_status": {
            gate: all(a["gates"][gate] for a in assessments)
            for gate in ("G5_credit_cut_direction", "G5_memory_cut_direction")
        },
    }
    out = root / "independent_assessment.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"all_supported": report["all_supported"], **report["per_gate_all_seeds"]}))


if __name__ == "__main__":
    main()
