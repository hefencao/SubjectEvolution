from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from studies.knowledge_compositional_donor_conditional_ef_representation_panel_v1 import contract
from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import classify_d, consistent_hidden_hypotheses

EPS = 1.0e-8


def atomic_json(path: Path, value: Any) -> None:
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".partial", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def _pair_key(arm: dict[str, Any]) -> str:
    key = str(arm["readout_key"])
    if key.endswith(":intact"):
        return key[: -len(":intact")]
    if key.endswith(":cut"):
        return key[: -len(":cut")]
    raise ValueError(f"post readout key lacks intact/cut suffix: {key}")


def observation_surface(arm: dict[str, Any]) -> dict[str, Any]:
    obs = arm["observation"]
    return {
        "partner_entity_ids": [int(x) for x in obs["partner_entity_ids"]],
        "partner_mask": [bool(x) for x in obs["partner_mask"]],
        "partner_energy": [float(x) for x in obs["partner_energy"]],
    }


def summarize_pre(arms: list[dict[str, Any]]) -> dict[str, Any]:
    evaluable = bool(arms) and all(bool(a["opportunity"]) for a in arms)
    competence = evaluable and all(bool(a["correct_world_outcome"]) for a in arms)
    return {
        "arm_count": len(arms),
        "evaluable": evaluable,
        "competence": competence,
        "opportunity_count": sum(bool(a["opportunity"]) for a in arms),
    }


def summarize_post(arms: list[dict[str, Any]]) -> dict[str, Any]:
    intact = {_pair_key(a): a for a in arms if not bool(a["cut"])}
    cut = {_pair_key(a): a for a in arms if bool(a["cut"])}
    same_keys = bool(intact) and set(intact) == set(cut)
    pair_rows: list[dict[str, Any]] = []
    if same_keys:
        for key in sorted(intact):
            a, b = intact[key], cut[key]
            surface_a, surface_b = observation_surface(a), observation_surface(b)
            surface_exact = surface_a == surface_b
            opportunity_exact = bool(a["opportunity"]) and bool(b["opportunity"])
            pair_rows.append({
                "pair_key": key,
                "observation_surface_exact": surface_exact,
                "both_opportunity": opportunity_exact,
                "intact_correct": bool(a["correct_world_outcome"]),
                "cut_correct": bool(b["correct_world_outcome"]),
            })
    evaluable = same_keys and bool(pair_rows) and all(x["observation_surface_exact"] and x["both_opportunity"] for x in pair_rows)
    intact_competence = evaluable and all(x["intact_correct"] for x in pair_rows)
    cut_competence = evaluable and all(x["cut_correct"] for x in pair_rows)
    causal_competence = intact_competence and not cut_competence
    carrier_flags: list[bool] = []
    if evaluable and causal_competence:
        for key in sorted(intact):
            a, b = intact[key], cut[key]
            ta = np.asarray(a.get("token_capture", {}).get("token", []), dtype=np.float64)
            tb = np.asarray(b.get("token_capture", {}).get("token", []), dtype=np.float64)
            carrier_flags.append(bool(
                a.get("token_capture", {}).get("emitted", False)
                and ta.shape == (24,)
                and tb.shape == (24,)
                and np.any(np.abs(ta) > EPS)
                and np.any(np.abs(ta - tb) > EPS)
            ))
    carrier = bool(carrier_flags) and all(carrier_flags)
    return {
        "arm_count": len(arms),
        "pair_count": len(pair_rows),
        "pair_keys_exact": same_keys,
        "pairs": pair_rows,
        "evaluable": evaluable,
        "intact_competence": intact_competence,
        "cut_competence": cut_competence,
        "causal_competence": causal_competence,
        "competence_linked_carrier": carrier,
    }


def assess_unit(raw: dict[str, Any]) -> dict[str, Any]:
    if raw.get("schema") != contract.RAW_UNIT_SCHEMA or raw.get("status") != "FINAL_RAW_COMPLETE":
        raise ValueError("assessor requires final raw unit")
    pre = summarize_pre(raw["pretraining_readout"])
    post = summarize_post(raw["posttraining_readout"])
    history = [tuple((int(r["attempt"][0]), bool(r["attempt"][1]))) for r in raw["training_records"] if r.get("attempt") is not None]
    hypotheses = consistent_hidden_hypotheses(tuple(history))
    learning_write = raw["learned_state_entry"]["sha256"] != raw["learned_state_post"]["sha256"]
    if not pre["evaluable"] or not post["evaluable"]:
        outcome = contract.OUTCOMES[0]
    else:
        outcome = classify_d(
            pretraining_heldout_competence=bool(pre["competence"]),
            consistent_hidden_hypothesis_count=len(hypotheses),
            learning_write=learning_write,
            causal_heldout_competence=bool(post["causal_competence"]),
            competence_linked_carrier=bool(post["competence_linked_carrier"]),
        )
    candidate_ticks = sum(r.get("candidate") is not None for r in raw["training_records"])
    routed_ticks = sum(bool(r.get("intent", {}).get("candidate_route")) for r in raw["training_records"])
    result = {
        "source_ordinal": int(raw["source_ordinal"]),
        "source_descriptor": raw["source_descriptor"],
        "task": str(raw["task"]),
        "task_seed": int(raw["task_seed"]),
        "outcome": outcome,
        "pretraining": pre,
        "posttraining": post,
        "consistent_hidden_hypotheses": list(map(int, hypotheses)),
        "experience_identifiability_count": len(hypotheses),
        "identifying_experience": len(hypotheses) == 1,
        "learning_write": bool(learning_write),
        "training_attempt_count": len(history),
        "candidate_emission_ticks": int(candidate_ticks),
        "candidate_routed_intent_ticks": int(routed_ticks),
        "structural_nonempty": int(raw["graph_at_task_entry"]["expressed_nodes"]) > 0,
        "raw_canonical_sha256": raw["canonical_sha256"],
    }
    if outcome not in contract.OUTCOMES:
        raise ValueError(f"unknown D outcome: {outcome}")
    return result


def _load_verified_raw(panel: dict[str, Any], item: dict[str, Any]) -> dict[str, Any]:
    path = Path(item["path"])
    if not path.is_file() or contract.file_sha256(path) != item["sha256"]:
        raise ValueError(f"raw file drift: {path}")
    raw = json.loads(path.read_text())
    unsigned = {k: v for k, v in raw.items() if k != "canonical_sha256"}
    if contract.canonical_sha256(unsigned) != raw.get("canonical_sha256"):
        raise ValueError(f"raw canonical drift: {path}")
    return raw


def assess() -> dict[str, Any]:
    contract.verify_target(require_result_root_absent=False)
    panel_path = contract.RESULT_ROOT / "raw_panel.json"
    if not panel_path.is_file():
        raise RuntimeError("final raw panel is absent; assessor cannot run")
    panel = json.loads(panel_path.read_text())
    if panel.get("schema") != contract.PANEL_SCHEMA or panel.get("status") != "FINAL_RAW_PANEL_COMPLETE_UNASSESSED":
        raise RuntimeError("assessor requires complete unassessed raw panel")
    if len(panel["finals"]) != 16 or int(panel["logical_task_step_calls"]) != contract.TOTAL_STEP_BUDGET:
        raise RuntimeError("raw panel completeness/budget drift")
    units = [assess_unit(_load_verified_raw(panel, item)) for item in panel["finals"]]
    if len({(x["source_ordinal"], x["task"]) for x in units}) != 16:
        raise RuntimeError("assessment unit identity collision")
    histograms: dict[str, dict[str, int]] = {}
    descriptive: dict[str, Any] = {}
    for task in ("E", "F"):
        xs = [x for x in units if x["task"] == task]
        if len(xs) != contract.SOURCE_COUNT:
            raise RuntimeError(f"{task} denominator drift")
        histograms[task] = {name: sum(x["outcome"] == name for x in xs) for name in contract.OUTCOMES}
        descriptive[task] = {
            "denominator": len(xs),
            "non_D0R": sum(x["outcome"] != contract.OUTCOMES[0] for x in xs),
            "structural_nonempty": sum(x["structural_nonempty"] for x in xs),
            "candidate_positive": sum(x["candidate_emission_ticks"] > 0 for x in xs),
            "identifying": sum(x["identifying_experience"] for x in xs),
            "write_positive": sum(x["learning_write"] for x in xs),
            "D2": sum(x["outcome"] == contract.OUTCOMES[-1] for x in xs),
            "conditional_counts_are_descriptive_only": True,
        }
        if sum(histograms[task].values()) != contract.SOURCE_COUNT:
            raise RuntimeError(f"{task} typed histogram does not retain full denominator")
    unsigned = {
        "schema": contract.ASSESSMENT_SCHEMA,
        "status": "FORMAL_D_RAW_ASSESSMENT_COMPLETE_SOURCE_REVIEW_NEXT",
        "target_canonical_sha256": panel["target_canonical_sha256"],
        "raw_panel_sha256": contract.file_sha256(panel_path),
        "primary_full_denominator_histograms": histograms,
        "descriptive_decomposition": descriptive,
        "units": sorted(units, key=lambda x: (x["source_ordinal"], x["task"])),
        "D0R_rule": "pre heldout surface missing OR any post intact/cut pair lacks opportunity OR paired ordinary observation surfaces differ exactly => D0R before all learning/competence typing",
        "numeric_source_inclusion_support_floor": None,
        "source_replacement_or_extra_readout": False,
        "claim_boundary": "D-only donor source-health. D2 does not establish receiver-portable semantics or authorize transfer/composition without a separate source-first review.",
    }
    return {**unsigned, "canonical_sha256": contract.canonical_sha256(unsigned)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=contract.RESULT_ROOT / "assessment.json")
    args = ap.parse_args()
    if args.output.exists():
        raise RuntimeError("formal assessment already exists; reassessment overwrite is forbidden")
    value = assess()
    atomic_json(args.output, value)
    print(json.dumps({
        "status": value["status"],
        "histograms": value["primary_full_denominator_histograms"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
