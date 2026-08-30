from __future__ import annotations

import ast
import copy
import json
from pathlib import Path
import sys

import pytest

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY))
import contract as C


def _owner(action: int = 1) -> dict:
    return {
        "policy_features": [0.1, 0.2],
        "genetic_logits": [0.0, 1.0],
        "subject_vm_logits": [0.2, 0.0],
        "combined_logits": [0.2, 1.0],
        "action_mask": [True, True],
        "masked_logits": [0.2, 1.0],
        "probabilities": [0.31, 0.69],
        "cumulative_probabilities": [0.31, 1.0],
        "random_context": {"run_seed": 7, "tick": 3, "phase": 50, "stream": 1},
        "random_key_uint64": 99,
        "uniform_draw": 0.8,
        "draw_index": 0,
        "sampled_action": action,
        "canonical_intent": {
            "final_action": action,
            "controller_kind": 0,
            "target_index": -1,
            "target_entity_id": 0,
            "direction_x": 0,
            "direction_y": 0,
            "argument_coordinates": [-1],
            "argument_values": [0.0],
        },
        "world_row": 0,
        "microstep_identity_summary": {"recall": None, "candidates": []},
    }


def _pair() -> tuple[dict, dict]:
    return {"10:100": _owner(), "20:200": _owner()}, {"10:100": _owner(), "20:200": _owner()}


def _record(offset: int, learned: dict | None = None, neutral: dict | None = None) -> dict:
    l, n = _pair()
    return {"tick_offset": offset, "learned": learned or l, "neutral": neutral or n}


def _upstream_action_change(owner: str = "10:100", action: int = 0) -> tuple[dict, dict]:
    learned, neutral = _pair()
    learned[owner]["subject_vm_logits"] = [0.5, 0.0]
    learned[owner]["combined_logits"] = [0.5, 1.0]
    learned[owner]["masked_logits"] = [0.5, 1.0]
    learned[owner]["probabilities"] = [0.38, 0.62]
    learned[owner]["cumulative_probabilities"] = [0.38, 1.0]
    learned[owner]["sampled_action"] = action
    learned[owner]["canonical_intent"]["final_action"] = action
    return learned, neutral


def test_01_seed_family_and_blocks_are_fresh_contract() -> None:
    assert C.STRUCTURE_CANDIDATE_SEEDS == tuple(range(318101, 318125))
    assert C.WORLD_SEEDS == tuple(range(318201, 318217))
    assert C.ASSIGNMENT_SEEDS == tuple(range(318301, 318317))
    audit = json.loads((STUDY / "fresh_seed_audit.json").read_text())
    assert audit["status"] == "PASS" and audit["selected_numeric_family"] == "318xxx"
    assert audit["v0366_317xxx_reused"] is False and audit["historical_science_used_for_seed_selection"] is False


def test_02_static_positive_panel_is_24_unique_from_59_candidates() -> None:
    selected, counts, total = C.selected_structure_descriptors()
    assert total == 59 and sum(counts.values()) == 59 and len(selected) == 24
    assert len({item["structural_sha256"] for item in selected}) == 24


def test_03_assignment_is_deterministic_permutation() -> None:
    a = C.assignment_indices(318301)
    b = C.assignment_indices(318301)
    assert a == b and sorted(a) == list(range(24))


def test_04_horizon_is_frozen_sixteen_ticks() -> None:
    assert C.SOURCE_SEARCH_TICKS == 256
    assert C.POST_INTERVENTION_TICKS == 16


def test_05_trace_equal_ignores_dense_world_row() -> None:
    learned, neutral = _pair()
    learned["10:100"]["world_row"] = 17
    neutral["10:100"]["world_row"] = 2
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["first_layer"] == "none" and result["action_divergent_owner_keys"] == []


def test_06_treated_owner_subject_vm_difference_is_localized() -> None:
    learned, neutral = _pair()
    learned["10:100"]["subject_vm_logits"] = [0.3, 0.0]
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["first_layer"] == "subject_vm_logits"
    assert result["treated_owner_first"] is True and result["cross_owner_first"] is False
    assert result["action_divergent_owner_keys"] == []


def test_07_cross_owner_subject_vm_difference_remains_diagnostic() -> None:
    learned, neutral = _pair()
    learned["20:200"]["subject_vm_logits"] = [0.3, 0.0]
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["status"] == "COMPLETE_DIAGNOSTIC"
    assert result["cross_owner_first"] is True and result["treated_owner_first"] is False


def test_08_owner_cohort_drift_fails_closed() -> None:
    learned, neutral = _pair()
    neutral.pop("20:200")
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["status"] == "INVALID_FAIL_CLOSED" and result["invalid_reason"] == "OWNER_COHORT_DIVERGENCE"


def test_09_probability_without_logits_fails_closed() -> None:
    learned, neutral = _pair()
    learned["10:100"]["probabilities"] = [0.4, 0.6]
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["invalid_reason"] == "PROBABILITY_DIVERGENCE_WITHOUT_LOGIT_OR_MASK_DIVERGENCE"


def test_10_rng_without_sampling_input_fails_closed() -> None:
    learned, neutral = _pair()
    learned["10:100"]["random_key_uint64"] = 100
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["invalid_reason"] == "SAMPLING_IDENTITY_DIVERGENCE_WITHOUT_SAMPLING_INPUT_DIVERGENCE"


def test_11_action_without_upstream_trace_fails_closed() -> None:
    learned, neutral = _pair()
    learned["10:100"]["sampled_action"] = 0
    learned["10:100"]["canonical_intent"]["final_action"] = 0
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["invalid_reason"] == "SAMPLED_ACTION_DIVERGENCE_WITHOUT_UPSTREAM_TRACE"


def test_12_treated_action_crossing_is_valid_with_upstream_trace() -> None:
    learned, neutral = _upstream_action_change("10:100")
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["status"] == "COMPLETE_DIAGNOSTIC"
    assert result["action_divergence_layer"] == "sampled_action"
    assert result["action_divergent_owner_keys"] == ["10:100"]
    assert result["treated_owner_action_first"] is True and result["cross_owner_action_first"] is False


def test_13_cross_owner_action_crossing_is_reported_not_mediation() -> None:
    learned, neutral = _upstream_action_change("20:200")
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["action_divergent_owner_keys"] == ["20:200"]
    assert result["treated_owner_action_first"] is False and result["cross_owner_action_first"] is True


def test_14_canonical_intent_crossing_can_be_primary_when_action_same_and_upstream_differs() -> None:
    learned, neutral = _pair()
    learned["10:100"]["subject_vm_logits"] = [0.3, 0.0]
    learned["10:100"]["canonical_intent"]["target_entity_id"] = 99
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["status"] == "COMPLETE_DIAGNOSTIC"
    assert result["action_divergence_layer"] == "canonical_intent"
    assert result["treated_owner_action_first"] is True


def test_15_window_stops_at_first_action_crossing() -> None:
    records = [_record(0), _record(1)]
    learned, neutral = _upstream_action_change("10:100")
    records.append(_record(2, learned, neutral))
    result = C.summarize_trace_window(records, treated_owner_key="10:100")
    assert result["status"] == "COMPLETE_ACTION_DIVERGENCE"
    assert result["action_divergence_tick_offset"] == 2


def test_16_window_retains_earlier_policy_layer_before_action_crossing() -> None:
    learned0, neutral0 = _pair()
    learned0["10:100"]["subject_vm_logits"] = [0.3, 0.0]
    learned1, neutral1 = _upstream_action_change("10:100")
    records = [_record(0, learned0, neutral0), _record(1, learned1, neutral1)]
    result = C.summarize_trace_window(records, treated_owner_key="10:100")
    assert result["status"] == "COMPLETE_ACTION_DIVERGENCE"
    assert result["first_policy_tick_offset"] == 0 and result["first_policy_layer"] == "subject_vm_logits"


def test_17_full_horizon_without_action_is_bounded_complete_not_negative() -> None:
    records = [_record(i) for i in range(16)]
    result = C.summarize_trace_window(records, treated_owner_key="10:100")
    assert result["status"] == "COMPLETE_NO_ACTION_DIVERGENCE_WITHIN_HORIZON"
    assert result["action_divergence_tick_offset"] is None


def test_18_short_window_without_action_fails_closed() -> None:
    records = [_record(i) for i in range(15)]
    result = C.summarize_trace_window(records, treated_owner_key="10:100")
    assert result["status"] == "INVALID_FAIL_CLOSED"
    assert result["invalid_reason"] == "TRACE_WINDOW_ENDED_BEFORE_HORIZON_WITHOUT_ACTION_DIVERGENCE"


def test_19_tick_offset_drift_fails_closed() -> None:
    records = [_record(0), _record(2)]
    result = C.summarize_trace_window(records, treated_owner_key="10:100")
    assert result["status"] == "INVALID_FAIL_CLOSED" and result["invalid_reason"] == "TRACE_TICK_OFFSET_DRIFT"


def test_20_microstep_summary_does_not_define_primary_action_crossing() -> None:
    learned, neutral = _pair()
    learned["20:200"]["microstep_identity_summary"] = {"recall": {"event_id": 9}, "candidates": []}
    result = C.trace_tick_diagnostic(learned, neutral, treated_owner_key="10:100")
    assert result["first_layer"] == "none" and result["action_divergent_owner_keys"] == []


def test_21_target_build_is_zero_simulation_and_bounded_action_only() -> None:
    target = C.build_target(project=C.PROJECT)
    assert target["mechanical_preflight"]["preregistration_simulation_runs"] == 0
    assert target["mechanical_preflight"]["synthetic_and_static_tests_passed"] == 27
    assert target["mechanical_preflight"]["static_candidate_positive_total"] == 59
    assert target["branch_contract"]["post_intervention_ticks"] == 16
    assert target["branch_contract"]["stop_on_first_sampled_action_or_canonical_intent_divergence"] is True
    assert target["branch_contract"]["no_horizon_extension_after_no_action"] is True
    assert target["diagnostic_contract"]["no_selection_gate"] is True
    assert target["frozen_boundaries"]["v0364_sampled_action_divergence_worlds"] == 0
    assert len(target["source_identity"]) == 43


def test_22_target_sources_are_unique_and_exist() -> None:
    paths = C.target_source_paths()
    assert len(paths) == len(set(paths)) == 43
    assert all((C.PROJECT / path).is_file() for path in paths)


def test_23_runner_source_has_bounded_loop_and_frozen_stop_rule() -> None:
    text = (STUDY / "run_probe.py").read_text()
    assert "for tick_offset in range(POST_INTERVENTION_TICKS)" in text
    assert "FIRST_ACTION_DIVERGENCE" in text and "HORIZON_EXHAUSTED" in text
    assert "PREINTENT_WORLD_DIVERGENCE_BEFORE_ACTION_DIVERGENCE" in text
    assert "enable_categorical_sampling_trace" in text
    assert "287201" not in text and "317201" not in text and "152" not in text


def test_24_formal_parallelism_is_only_zero_or_sixteen() -> None:
    sys.path.insert(0, str(STUDY))
    import run_panel
    assert run_panel.resolve_max_workers(16, 16) == 16
    assert 1 <= run_panel.resolve_max_workers(0, 16) <= 16
    with pytest.raises(ValueError):
        run_panel.resolve_max_workers(8, 16)


def test_25_study_contract_keeps_selection_and_new_mechanisms_off() -> None:
    study = json.loads((STUDY / "study.json").read_text())
    assert study["post_intervention_ticks"] == 16
    assert study["stop_on_first_sampled_action_or_canonical_intent_divergence"] is True
    assert study["horizon_extension_authorized"] is False
    assert study["selection_qualification"] is False
    assert study["transport_scientific_identity"] is False
    assert study["full_fd_detached_controller_required"] is True
    assert study["latent_ownership_mechanism_admitted"] is False
    assert study["correlated_mutation_mechanism_admitted"] is False


def _function_ast(path: Path, name: str) -> str:
    module = ast.parse(path.read_text(encoding="utf-8"))
    for node in module.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return ast.dump(node, annotate_fields=True, include_attributes=False)
    raise AssertionError(f"function not found: {path}:{name}")


def test_26_v3_science_helpers_are_ast_exact_to_v2() -> None:
    parent = C.PROJECT / "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v2"
    contract_names = [
        "_normalize", "_field_equal", "earliest_trace_difference",
        "trace_tick_diagnostic", "summarize_trace_window",
    ]
    probe_names = [
        "_jsonable", "_owner_key", "_subject_config", "_install_panel",
        "_extend_birth_structure_identity", "_canonical_intent_map",
        "_microstep_identity_by_owner", "policy_phase_snapshot",
        "_safe_close_observation",
    ]
    compared = 0
    for name in contract_names:
        assert _function_ast(STUDY / "contract.py", name) == _function_ast(parent / "contract.py", name)
        compared += 1
    for name in probe_names:
        assert _function_ast(STUDY / "run_probe.py", name) == _function_ast(parent / "run_probe.py", name)
        compared += 1
    assert compared == 14


def test_27_runbook_requires_full_fd_detached_controller_transport() -> None:
    text = (STUDY / "LOCAL_RUN_COMMANDS.md").read_text(encoding="utf-8")
    assert "setsid -f bash -lc" in text
    assert "</dev/null" in text
    assert '>"$OUT" 2>"$ERR"' in text
    assert "controller.pid" in text and "controller.rc" in text
    assert "--max-workers 16" in text
    assert "independent short commands only" in text
    assert "session-observer" in text

