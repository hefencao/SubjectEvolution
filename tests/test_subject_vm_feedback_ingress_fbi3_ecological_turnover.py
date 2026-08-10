from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from se.experiments.subject_vm_feedback_ingress_fbi3_ecological_turnover import (
    D1N_CONTRACT_SHA256,
    Parameters,
    _base_config,
    _prepare_source,
    _subject_vm_config,
)
from se.subject_vm import SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA


TARGET = Path("protocols/targets/subject_vm_feedback_ingress_fbi3_ecological_turnover_v1.json")
TURNOVER = Path("studies/d1n_staged_turnover_qualification_v1/frozen/qualification/source_config.json")
BASE = Path("configs/mvp_small.json")
HEALTH = Path("studies/d1n_staged_turnover_qualification_v1/protocol/source_health.json")


def test_fbi3_preregistered_target_freezes_source_scaffold_and_no_rescue() -> None:
    payload = json.loads(TARGET.read_text(encoding="utf-8"))
    assert payload["status"] == "PREREGISTERED"
    assert payload["seeds"] == [13801, 13802, 13803]
    assert payload["arms"] == ["accounting-only", "physical-cost"]
    assert payload["source_health_contract_canonical_sha256"] == D1N_CONTRACT_SHA256
    frozen = payload["frozen_parameters"]
    assert frozen["branch_ticks"] == 480
    assert frozen["scaffold_nodes"] == 8
    assert frozen["founder_feedback_paths"] == 0
    assert frozen["energy_per_cost_unit"] == 7.8125e-06
    assert len(payload["no_rescue"]) >= 5
    assert "general Subject Graph topology evolvability" in payload["what_result_does_not_authorize"]


def test_fbi3_source_merge_strips_legacy_optional_knowledge_router(tmp_path: Path) -> None:
    p = Parameters()
    cfg = _base_config(TURNOVER, BASE, tmp_path / "merged.json", p)
    assert not cfg.knowledge.enabled
    assert not cfg.knowledge.policy_influence_enabled
    assert not cfg.knowledge.latent_policy_enabled
    assert not cfg.knowledge.working_memory_enabled
    assert cfg.subject_vm.feedback_ingress.schema == SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA
    assert cfg.subject_vm.feedback_ingress.enabled
    assert not cfg.subject_vm.feedback_ingress.evolution.enabled
    assert not cfg.subject_vm.feedback_ingress.physical_cost.enabled


def test_fbi3_scaffold_is_symmetric_zero_feedback_and_source_step_neutral(tmp_path: Path) -> None:
    p = Parameters()
    cfg = _base_config(TURNOVER, BASE, tmp_path / "merged.json", p)
    source = _prepare_source(cfg, seed=13801, output=tmp_path / "seed", p=p)
    scaffold = source["scaffold"]
    assert scaffold["rows"] == 128
    assert scaffold["expressed_nodes_per_row"] == 8
    assert scaffold["output_ports"] == list(range(8))
    assert scaffold["founder_feedback_paths_total"] == 0
    assert not scaffold["world_state_used"]
    assert not scaffold["outcome_used"]
    assert not scaffold["lineage_performance_used"]
    assert not scaffold["semantic_action_role_used"]
    assert not scaffold["general_graph_topology_evolution_authorized"]
    assert all(source["source_neutrality"].values())


def test_fbi3_branch_configs_differ_only_by_physical_settlement() -> None:
    p = Parameters()
    accounting = _subject_vm_config(p, evolution=True, physical=False)
    physical = _subject_vm_config(p, evolution=True, physical=True)
    assert accounting.feedback_ingress.evolution == physical.feedback_ingress.evolution
    assert not accounting.feedback_ingress.physical_cost.enabled
    assert physical.feedback_ingress.physical_cost.enabled
    assert physical.feedback_ingress.physical_cost.active_path_cost_units == 2
    assert physical.feedback_ingress.physical_cost.energy_per_cost_unit == 7.8125e-06
    assert accounting.activation == physical.activation
    assert accounting.regions == physical.regions
