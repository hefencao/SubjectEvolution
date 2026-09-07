from __future__ import annotations

from typing import Any

import numpy as np

from studies.knowledge_natural_horizontal_token_content_effect_replay_preflight_v1.preflight import (
    replay_capture,
)


def _max_non_direct_delta(
    live: np.ndarray,
    cut: np.ndarray,
    direct_token_nodes: tuple[int, ...],
) -> float:
    delta = np.abs(np.asarray(live, dtype=np.float64) - np.asarray(cut, dtype=np.float64))
    if direct_token_nodes:
        delta[np.asarray(direct_token_nodes, dtype=np.int32)] = 0.0
    return float(np.max(delta)) if delta.size else 0.0


def _action_delta(live_record: dict[str, Any], cut: dict[str, Any]) -> float:
    return float(
        np.max(
            np.abs(
                np.asarray(live_record["action_potentials"], dtype=np.float64)
                - np.asarray(cut["action_potentials"], dtype=np.float64)
            )
        )
    )


def _token_records(capture: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        node
        for node in capture["record"]["node_activations"]
        if 87 <= int(node["input_port"]) < 111
    ]


def evaluate_capture_sequence(
    *,
    sequence: list[dict[str, Any]],
    followup: dict[str, Any] | None,
) -> dict[str, Any]:
    """Replay one already-admitted natural token source without runtime writeback."""
    if not sequence:
        raise ValueError("token-content effect sequence cannot be empty")
    initial = sequence[0]
    token_records = _token_records(initial)
    direct_token_nodes = tuple(sorted({int(node["node_index"]) for node in token_records}))
    if not direct_token_nodes:
        raise ValueError("token-content source has no direct token-address node")

    live_replay_exact = True
    actual_sequence_exact = True
    for capture in sequence:
        live = replay_capture(capture, cut_mode="live")
        live_replay_exact &= bool(
            np.array_equal(live["post_state"], np.asarray(capture["post_state"], dtype=np.float32))
            and np.array_equal(
                live["action_potentials"],
                np.asarray(capture["record"]["action_potentials"], dtype=np.float32),
            )
        )
    for previous, current in zip(sequence, sequence[1:]):
        actual_sequence_exact &= bool(
            np.array_equal(
                np.asarray(previous["post_state"], dtype=np.float32),
                np.asarray(current["pre_state"], dtype=np.float32),
            )
        )
    if not live_replay_exact or not actual_sequence_exact:
        raise RuntimeError("natural token-content source replay/sequence integrity failed")

    token_state = np.asarray(initial["pre_state"], dtype=np.float32).copy()
    all_ingress_state = token_state.copy()
    initial_token_cut: dict[str, Any] | None = None
    initial_all_cut: dict[str, Any] | None = None
    for ordinal, capture in enumerate(sequence):
        token_cut = replay_capture(
            capture,
            previous_override=token_state,
            cut_mode="token-content",
        )
        all_cut = replay_capture(
            capture,
            previous_override=all_ingress_state,
            cut_mode="all-ingress",
        )
        token_state = token_cut["post_state"]
        all_ingress_state = all_cut["post_state"]
        if ordinal == 0:
            initial_token_cut = token_cut
            initial_all_cut = all_cut
    assert initial_token_cut is not None and initial_all_cut is not None

    source_non_direct = _max_non_direct_delta(
        np.asarray(initial["post_state"], dtype=np.float32),
        initial_token_cut["post_state"],
        direct_token_nodes,
    )
    source_action = _action_delta(initial["record"], initial_token_cut)
    source_all_ingress_non_direct = _max_non_direct_delta(
        np.asarray(initial["post_state"], dtype=np.float32),
        initial_all_cut["post_state"],
        direct_token_nodes,
    )

    content_active = any(abs(float(node["input_value"])) > 0.0 for node in token_records)
    direct_nonzero_contribution_count = sum(
        abs(float(node["input_contribution"])) > 0.0 for node in token_records
    )

    if followup is None:
        return {
            "live_replay_exact": True,
            "actual_sequence_exact": True,
            "content_active": bool(content_active),
            "direct_token_nodes": list(direct_token_nodes),
            "direct_token_node_count": len(direct_token_nodes),
            "direct_nonzero_input_contribution_count": int(direct_nonzero_contribution_count),
            "source_same_world_non_direct_max_delta": source_non_direct,
            "source_action_potential_max_delta": source_action,
            "source_all_ingress_non_direct_max_delta": source_all_ingress_non_direct,
            "followup_available": False,
            "followup_non_direct_max_delta": None,
            "followup_action_potential_max_delta": None,
            "followup_all_ingress_non_direct_max_delta": None,
            "primary_effect_positive": None,
        }

    followup_live = replay_capture(followup, cut_mode="live")
    if not (
        np.array_equal(
            followup_live["post_state"], np.asarray(followup["post_state"], dtype=np.float32)
        )
        and np.array_equal(
            followup_live["action_potentials"],
            np.asarray(followup["record"]["action_potentials"], dtype=np.float32),
        )
    ):
        raise RuntimeError("natural token-content followup LIVE replay integrity failed")

    # New next-world inputs are factual context and are not cut. Only the state
    # caused by removing the source-world token content is carried forward.
    followup_token_cut = replay_capture(
        followup,
        previous_override=token_state,
        cut_mode="live",
    )
    followup_all_cut = replay_capture(
        followup,
        previous_override=all_ingress_state,
        cut_mode="live",
    )
    followup_non_direct = _max_non_direct_delta(
        np.asarray(followup["post_state"], dtype=np.float32),
        followup_token_cut["post_state"],
        direct_token_nodes,
    )
    followup_all_non_direct = _max_non_direct_delta(
        np.asarray(followup["post_state"], dtype=np.float32),
        followup_all_cut["post_state"],
        direct_token_nodes,
    )
    return {
        "live_replay_exact": True,
        "actual_sequence_exact": True,
        "content_active": bool(content_active),
        "direct_token_nodes": list(direct_token_nodes),
        "direct_token_node_count": len(direct_token_nodes),
        "direct_nonzero_input_contribution_count": int(direct_nonzero_contribution_count),
        "source_same_world_non_direct_max_delta": source_non_direct,
        "source_action_potential_max_delta": source_action,
        "source_all_ingress_non_direct_max_delta": source_all_ingress_non_direct,
        "followup_available": True,
        "followup_non_direct_max_delta": followup_non_direct,
        "followup_action_potential_max_delta": _action_delta(
            followup["record"], followup_token_cut
        ),
        "followup_all_ingress_non_direct_max_delta": followup_all_non_direct,
        "primary_effect_positive": bool(followup_non_direct > 0.0),
    }


def evaluate_observer_source(observer: Any, source_id: int) -> dict[str, Any]:
    source = observer.sources[int(source_id)]
    if not bool(source["token_address"]):
        raise ValueError("presence-only L7 source cannot enter token-content primary")
    initial_index = source["initial_capture"]
    if initial_index is None:
        raise RuntimeError("natural token source lost initial world capture")
    sequence_indices = [int(initial_index), *map(int, source["internal_captures"])]
    sequence = [observer.captures[index] for index in sequence_indices]
    if any(bool(capture["internal_microstep"]) for capture in sequence[:1]):
        raise RuntimeError("token source boundary must be world activation")
    followup_index = source["followup_capture"]
    followup = None if followup_index is None else observer.captures[int(followup_index)]
    if followup is not None and bool(followup["internal_microstep"]):
        raise RuntimeError("token followup boundary must be world activation")

    boundary_exact = None
    if followup is not None:
        graph_exit = source["graph_exit_state"]
        step_exit = source["source_step_exit_state"]
        step_entry = source["followup_step_entry_state"]
        graph_entry = source["followup_graph_entry_state"]
        if any(value is None for value in (graph_exit, step_exit, step_entry, graph_entry)):
            raise RuntimeError("token source lost graph/step boundary snapshots")
        actual_final = np.asarray(sequence[-1]["post_state"], dtype=np.float32)
        boundary_exact = bool(
            np.array_equal(actual_final, np.asarray(graph_exit, dtype=np.float32))
            and np.array_equal(np.asarray(graph_exit), np.asarray(step_exit))
            and np.array_equal(np.asarray(step_exit), np.asarray(step_entry))
            and np.array_equal(np.asarray(step_entry), np.asarray(graph_entry))
            and np.array_equal(
                np.asarray(graph_entry, dtype=np.float32),
                np.asarray(followup["pre_state"], dtype=np.float32),
            )
        )
        if not boundary_exact:
            raise RuntimeError("token source has hidden state transition before followup")

    value = evaluate_capture_sequence(sequence=sequence, followup=followup)
    value.update(
        {
            "source_id": int(source_id),
            "source_tick": int(source["tick"]),
            "entity_id": int(source["entity_id"]),
            "subject_id": int(source["subject_id"]),
            "internal_microstep_capture_count": len(source["internal_captures"]),
            "followup_tick": None if followup is None else int(followup["tick"]),
            "boundary_state_chain_exact": boundary_exact,
        }
    )
    if followup is not None and int(value["followup_tick"]) != int(value["source_tick"]) + 1:
        raise RuntimeError("token effect followup is not immediate next world tick")
    return value
