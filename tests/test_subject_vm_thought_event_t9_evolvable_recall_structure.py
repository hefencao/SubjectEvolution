from __future__ import annotations

from dataclasses import asdict, replace
import json
from pathlib import Path

from se.analysis.subject_vm_thought_event_t9_evolvable_recall_structure import assess
from se.cfg import load_config
from se.config_identity import strip_inactive_extensions
from se.experiments.subject_vm_thought_event_t9_evolvable_recall_structure import (
    ThoughtEventT9Parameters,
    run_t9_study,
)
from se.subject_vm import (
    SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SubjectVMRecallStructureEvolutionConfig,
    SubjectVMThoughtEventRecallConfig,
    validate_subject_vm_config,
)


def test_t9_disabled_structure_extension_is_removed_from_identity() -> None:
    cfg = load_config("configs/mvp_short_subject_vm_thought_event_t9_evolvable_recall_structure.json")
    raw = asdict(cfg)
    recall = raw["subject_vm"]["thought_event"].setdefault("recall", {})
    recall["schema"] = "disabled"
    recall["enabled"] = False
    recall["content_mode"] = "identity"
    recall["min_age_ticks"] = 0
    recall["max_ingress_paths"] = 0
    recall["search_per_slot_cost_units"] = 0
    recall["read_base_cost_units"] = 0
    recall["read_per_coordinate_cost_units"] = 0
    recall["ingress_per_path_cost_units"] = 0
    recall["structure_evolution"] = asdict(SubjectVMRecallStructureEvolutionConfig())
    stripped = strip_inactive_extensions(raw)
    assert "recall" not in stripped["subject_vm"]["thought_event"]


def test_t9_config_accepts_bounded_structure_evolution() -> None:
    cfg = load_config("configs/mvp_short_subject_vm_thought_event_t9_evolvable_recall_structure.json")
    evolution = SubjectVMRecallStructureEvolutionConfig(
        schema=SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=0.5,
        port_mutation_probability=0.5,
        gate_mutation_probability=0.5,
        routing_mutation_probability=0.5,
        gate_mutation_std=0.25,
        gate_min=-1.0,
        gate_max=1.0,
        birth_mutation_base_cost_units=1,
        birth_mutation_per_field_cost_units=1,
        maintenance_per_active_path_tick_cost_units=1,
        maintenance_per_routed_edge_tick_cost_units=1,
    )
    recall = SubjectVMThoughtEventRecallConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
        enabled=True,
        content_mode="identity",
        min_age_ticks=1,
        max_ingress_paths=1,
        search_per_slot_cost_units=1,
        read_base_cost_units=1,
        read_per_coordinate_cost_units=1,
        ingress_per_path_cost_units=1,
        structure_evolution=evolution,
    )
    subject_vm = replace(
        cfg.subject_vm,
        thought_event=replace(cfg.subject_vm.thought_event, recall=recall),
    )
    validate_subject_vm_config(subject_vm)


def test_t9_three_seed_smoke_qualifies_mechanism_and_neutrality(tmp_path: Path) -> None:
    parameters = ThoughtEventT9Parameters(seeds=(13201, 13202, 13203))
    report = run_t9_study(
        "configs/mvp_short_subject_vm_thought_event_t9_evolvable_recall_structure.json",
        output_dir=tmp_path / "study",
        parameters=parameters,
        overwrite=True,
    )
    result = assess(
        tmp_path / "study/study_report.json",
        output=tmp_path / "assessment.json",
        summary_output=tmp_path / "summary.md",
    )
    assert report["mutation_boundary"]["simulation_rng_consumed"] is False
    assert result["passed"] is True
    assert result["status"] == "qualified-bounded-heritable-neutralizable-recall-structure-substrate"
    assert result["mechanism_contract"]["disabled_structure_evolution_exact_inheritance"]
    assert result["mechanism_contract"]["enabled_zero_mutation_exact_inheritance"]
    assert result["mechanism_contract"]["mutated_structure_is_expressed_by_activation"]
    assert result["mechanism_contract"]["invalid_structure_deterministically_neutralized"]
    assert result["qualification"]["selection_discovered_useful_recall_claim_authorized"] is False


def test_t9_same_seed_is_deterministic(tmp_path: Path) -> None:
    parameters = ThoughtEventT9Parameters(seeds=(13201, 13202, 13203))
    a = run_t9_study(
        "configs/mvp_short_subject_vm_thought_event_t9_evolvable_recall_structure.json",
        output_dir=tmp_path / "a",
        parameters=parameters,
        overwrite=True,
    )
    b = run_t9_study(
        "configs/mvp_short_subject_vm_thought_event_t9_evolvable_recall_structure.json",
        output_dir=tmp_path / "b",
        parameters=parameters,
        overwrite=True,
    )
    assert a["study_sha256"] == b["study_sha256"]


def test_t9_formal_fixture_freezes_nine_seed_boundary() -> None:
    payload = json.loads(Path("tests/fixtures/thought_event_t9_evolvable_recall_structure.json").read_text(encoding="utf-8"))
    assert payload["seeds"] == list(range(13201, 13210))
    assert payload["passed"] is True
    assert payload["status"] == "qualified-bounded-heritable-neutralizable-recall-structure-substrate"
    assert payload["mechanism_contract"]["port_gate_routing_all_mutate"]
    assert payload["mechanism_contract"]["simulation_random_stream_consumed"] is False
    assert payload["qualification"]["multi_head_authorized"] is False
