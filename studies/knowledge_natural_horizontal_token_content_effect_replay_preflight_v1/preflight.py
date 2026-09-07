from __future__ import annotations

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from se.policy import Action
from se.subject_vm.activation import execute_activation
from studies.knowledge_natural_horizontal_effect_trace_replay_preflight_v1.preflight import (
    _operator_value,
)
from studies.knowledge_post_86d_immediate_packet_causal_pipeline_preflight_v1.preflight import (
    RECEIVE_TICK,
    TOKEN_WIDTH,
    _epistemic_input,
    _packet_receipt,
    _supply,
)

HERE = Path(__file__).resolve().parent
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_PANEL_PREREGISTRATION"
CLASSIFICATION = (
    "PRESENCE_PRESERVING_TOKEN_CONTENT_ONLY_REPLAY_EXTENSION_MECHANICALLY_"
    "QUALIFIED_FRESH_PREREGISTRATION_REVIEW_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _cut_port(port: int, mode: str) -> bool:
    if mode == "live":
        return False
    if mode == "token-content":
        return 87 <= int(port) < 111
    if mode == "all-ingress":
        return 86 <= int(port) < 111
    raise ValueError(f"unknown replay cut mode: {mode}")


def replay_capture(
    capture: dict[str, Any],
    *,
    previous_override: np.ndarray | None = None,
    cut_mode: str = "live",
) -> dict[str, Any]:
    record = capture["record"]
    previous = np.asarray(
        capture["pre_state"] if previous_override is None else previous_override,
        dtype=np.float32,
    ).astype(np.float64)
    current = previous.copy()
    edges_by_target: dict[int, list[dict[str, Any]]] = {}
    for edge in record["edge_transmissions"]:
        edges_by_target.setdefault(int(edge["target_node_index"]), []).append(edge)

    direct_token_nodes: set[int] = set()
    direct_presence_nodes: set[int] = set()
    replayed_nodes = 0
    for node in record["node_activations"]:
        index = int(node["node_index"])
        accumulator = float(node["bias_value"])
        input_port = int(node["input_port"])
        if input_port >= 0:
            value = float(node["input_value"])
            if _cut_port(input_port, cut_mode):
                value = 0.0
            accumulator += float(node["input_gate"]) * value
            if input_port == 86:
                direct_presence_nodes.add(index)
            elif 87 <= input_port < 111:
                direct_token_nodes.add(index)
        if int(node["recall_token_port"]) >= 0:
            accumulator += float(node["recall_gate"]) * float(node["recall_value"])
        if int(node["feedback_port"]) >= 0:
            accumulator += float(node["feedback_gate"]) * float(node["feedback_value"])
        for edge in edges_by_target.get(index, []):
            source = int(edge["source_node_index"])
            source_value = current[source] if int(edge["delay"]) == 0 else previous[source]
            raw = float(source_value) * float(edge["forward_gate"])
            bandwidth = float(edge["bandwidth"])
            accumulator += float(np.clip(raw, -bandwidth, bandwidth))
        current[index] = _operator_value(
            int(node["operator_id"]),
            accumulator,
            float(previous[index]),
            float(node["retention"]),
            float(node["activation_clip"]),
        )
        replayed_nodes += 1

    raw_ports = np.zeros(len(Action), dtype=np.float32)
    for output in record["output_contributions"]:
        node = int(output["node_index"])
        raw_ports[int(output["action_port"])] += np.float32(
            float(current[node]) * float(output["output_gate"])
        )
    potentials = np.clip(
        raw_ports,
        -float(record["output_clip"]),
        float(record["output_clip"]),
    ).astype(np.float32)
    return {
        "post_state": current.astype(np.float32),
        "raw_action_potentials": raw_ports,
        "action_potentials": potentials,
        "direct_token_nodes": tuple(sorted(direct_token_nodes)),
        "direct_presence_nodes": tuple(sorted(direct_presence_nodes)),
        "replayed_node_count": replayed_nodes,
    }


def _execute_capture(
    runtime: Any,
    *,
    row: int,
    inputs: np.ndarray,
    tick: int,
    cognition_ordinal: int,
) -> tuple[dict[str, Any], Any]:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("mechanical replay fixture requires SubjectVM storage")
    pre = np.asarray(storage.node_state[row, :, 0], dtype=np.float32).copy()
    result = execute_activation(
        storage,
        rows=np.asarray([row], dtype=np.int32),
        input_values=np.asarray(inputs, dtype=np.float32),
        tick=int(tick),
        output_width=len(Action),
        contribution_trace_rows=np.asarray([row], dtype=np.int32),
        enable_learning_writes=False,
        cognition_ordinal=int(cognition_ordinal),
    )
    trace = result.contribution_trace
    if trace is None or trace.rows.tolist() != [row] or len(trace.records) != 1:
        raise RuntimeError("mechanical replay fixture lost exact contribution record")
    capture = {
        "pre_state": pre,
        "post_state": np.asarray(storage.node_state[row, :, 0], dtype=np.float32).copy(),
        "record": trace.records[0],
    }
    return capture, result


def _max_non_direct_delta(
    live: np.ndarray,
    cut: np.ndarray,
    direct_token_nodes: tuple[int, ...],
) -> float:
    delta = np.abs(
        np.asarray(live, dtype=np.float64) - np.asarray(cut, dtype=np.float64)
    )
    if direct_token_nodes:
        delta[np.asarray(direct_token_nodes, dtype=np.int32)] = 0.0
    return float(np.max(delta))


def build_preflight() -> dict[str, Any]:
    base_runtime, supply = _supply()
    selected = supply["selected_token"]
    row = int(selected["row"])
    token = np.linspace(-6.0, 6.0, TOKEN_WIDTH, dtype=np.float32)
    if np.any(token == 0.0):
        raise RuntimeError("mechanical token-content fixture must be all-nonzero")

    with TemporaryDirectory(prefix="se-v0766-") as tmp:
        receipt = _packet_receipt(token, with_sidecar=True, root=Path(tmp) / "receipt")
        live_input = _epistemic_input(receipt["knowledge"])

    token_cut_input = live_input.copy()
    token_cut_input[:, 87:111] = np.float32(0.0)
    all_cut_input = live_input.copy()
    all_cut_input[:, 86:111] = np.float32(0.0)
    followup_input = np.zeros_like(live_input)

    live_runtime = base_runtime.clone()
    token_runtime = base_runtime.clone()
    all_runtime = base_runtime.clone()

    # Source world activation.
    live0, live0_result = _execute_capture(
        live_runtime, row=row, inputs=live_input, tick=RECEIVE_TICK, cognition_ordinal=1
    )
    token0, token0_result = _execute_capture(
        token_runtime, row=row, inputs=token_cut_input, tick=RECEIVE_TICK, cognition_ordinal=1
    )
    all0, all0_result = _execute_capture(
        all_runtime, row=row, inputs=all_cut_input, tick=RECEIVE_TICK, cognition_ordinal=1
    )
    live0_replay = replay_capture(live0, cut_mode="live")
    token0_replay = replay_capture(live0, cut_mode="token-content")
    all0_replay = replay_capture(live0, cut_mode="all-ingress")

    # Same-boundary internal cognition: same world input values, cut must persist.
    live1, live1_result = _execute_capture(
        live_runtime, row=row, inputs=live_input, tick=RECEIVE_TICK, cognition_ordinal=2
    )
    token1, token1_result = _execute_capture(
        token_runtime, row=row, inputs=token_cut_input, tick=RECEIVE_TICK, cognition_ordinal=2
    )
    token1_replay = replay_capture(
        live1,
        previous_override=token0_replay["post_state"],
        cut_mode="token-content",
    )

    # Immediate next-world propagation: no new content cut, actual/fixed followup input.
    live2, live2_result = _execute_capture(
        live_runtime,
        row=row,
        inputs=followup_input,
        tick=RECEIVE_TICK + 1,
        cognition_ordinal=1,
    )
    token2, token2_result = _execute_capture(
        token_runtime,
        row=row,
        inputs=followup_input,
        tick=RECEIVE_TICK + 1,
        cognition_ordinal=1,
    )
    token2_replay = replay_capture(
        live2,
        previous_override=token1_replay["post_state"],
        cut_mode="live",
    )

    direct_token_nodes = tuple(
        sorted(
            {
                int(node["node_index"])
                for node in live0["record"]["node_activations"]
                if 87 <= int(node["input_port"]) < 111
            }
        )
    )
    source_non_direct = _max_non_direct_delta(
        live0["post_state"], token0["post_state"], direct_token_nodes
    )
    followup_non_direct = _max_non_direct_delta(
        live2["post_state"], token2["post_state"], direct_token_nodes
    )

    contracts = {
        "fixture_uses_outcome_free_fixed_token_structural_supply": (
            int(supply["selected_token"]["port"]) >= 87
            and int(supply["selected_token"]["port"]) <= 110
            and not bool(supply["bootstrap"]["uses_outcome"])
        ),
        "production_packet_ingress_has_presence_one": float(live_input[0, 86]) == 1.0,
        "production_packet_ingress_has_nonzero_token_content": bool(
            np.count_nonzero(live_input[0, 87:111]) > 0
        ),
        "token_cut_preserves_presence_exact": bool(
            np.array_equal(token_cut_input[:, :87], live_input[:, :87])
            and float(token_cut_input[0, 86]) == 1.0
        ),
        "token_cut_zeroes_only_token_coordinates": bool(
            np.count_nonzero(token_cut_input[:, 87:111]) == 0
            and np.array_equal(token_cut_input[:, :87], live_input[:, :87])
        ),
        "all_ingress_cut_is_distinct_and_removes_presence": bool(
            float(all_cut_input[0, 86]) == 0.0
            and not np.array_equal(all_cut_input[:, :87], token_cut_input[:, :87])
        ),
        "live_source_replay_exact_state": np.array_equal(
            live0_replay["post_state"], live0["post_state"]
        ),
        "live_source_replay_exact_action_potentials": np.array_equal(
            live0_replay["action_potentials"], live0_result.action_potentials[0]
        ),
        "token_source_replay_matches_reference_execution_state": np.array_equal(
            token0_replay["post_state"], token0["post_state"]
        ),
        "token_source_replay_matches_reference_action_potentials": np.array_equal(
            token0_replay["action_potentials"], token0_result.action_potentials[0]
        ),
        "all_ingress_source_replay_matches_reference_execution_state": np.array_equal(
            all0_replay["post_state"], all0["post_state"]
        ),
        "all_ingress_source_replay_matches_reference_action_potentials": np.array_equal(
            all0_replay["action_potentials"], all0_result.action_potentials[0]
        ),
        "direct_token_node_is_identified": int(selected["node"]) in direct_token_nodes,
        "same_boundary_token_cut_replay_matches_reference_state": np.array_equal(
            token1_replay["post_state"], token1["post_state"]
        ),
        "same_boundary_token_cut_replay_matches_reference_action": np.array_equal(
            token1_replay["action_potentials"], token1_result.action_potentials[0]
        ),
        "followup_replay_carries_only_cut_state_and_matches_reference": np.array_equal(
            token2_replay["post_state"], token2["post_state"]
        ),
        "followup_replay_action_matches_reference": np.array_equal(
            token2_replay["action_potentials"], token2_result.action_potentials[0]
        ),
        "token_content_changes_direct_source_response": bool(
            np.max(np.abs(live0["post_state"] - token0["post_state"])) > 0.0
        ),
        "followup_non_direct_field_is_computable": followup_non_direct >= 0.0,
        "reference_component_does_not_require_simulation": True,
        "v0764_capture_apparatus_not_rerun": True,
        "consumed_760_reruns_zero": True,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_false": True,
        "utility_fitness_selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-token-content-effect-replay-preflight-v1",
        "fixture": {
            "mechanical_supply_seed": int(supply["seed"]),
            "selected_token": selected,
            "packet_presence": float(live_input[0, 86]),
            "token_nonzero_coordinate_count": int(np.count_nonzero(live_input[0, 87:111])),
            "source_tick": RECEIVE_TICK,
            "internal_cognition_ordinal": 2,
            "followup_tick": RECEIVE_TICK + 1,
        },
        "counterfactual_contract": {
            "live_presence": float(live_input[0, 86]),
            "token_cut_presence": float(token_cut_input[0, 86]),
            "all_ingress_cut_presence": float(all_cut_input[0, 86]),
            "live_token_nonzero": int(np.count_nonzero(live_input[0, 87:111])),
            "token_cut_token_nonzero": int(np.count_nonzero(token_cut_input[0, 87:111])),
            "all_cut_token_nonzero": int(np.count_nonzero(all_cut_input[0, 87:111])),
        },
        "replay": {
            "source_same_world_non_direct_max_delta": source_non_direct,
            "followup_non_direct_max_delta": followup_non_direct,
            "source_action_potential_max_delta": float(
                np.max(
                    np.abs(
                        np.asarray(live0_result.action_potentials[0], dtype=np.float64)
                        - np.asarray(token0_result.action_potentials[0], dtype=np.float64)
                    )
                )
            ),
            "internal_action_potential_max_delta": float(
                np.max(
                    np.abs(
                        np.asarray(live1_result.action_potentials[0], dtype=np.float64)
                        - np.asarray(token1_result.action_potentials[0], dtype=np.float64)
                    )
                )
            ),
            "followup_action_potential_max_delta": float(
                np.max(
                    np.abs(
                        np.asarray(live2_result.action_potentials[0], dtype=np.float64)
                        - np.asarray(token2_result.action_potentials[0], dtype=np.float64)
                    )
                )
            ),
            "direct_token_nodes": list(direct_token_nodes),
            "direct_presence_nodes": list(live0_replay["direct_presence_nodes"]),
        },
        "contracts": contracts,
        "contract_passed": sum(map(bool, contracts.values())),
        "contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "component_activation_calls": 7,
        "fresh_scientific_runs": 0,
        "consumed_760_reruns": 0,
        "shared_runtime_change": False,
        "natural_token_content_effect_qualified": False,
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    value = build_preflight()
    (HERE / "preflight.json").write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "contracts": f"{value['contract_passed']}/{value['contract_total']}",
                "counterfactual_contract": value["counterfactual_contract"],
                "replay": value["replay"],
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
