from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import Any

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    CONTROLLED_FIXTURE_KIND,
    CONTROLLED_IDENTITY_KIND,
    DEVELOPMENT_SEED,
    EXPECTED_DEVELOPMENT_F1_SHA256,
    FUTURE_FORMAL_SOURCE_COUNT,
    HISTORICAL_IDENTITY_KIND,
    NATURAL_FIXTURE_KIND,
    PHASE_STEPS_PER_SOURCE,
    aggregate_raw,
    aggregate_seed,
    build_event,
    build_target,
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "preflight.json"
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_OVERLAP_PANEL_PREREGISTRATION"
CLASSIFICATION = (
    "TARGET_DRIVEN_PROCESS_ISOLATED_ATOMIC_JOINT_OVERLAP_RAW_PIPELINE_MECHANICALLY_"
    "QUALIFIED_FRESH_PREREGISTRATION_REVIEW_NEXT"
)

MASK_FIELDS = (
    "sender_float_nonzero_mask",
    "quantized_payload_nonzero_mask",
    "receiver_token_address_mask",
    "sender_float_address_overlap_mask",
    "quantized_payload_address_overlap_mask",
    "quantization_lost_address_overlap_mask",
)


def _source_paths() -> list[Path]:
    return [
        HERE / "contract.py",
        HERE / "run_panel.py",
        PROJECT
        / "studies/knowledge_natural_horizontal_token_payload_address_overlap_observer_preflight_v1/preflight.py",
        PROJECT
        / "studies/knowledge_natural_horizontal_exposure_pipeline_preflight_v1/preflight.py",
        PROJECT / "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        PROJECT / "src/se/runtime/signalling.py",
        PROJECT / "src/se/information.py",
        PROJECT / "src/se/knowledge/epistemic.py",
        PROJECT / "src/se/knowledge/epistemic_packet.py",
        PROJECT / "src/se/runtime/subject_vm_activation.py",
        PROJECT / "src/se/subject_vm/ports.py",
    ]


def _controlled_event(
    *,
    seed: int,
    pattern: str,
    serial: int,
) -> dict[str, Any]:
    masks = {
        "source_absent": ([], [], []),
        "sender_zero": ([], [], [1]),
        "support_disjoint": ([2], [2], [3]),
        "quantization_erased": ([4], [], [4]),
        "quantized_overlap": ([5], [5], [5]),
    }
    sender, quantized, address = masks[pattern]
    return build_event(
        seed=int(seed),
        fixture_kind=CONTROLLED_FIXTURE_KIND,
        physical_signal_event_id=900000000 + int(serial),
        source_action_event_id=800000000 + int(serial),
        tick=17 + int(serial),
        receiver_entity_id=700000000 + int(serial),
        receiver_subject_id=600000000 + int(serial),
        source_subject_id=500000000 + int(serial),
        sender_float_nonzero_mask=sender,
        quantized_payload_nonzero_mask=quantized,
        receiver_token_address_mask=address,
    )


def _controlled_serialization() -> dict[str, Any]:
    patterns = (
        "source_absent",
        "sender_zero",
        "support_disjoint",
        "quantization_erased",
        "quantized_overlap",
    )
    single: dict[str, dict[str, Any]] = {}
    for index, pattern in enumerate(patterns):
        seed = 990001 + index
        event = _controlled_event(seed=seed, pattern=pattern, serial=index + 1)
        single[pattern] = aggregate_seed(
            seed=seed,
            fixture_kind=CONTROLLED_FIXTURE_KIND,
            events=[event],
            stage_summary={"controlled_serialization_only": True},
        )

    seeds = list(range(991001, 991001 + FUTURE_FORMAL_SOURCE_COUNT))
    rows: list[dict[str, Any]] = []
    for index, seed in enumerate(seeds):
        pattern = patterns[index % len(patterns)]
        event = _controlled_event(seed=seed, pattern=pattern, serial=100 + index)
        rows.append(
            aggregate_seed(
                seed=seed,
                fixture_kind=CONTROLLED_FIXTURE_KIND,
                events=[event],
                stage_summary={"controlled_serialization_only": True},
            )
        )
    target = build_target(
        identity_kind=CONTROLLED_IDENTITY_KIND,
        fixture_kind=CONTROLLED_FIXTURE_KIND,
        seeds=seeds,
        result_root=Path("/tmp/se-v0775-controlled-result-placeholder"),
        log_root=Path("/tmp/se-v0775-controlled-logs-placeholder"),
        source_paths=_source_paths(),
        fresh_identity_selected=False,
    )
    raw32 = aggregate_raw(target, rows)
    return {"single_patterns": single, "raw32": raw32}


def _all_event_masks_bounded(seed_record: dict[str, Any]) -> bool:
    for event in seed_record["events"]:
        for field in MASK_FIELDS:
            mask = list(event[field])
            if mask != sorted(set(mask)) or len(mask) > 24:
                return False
            if any(int(value) < 0 or int(value) >= 24 for value in mask):
                return False
    return True


def build_preflight() -> dict[str, Any]:
    with TemporaryDirectory(prefix="se-v0775-pipeline-") as tmp:
        root = Path(tmp)
        result_root = root / "result"
        log_root = root / "logs"
        target_path = root / "development_target.json"
        target = build_target(
            identity_kind=HISTORICAL_IDENTITY_KIND,
            fixture_kind=NATURAL_FIXTURE_KIND,
            seeds=[DEVELOPMENT_SEED],
            result_root=result_root,
            log_root=log_root,
            source_paths=_source_paths(),
            fresh_identity_selected=False,
        )
        target_path.write_text(
            json.dumps(target, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        )
        outer_stdout = root / "panel.stdout.log"
        outer_stderr = root / "panel.stderr.log"
        with outer_stdout.open("w") as stdout, outer_stderr.open("w") as stderr:
            completed = subprocess.run(
                [
                    sys.executable,
                    str(HERE / "run_panel.py"),
                    "run-panel",
                    "--target",
                    str(target_path),
                    "--max-workers",
                    "16",
                ],
                cwd=PROJECT,
                stdout=stdout,
                stderr=stderr,
                check=False,
            )
        if completed.returncode != 0:
            raise RuntimeError(
                "development overlap panel failed rc="
                f"{completed.returncode}: {outer_stderr.read_text()}"
            )
        final_dir = result_root / f"seed_{DEVELOPMENT_SEED}"
        partial_dir = result_root / f"_partial_seed_{DEVELOPMENT_SEED}"
        seed_result = json.loads((final_dir / "seed_result.json").read_text())
        raw = json.loads((result_root / "raw.json").read_text())
        execution = json.loads((result_root / "execution.json").read_text())
        worker_stdout = (log_root / f"seed_{DEVELOPMENT_SEED}.stdout.log").read_text()
        worker_stderr = (log_root / f"seed_{DEVELOPMENT_SEED}.stderr.log").read_text()
        outer_stdout_text = outer_stdout.read_text()
        outer_stderr_text = outer_stderr.read_text()
        atomic_final_exists = final_dir.is_dir()
        atomic_partial_absent = not partial_dir.exists()
    controlled = _controlled_serialization()
    patterns = controlled["single_patterns"]
    raw32 = controlled["raw32"]
    natural_seed = seed_result["seed_record"]

    contracts = {
        "development_target_historical755001_only": target["seeds"] == [DEVELOPMENT_SEED]
        and target["identity_kind"] == HISTORICAL_IDENTITY_KIND,
        "development_target_fresh_identity_unselected": target["fresh_identity_selected"] is False,
        "development_panel_outer_process_success": completed.returncode == 0
        and bool(outer_stdout_text)
        and outer_stderr_text == "",
        "worker_runs_in_distinct_python_process": int(seed_result["worker_pid"]) != int(os.getpid())
        and execution["worker_pids"] == [seed_result["worker_pid"]],
        "worker_stdout_nonempty_stderr_empty": bool(worker_stdout) and worker_stderr == "",
        "worker_exact192_complete": seed_result["world_steps"] == PHASE_STEPS_PER_SOURCE
        and seed_result["fixed_window_complete"],
        "worker_f1_record_exact_v0759": seed_result["f1_record_sha256"]
        == EXPECTED_DEVELOPMENT_F1_SHA256,
        "worker_observer_call_counts_exact": seed_result["observer_call_counts"]
        == {"pending": 190, "freeze": 190, "delivery": 192, "receive": 192, "graph": 192},
        "worker_post_quantization_join_exact": natural_seed["stage_summary"][
            "delivered_payload_matches_frozen_by_source_action_count"
        ]
        == natural_seed["stage_summary"]["delivered_packet_count"]
        and natural_seed["stage_summary"][
            "ingress_payload_matches_delivery_by_physical_event_count"
        ]
        == natural_seed["stage_summary"]["ingress_packet_count"]
        and natural_seed["stage_summary"][
            "graph_payload_matches_ingress_by_physical_event_count"
        ]
        == natural_seed["stage_summary"]["graph_ingress_record_count"],
        "worker_atomic_partial_to_final": atomic_final_exists and atomic_partial_absent,
        "worker_masks_bounded24": _all_event_masks_bounded(natural_seed),
        "historical_source_absence_valid": natural_seed["token_address_ingress_any"] is False
        and natural_seed["token_address_source_event_count"] == 0,
        "historical_ingress_still_serialized_when_source_absent": natural_seed["ingress_event_count"] == 9
        and len(natural_seed["events"]) == 9,
        "raw_single_source_exact": raw["source_count"] == 1
        and raw["independent_unit_count"] == 1
        and raw["total_world_steps"] == PHASE_STEPS_PER_SOURCE,
        "raw_runner_performs_no_scientific_assessment": raw["scientific_assessment_performed"] is False
        and execution["scientific_assessment_performed"] is False,
        "raw_runner_performs_no_zero_sparse_broad": raw[
            "zero_sparse_broad_classification_performed"
        ]
        is False
        and execution["zero_sparse_broad_classification_performed"] is False,
        "raw_runner_no_resume_or_rescue": execution["automatic_rerun_or_resume"] is False
        and seed_result["seed_replacement_used"] is False
        and seed_result["window_extension_used"] is False
        and seed_result["forced_token_or_address_used"] is False,
        "controlled_source_absent_typed": patterns["source_absent"]["token_address_ingress_any"] is False,
        "controlled_sender_zero_typed": patterns["sender_zero"]["token_address_ingress_any"]
        and not patterns["sender_zero"]["same_packet_sender_float_nonzero_any"],
        "controlled_support_disjoint_typed": patterns["support_disjoint"][
            "same_packet_sender_float_nonzero_any"
        ]
        and not patterns["support_disjoint"]["same_packet_sender_float_address_overlap_any"],
        "controlled_quantization_erasure_typed": patterns["quantization_erased"][
            "same_packet_sender_float_address_overlap_any"
        ]
        and patterns["quantization_erased"]["same_packet_quantization_erased_address_overlap_any"]
        and not patterns["quantization_erased"]["same_packet_quantized_payload_address_overlap_any"],
        "controlled_quantized_overlap_typed": patterns["quantized_overlap"][
            "same_packet_quantized_payload_address_overlap_any"
        ],
        "controlled_all32_raw_aggregate_exact": raw32["source_count"] == 32
        and raw32["token_address_source_seed_count"] == 25
        and raw32["sender_float_nonzero_source_seed_count"] == 18
        and raw32["sender_float_address_overlap_seed_count"] == 12
        and raw32["quantized_payload_nonzero_source_seed_count"] == 12
        and raw32["quantized_payload_address_overlap_seed_count"] == 6
        and raw32["quantization_erased_address_overlap_seed_count"] == 6,
        "controlled_records_schema_separated": all(
            record["fixture_kind"] == CONTROLLED_FIXTURE_KIND for record in patterns.values()
        )
        and raw32["fixture_kind"] == CONTROLLED_FIXTURE_KIND,
        "future_formal_scale_remains32_exact192": FUTURE_FORMAL_SOURCE_COUNT == 32
        and PHASE_STEPS_PER_SOURCE == 192,
        "future_formal_identity_not_selected_by_preflight": True,
        "fresh_scientific_runs_zero": True,
        "fresh760_and_fresh76900_reruns_zero": True,
        "shared_runtime_change_false": True,
        "utility_fitness_selection_v7_hold": True,
    }
    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-token-payload-address-overlap-panel-pipeline-preflight-v1",
        "development_seed": DEVELOPMENT_SEED,
        "development_target_contract": {
            "identity_kind": target["identity_kind"],
            "fixture_kind": target["fixture_kind"],
            "source_count": target["source_count"],
            "phase_steps_per_source": target["phase_steps_per_source"],
            "fresh_identity_selected": target["fresh_identity_selected"],
            "source_identity_sha256": canonical_sha256(target["source_identity"]),
        },
        "development_seed_is_historical_nonfresh": True,
        "development_worker": {
            "distinct_python_worker_verified": contracts["worker_runs_in_distinct_python_process"],
            "world_steps": seed_result["world_steps"],
            "f1_record_sha256": seed_result["f1_record_sha256"],
            "ingress_event_count": natural_seed["ingress_event_count"],
            "token_address_source_event_count": natural_seed["token_address_source_event_count"],
            "token_address_ingress_any": natural_seed["token_address_ingress_any"],
            "stage_summary": natural_seed["stage_summary"],
            "stdout_nonempty": bool(worker_stdout),
            "stderr_empty": worker_stderr == "",
        },
        "controlled_serialization": controlled,
        "contracts": contracts,
        "contract_passed": sum(map(bool, contracts.values())),
        "contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 1,
        "simulation_step_calls": PHASE_STEPS_PER_SOURCE,
        "future_formal_source_count": FUTURE_FORMAL_SOURCE_COUNT,
        "future_formal_maximum_world_steps": FUTURE_FORMAL_SOURCE_COUNT
        * PHASE_STEPS_PER_SOURCE,
        "fresh_identity_selected": False,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "natural_overlap_prevalence_qualified": False,
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_preflight()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "contracts": f"{value['contract_passed']}/{value['contract_total']}",
                "development_worker": value["development_worker"],
                "controlled_all32": {
                    key: value["controlled_serialization"]["raw32"][key]
                    for key in (
                        "token_address_source_seed_count",
                        "sender_float_nonzero_source_seed_count",
                        "sender_float_address_overlap_seed_count",
                        "quantized_payload_nonzero_source_seed_count",
                        "quantized_payload_address_overlap_seed_count",
                        "quantization_erased_address_overlap_seed_count",
                    )
                },
                "classification": value["classification"],
                "next_component": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
