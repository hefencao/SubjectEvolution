from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from se.policy import Action
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v2 import contract
from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import (
    classify_d,
    consistent_hidden_hypotheses,
)

EPS = 1.0e-8


def atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=path.name + ".", suffix=".partial", dir=path.parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def _pair_key(arm: dict[str, Any]) -> str:
    key = str(arm["readout_key"])
    for suffix in (":intact", ":cut"):
        if key.endswith(suffix):
            return key[: -len(suffix)]
    raise ValueError(f"post readout key lacks intact/cut suffix: {key}")


def _neutral_surface(arm: dict[str, Any]) -> dict[str, Any]:
    observation = arm["observation"]
    records = arm["field"]["records"]
    return {
        "partner_entity_ids": [int(value) for value in observation["partner_entity_ids"]],
        "partner_mask": [bool(value) for value in observation["partner_mask"]],
        "partner_energy": [float(value) for value in observation["partner_energy"]],
        "reference_descriptors_by_entity": sorted(
            [
                {
                    "entity_id": int(item["entity_id"]),
                    "descriptor": [float(value) for value in item["descriptor"]],
                }
                for item in records
            ],
            key=lambda item: item["entity_id"],
        ),
    }


def _surface_evaluable(arm: dict[str, Any], task: str) -> bool:
    records = arm["field"]["records"]
    expected = 1 if task == "E" else 4
    return len(records) == expected and len({int(item["entity_id"]) for item in records}) == expected


def summarize_pre(arms: list[dict[str, Any]], task: str) -> dict[str, Any]:
    expected = 1 if task == "E" else 4
    evaluable = len(arms) == expected and all(_surface_evaluable(arm, task) for arm in arms)
    competence = evaluable and all(bool(arm["correct_world_outcome"]) for arm in arms)
    return {
        "arm_count": len(arms),
        "expected_arm_count": expected,
        "evaluable": evaluable,
        "competence": competence,
        "field_applied_count": sum(bool(arm["field"]["applied"]) for arm in arms),
        "correct_count": sum(bool(arm["correct_world_outcome"]) for arm in arms),
    }


def summarize_post(arms: list[dict[str, Any]], task: str) -> dict[str, Any]:
    intact = {_pair_key(arm): arm for arm in arms if not bool(arm["cut"])}
    cut = {_pair_key(arm): arm for arm in arms if bool(arm["cut"])}
    expected_pairs = 1 if task == "E" else 4
    same_keys = len(intact) == len(cut) == expected_pairs and set(intact) == set(cut)
    pairs: list[dict[str, Any]] = []
    if same_keys:
        for key in sorted(intact):
            intact_arm = intact[key]
            cut_arm = cut[key]
            surface_exact = _neutral_surface(intact_arm) == _neutral_surface(cut_arm)
            both_evaluable = _surface_evaluable(intact_arm, task) and _surface_evaluable(cut_arm, task)
            pairs.append(
                {
                    "pair_key": key,
                    "neutral_reference_and_observation_surface_exact": surface_exact,
                    "both_evaluable": both_evaluable,
                    "intact_correct": bool(intact_arm["correct_world_outcome"]),
                    "cut_correct": bool(cut_arm["correct_world_outcome"]),
                }
            )
    evaluable = same_keys and all(
        pair["neutral_reference_and_observation_surface_exact"] and pair["both_evaluable"]
        for pair in pairs
    )
    intact_competence = evaluable and all(pair["intact_correct"] for pair in pairs)
    cut_competence = evaluable and all(pair["cut_correct"] for pair in pairs)
    causal_competence = intact_competence and not cut_competence
    carrier_flags: list[bool] = []
    if evaluable and causal_competence:
        for key in sorted(intact):
            intact_arm, cut_arm = intact[key], cut[key]
            intact_token = np.asarray(
                intact_arm.get("token_capture", {}).get("token", []), dtype=np.float64
            )
            cut_token = np.asarray(
                cut_arm.get("token_capture", {}).get("token", []), dtype=np.float64
            )
            carrier_flags.append(
                bool(
                    intact_arm.get("token_capture", {}).get("emitted", False)
                    and intact_token.shape == (24,)
                    and cut_token.shape == (24,)
                    and np.any(np.abs(intact_token) > EPS)
                    and np.any(np.abs(intact_token - cut_token) > EPS)
                )
            )
    competence_linked_carrier = bool(carrier_flags) and all(carrier_flags)
    return {
        "arm_count": len(arms),
        "pair_count": len(pairs),
        "expected_pair_count": expected_pairs,
        "pair_keys_exact": same_keys,
        "pairs": pairs,
        "evaluable": evaluable,
        "intact_competence": intact_competence,
        "cut_competence": cut_competence,
        "causal_competence": causal_competence,
        "competence_linked_carrier": competence_linked_carrier,
    }


def assess_unit(raw: dict[str, Any]) -> dict[str, Any]:
    if raw.get("schema") != contract.RAW_UNIT_SCHEMA or raw.get("status") != "FINAL_RAW_COMPLETE":
        raise ValueError("assessor requires a final raw unit")
    task = str(raw["task"])
    pre = summarize_pre(raw["pretraining_readout"], task)
    post = summarize_post(raw["posttraining_readout"], task)
    history = tuple(
        (int(record["attempt"][0]), bool(record["attempt"][1]))
        for record in raw["training_records"]
        if record.get("attempt") is not None
    )
    hypotheses = consistent_hidden_hypotheses(history)
    learning_write = raw["learned_state_entry"]["sha256"] != raw["learned_state_post"]["sha256"]
    if not pre["evaluable"] or not post["evaluable"]:
        outcome = contract.OUTCOMES[0]
    else:
        outcome = classify_d(
            pretraining_heldout_competence=bool(pre["competence"]),
            consistent_hidden_hypothesis_count=len(hypotheses),
            learning_write=bool(learning_write),
            causal_heldout_competence=bool(post["causal_competence"]),
            competence_linked_carrier=bool(post["competence_linked_carrier"]),
        )
    if outcome not in contract.OUTCOMES:
        raise ValueError(f"unknown D outcome: {outcome}")
    structured_applied_ticks = sum(
        bool(record.get("field", {}).get("applied")) for record in raw["training_records"]
    )
    share_ticks = sum(
        int(record.get("intent", {}).get("action", -1)) == int(Action.SHARE)
        for record in raw["training_records"]
    )
    return {
        "source_ordinal": int(raw["source_ordinal"]),
        "source_axis": str(raw["source_axis"]),
        "source_generation": int(raw["source_generation"]),
        "source_lineage_ordinal": int(raw["source_lineage_ordinal"]),
        "task": task,
        "task_seed": int(raw["task_seed"]),
        "outcome": outcome,
        "pretraining": pre,
        "posttraining": post,
        "consistent_hidden_hypotheses": list(map(int, hypotheses)),
        "experience_identifiability_count": len(hypotheses),
        "identifying_experience": len(hypotheses) == 1,
        "learning_write": bool(learning_write),
        "training_attempt_count": len(history),
        "structured_field_applied_ticks": int(structured_applied_ticks),
        "SHARE_action_ticks": int(share_ticks),
        "structural_nonempty": int(raw["graph_at_task_entry"]["expressed_nodes"]) > 0,
        "raw_canonical_sha256": raw["canonical_sha256"],
    }


def _load_verified_raw(item: dict[str, Any]) -> dict[str, Any]:
    path = Path(item["path"])
    if not path.is_file() or contract.file_sha256(path) != item["sha256"]:
        raise ValueError(f"raw file drift: {path}")
    raw = json.loads(path.read_text(encoding="utf-8"))
    unsigned = {key: value for key, value in raw.items() if key != "canonical_sha256"}
    if contract.canonical_sha256(unsigned) != raw.get("canonical_sha256"):
        raise ValueError(f"raw canonical drift: {path}")
    return raw


def assess() -> dict[str, Any]:
    contract.verify_target(require_result_root_absent=False)
    panel_path = contract.RESULT_ROOT / "raw_panel.json"
    if not panel_path.is_file():
        raise RuntimeError("final raw panel is absent; assessor cannot run")
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    if panel.get("schema") != contract.PANEL_SCHEMA or panel.get("status") != "FINAL_RAW_PANEL_COMPLETE_UNASSESSED":
        raise RuntimeError("assessor requires complete unassessed raw panel")
    if len(panel["finals"]) != 16 or int(panel["logical_task_step_calls"]) != contract.TOTAL_STEP_BUDGET:
        raise RuntimeError("raw panel completeness/budget drift")
    units = [assess_unit(_load_verified_raw(item)) for item in panel["finals"]]
    if len({(unit["source_ordinal"], unit["task"]) for unit in units}) != 16:
        raise RuntimeError("assessment unit identity collision")
    histograms: dict[str, dict[str, int]] = {}
    descriptive: dict[str, Any] = {}
    for task in ("E", "F"):
        selected = [unit for unit in units if unit["task"] == task]
        if len(selected) != contract.SOURCE_COUNT:
            raise RuntimeError(f"{task} denominator drift")
        histograms[task] = {
            name: sum(unit["outcome"] == name for unit in selected)
            for name in contract.OUTCOMES
        }
        if sum(histograms[task].values()) != contract.SOURCE_COUNT:
            raise RuntimeError(f"{task} typed histogram lost full denominator")
        descriptive[task] = {
            "denominator": len(selected),
            "non_D0R": sum(unit["outcome"] != contract.OUTCOMES[0] for unit in selected),
            "structural_nonempty": sum(unit["structural_nonempty"] for unit in selected),
            "field_applied_positive": sum(unit["structured_field_applied_ticks"] > 0 for unit in selected),
            "identifying": sum(unit["identifying_experience"] for unit in selected),
            "write_positive": sum(unit["learning_write"] for unit in selected),
            "D2": sum(unit["outcome"] == contract.OUTCOMES[-1] for unit in selected),
            "conditional_counts_are_descriptive_only": True,
        }
    unsigned: dict[str, Any] = {
        "schema": contract.ASSESSMENT_SCHEMA,
        "status": "FORMAL_D_RAW_ASSESSMENT_COMPLETE_SOURCE_REVIEW_NEXT",
        "target_canonical_sha256": panel["target_canonical_sha256"],
        "raw_panel_sha256": contract.file_sha256(panel_path),
        "primary_full_denominator_histograms": histograms,
        "descriptive_decomposition": descriptive,
        "units": sorted(units, key=lambda unit: (unit["source_ordinal"], unit["task"])),
        "D0R_rule": (
            "controlled neutral heldout reference surface missing or an intact/cut pair "
            "does not preserve the same ordinary observation + 6D reference descriptors"
        ),
        "numeric_source_inclusion_support_floor": None,
        "source_replacement_or_extra_readout": False,
        "claim_boundary": (
            "D-only source-conditioned donor representation. D2 does not establish "
            "natural source prevalence, horizontal transfer, G composition, fitness or Selection."
        ),
    }
    return {**unsigned, "canonical_sha256": contract.canonical_sha256(unsigned)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output", type=Path, default=contract.RESULT_ROOT / "assessment.json"
    )
    args = parser.parse_args()
    if args.output.exists():
        raise RuntimeError("formal assessment already exists; overwrite is forbidden")
    value = assess()
    atomic_json(args.output, value)
    print(
        json.dumps(
            {
                "status": value["status"],
                "histograms": value["primary_full_denominator_histograms"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
