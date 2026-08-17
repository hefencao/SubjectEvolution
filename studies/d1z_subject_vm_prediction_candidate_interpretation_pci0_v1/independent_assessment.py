"""Independent raw-record assessor for PRED-CI0.

This assessor does not import the experiment implementation.  It recomputes
all scientific gates from target constants and raw numeric/state fields.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def _sha(payload: dict) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def _canonical_sha(payload: dict) -> str:
    return _sha(payload)


def _prediction(context: list[float], action: int, target: dict) -> float:
    relation = target["prediction_relation_structured"]
    weights = [float(x) for x in relation["context_weights"]]
    offsets = relation["action_offsets"]
    return weights[0] * float(context[0]) + weights[1] * float(context[1]) + float(offsets[str(int(action))])


def _graph_sign(seed: int) -> float:
    return 1.0 if int(seed) % 2 else -1.0


def _interpret(context: list[float], fact: float, seed: int, target: dict) -> float:
    relation = target["interpretation_relation_structured"]
    coordinate = int(relation["context_coordinate"])
    return _graph_sign(seed) * (
        float(relation["context_gate"]) * float(context[coordinate])
        + float(relation["candidate_fact_gate"]) * float(fact)
    )


def _values_equal(a: dict, b: dict) -> bool:
    # Raw snapshots carry dtype/shape/value triples for every storage and
    # prediction-owner array.  Equality is therefore independently recomputed
    # from the recorded state rather than trusting an experiment boolean.
    return a == b


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--input-root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    target_path = Path(args.target)
    target = json.loads(target_path.read_text(encoding="utf-8"))
    canonical = str(target.get("canonical_sha256", ""))
    body = {k: v for k, v in target.items() if k != "canonical_sha256"}
    if _canonical_sha(body) != canonical:
        raise ValueError("PRED-CI0 independent target canonical SHA mismatch")
    p = target["parameters"]
    raw = Path(args.input_root)
    assessed = []
    for seed in target["development_seeds"]:
        record = json.loads((raw / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _sha(record) != digest:
            raise ValueError(f"PRED-CI0 record SHA mismatch {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != canonical or int(record["seed"]) != int(seed):
            raise ValueError("PRED-CI0 record identity mismatch")
        context = [float(x) for x in record["heldout_context"]]
        probe = record["probe"]
        permuted = record["permuted_probe"]
        candidates = [float(probe["candidate_values"][a][int(target["target_fact_index"])]) for a in (0, 1)]
        expected_candidates = [_prediction(context, a, target) for a in (0, 1)]
        interpretations = [float(probe["interpretation"][a]) for a in (0, 1)]
        expected_interpretations = [_interpret(context, candidates[a], int(seed), target) for a in (0, 1)]
        flipped = [float(probe["context_counterfactual"][a]) for a in (0, 1)]
        swapped = [float(probe["swapped_fact_interpretation"][a]) for a in (0, 1)]
        only0 = [float(x) for x in probe["a0_only"]]
        only1 = [float(x) for x in probe["a1_only"]]
        perm_interp = [float(permuted["interpretation"][a]) for a in (0, 1)]
        fact_cut = [float(x) for x in probe["fact_cut"]]
        mod_cut = [float(x) for x in probe["modulation_cut"]]
        context_cut = [float(x) for x in probe["context_cut"]]
        expected_weights = [0.5, 0.25, -0.5, 0.5]
        weights = [float(x) for x in record["intact_semantic_weights"]]
        gates = {
            "trained_prediction_weights": max(abs(weights[i] - expected_weights[i]) for i in range(4)) <= float(p["trained_weight_abs_error_max"]),
            "heldout_candidate_accuracy": max(abs(candidates[i] - expected_candidates[i]) for i in range(2)) <= float(p["candidate_max_abs_error"]),
            "interpretation_accuracy": max(abs(interpretations[i] - expected_interpretations[i]) for i in range(2)) <= float(p["interpretation_max_abs_error"]),
            "context_counterfactual_effect": min(abs(flipped[i] - interpretations[i]) for i in range(2)) >= float(p["context_counterfactual_effect_min"]),
            "fact_identity_not_action_label": max(abs(swapped[0] - interpretations[1]), abs(swapped[1] - interpretations[0])) <= float(p["permutation_abs_diff_max"]),
            "candidate_set_independence": abs(only0[0] - interpretations[0]) <= float(p["permutation_abs_diff_max"]) and abs(only1[1] - interpretations[1]) <= float(p["permutation_abs_diff_max"]) and all(x == 0.0 for x in only0[1:]) and only1[0] == 0.0 and all(x == 0.0 for x in only1[2:]),
            "physical_action_slot_invariance": max(abs(interpretations[i] - perm_interp[i]) for i in range(2)) <= float(p["permutation_abs_diff_max"]),
            "fact_route_cut": max(abs(x) for x in fact_cut) <= float(p["cut_abs_max"]) and not any(bool(x) for x in probe["fact_cut_routed"]),
            "modulation_gate_cut": max(abs(x) for x in mod_cut) <= float(p["cut_abs_max"]),
            "context_cut_matches_fact_only": max(abs(context_cut[i] - _graph_sign(int(seed)) * candidates[i]) for i in range(2)) <= float(p["interpretation_max_abs_error"]),
            "live_state_exact": _values_equal(probe["live_before"], probe["live_after"]) and _values_equal(permuted["live_before"], permuted["live_after"]),
            "action_isolated": all(float(x) == 0.0 for x in probe["action_potentials"]) and all(float(x) == 0.0 for x in permuted["action_potentials"]),
            "heldout_zero_direct_samples": int(record["heldout_direct_outcome_samples"]) == 0,
        }
        gates = {name: bool(value) for name, value in gates.items()}
        assessed.append({
            "seed": int(seed),
            "heldout_fold": int(record["heldout_fold"]),
            "gates": gates,
            "supported": all(gates.values()),
            "max_candidate_error": max(abs(candidates[i] - expected_candidates[i]) for i in range(2)),
            "max_interpretation_error": max(abs(interpretations[i] - expected_interpretations[i]) for i in range(2)),
            "context_effect_min": min(abs(flipped[i] - interpretations[i]) for i in range(2)),
        })
    report = {
        "schema": "se-subject-vm-pred-ci0-independent-assessment-v1",
        "target_sha256": canonical,
        "record_count": len(assessed),
        "supported_seeds": sum(bool(x["supported"]) for x in assessed),
        "all_gates": all(bool(x["supported"]) for x in assessed),
        "failed_seeds": [x["seed"] for x in assessed if not x["supported"]],
        "assessed": assessed,
    }
    report["assessment_sha256"] = _sha(report)
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "OK",
        "supported_seeds": report["supported_seeds"],
        "all_gates": report["all_gates"],
        "assessment_sha256": report["assessment_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
