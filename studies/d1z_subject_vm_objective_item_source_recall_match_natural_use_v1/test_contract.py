from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
import importlib.util
import json

import numpy as np
from se.subject_vm import validate_subject_vm_config

STUDY = Path(__file__).resolve().parent


def _load(name: str):
    path = STUDY / name
    spec = importlib.util.spec_from_file_location(f"source_recall_test_{name}", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


contract = _load("contract.py")
runner = _load("run_panel.py")


def test_frozen_panel_and_config_preserve_k2_natural_substrate() -> None:
    cfg = runner.subject_vm_config()
    validate_subject_vm_config(cfg)
    assert contract.PANEL_SEEDS == tuple(range(131501, 131517))
    assert contract.PANEL_TICKS == 256
    assert cfg.thought_event.recall.multi_evidence_max_results == 2
    assert cfg.thought_event.max_parent_count == 2
    assert cfg.thought_event.capacity_per_subject == 64
    assert cfg.thought_event.retention_ticks == 48
    assert cfg.activation.objective_item_capacity == 4
    all_indices, effective = runner._match_indices(cfg.activation)
    assert len(all_indices) == 16
    assert len(effective) == 8
    assert set(effective).issubset(all_indices)


def test_fresh_seed_audit_freezes_first_clean_family_and_absent_root() -> None:
    audit = json.loads((STUDY / "fresh_seed_audit.json").read_text(encoding="utf-8"))
    assert audit["audit_head"] == "ce37a01be86512593332ac60b406cdb4145f8bc7"
    assert audit["selected_seeds"] == list(contract.PANEL_SEEDS)
    assert audit["selected_family_exact_integer_token_collisions"] == []
    assert audit["all_selected_seeds_unused"] is True
    assert audit["result_root_absent_at_audit"] is True
    assert audit["candidate_family_order"][-1] == "131501..131516"


def test_neural_cut_wrapper_zeros_only_match_coordinates(monkeypatch) -> None:
    cfg = runner.subject_vm_config()
    all_indices, effective = runner._match_indices(cfg.activation)
    width = runner.subject_vm_input_port_width(cfg.activation)
    raw = np.arange(width, dtype=np.float32)[None, :] / 100.0
    raw[:, all_indices] = 0.0
    raw[0, effective[0]] = 1.0
    raw[0, effective[-1]] = 1.0

    storage = SimpleNamespace(
        cfg=cfg,
        owner_entity_id=np.asarray([101], dtype=np.uint64),
        owner_subject_id=np.asarray([1101], dtype=np.uint64),
        node_expressed=np.asarray([[True]], dtype=bool),
        node_input_port=np.asarray([[effective[0]]], dtype=np.int32),
        node_input_gate=np.asarray([[0.5]], dtype=np.float32),
        node_activation_period=np.asarray([[1]], dtype=np.uint16),
    )
    monkeypatch.setattr(runner, "_row_hashes", lambda storage, row: ("base", "learned", "elig"))
    monkeypatch.setattr(
        runner,
        "_structural_supply",
        lambda storage, rows, effective_indices, all_indices: {
            "all_abi_binding_count": 1, "effective_binding_count": 1, "bindings": []
        },
    )

    seen = {}
    def original(storage, *args, **kwargs):
        values = np.asarray(kwargs["input_values"], dtype=np.float32)
        seen.setdefault("inputs", []).append(values.copy())
        return SimpleNamespace(
            action_potentials=np.asarray([[float(values[0, effective[0]])] + [0.0] * 7], dtype=np.float32),
            feedback_plasticity=None,
        )

    kwargs = {
        "rows": np.asarray([0], dtype=np.int32), "input_values": raw.copy(), "tick": 3,
        "output_width": 8, "cognition_ordinal": 1, "recalled_tokens": None, "feedback_values": None,
    }
    intact = runner.ActivationCollector("intact")
    cut = runner.ActivationCollector("source_recall_match_neural_cut")
    intact.wrapper(original)(storage, **kwargs)
    cut.wrapper(original)(storage, **kwargs)
    intact_input, cut_input = seen["inputs"]
    nonmatch = [i for i in range(width) if i not in set(all_indices)]
    np.testing.assert_array_equal(intact_input[:, nonmatch], cut_input[:, nonmatch])
    np.testing.assert_array_equal(intact_input[:, all_indices], raw[:, all_indices])
    np.testing.assert_array_equal(cut_input[:, all_indices], 0.0)
    assert intact.records[0]["raw_input_sha256"] == cut.records[0]["raw_input_sha256"]
    assert intact.records[0]["nonmatch_input_sha256"] == cut.records[0]["nonmatch_input_sha256"]
    assert intact.records[0]["action_potential_sha256"] != cut.records[0]["action_potential_sha256"]


def _record(*, action: str, eligibility: str, match: int = 1, learned_pre: str = "l0", learned_post: str = "l0", serial: int = 0):
    return {
        "record_serial": serial, "activation_serial": serial, "batch_position": 0, "tick": serial + 1,
        "cognition_ordinal": 1, "owner_entity_id": 101, "owner_subject_id": 1101,
        "raw_input_sha256": "raw", "raw_context_sha256": "ctx", "pre_base_state_sha256": "base",
        "pre_learned_state_sha256": learned_pre, "pre_eligibility_state_sha256": "e0",
        "raw_match_values": [1.0] + [0.0] * 15, "nonmatch_input_sha256": "nonmatch",
        "effective_match_nonzero_count": match, "effective_structural_binding_count": 1,
        "action_potential_sha256": action, "post_eligibility_state_sha256": eligibility,
        "post_learned_state_sha256": learned_post, "feedback_updated_targets": 0,
    }


def test_assessor_identifies_prefix_exact_direct_use_without_inventing_learning() -> None:
    intact_record = _record(action="a1", eligibility="e1")
    cut_record = _record(action="a0", eligibility="e0")
    base = {
        "schema": contract.ARM_SCHEMA, "seed": 131501, "graph_initializer_sha256": "g",
        "input_port_schema": "schema", "input_port_width": 462,
        "founder_structural_supply": {"effective_binding_count": 1},
    }
    intact = {**base, "condition": "intact", "activation_records": [intact_record]}
    cut = {**base, "condition": "source_recall_match_neural_cut", "activation_records": [cut_record]}
    pair = contract.assess_pair(intact, cut)
    assert pair["prefix_exact_direct_action_potential_manifestation"] is not None
    assert pair["prefix_exact_eligibility_manifestation"] is not None
    assert pair["eligibility_to_write_learned_state_divergence"] is None
    assert pair["status"] == "CAUSAL_MANIFESTATION_NO_ELIGIBILITY_TO_WRITE_MEDIATION"


def test_target_contract_has_no_threshold_rescue_or_selection() -> None:
    target = contract.build_target(project=contract.PROJECT)
    assert target["panel"]["seeds"] == list(contract.PANEL_SEEDS)
    assert target["assessment"]["no_effect_size_floor"] is True
    assert target["assessment"]["no_prevalence_threshold"] is True
    assert target["assessment"]["no_panel_rescue"] is True
    assert target["selection_qualification"] is False
    assert target["V7_authorized"] is False
    assert target["source_recall_specific_learner"] is False
    assert len(target["source_identity"]) == len(contract.target_source_paths())
