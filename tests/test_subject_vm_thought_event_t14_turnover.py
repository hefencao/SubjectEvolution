from pathlib import Path
import json

from se.cfg import load_config
from se.experiments.subject_vm_thought_event_t14_turnover import _merge_turnover_subject_vm

TURNOVER = Path("studies/d1n_staged_turnover_qualification_v1/frozen/qualification/source_config.json")
SUBJECT_VM = Path("configs/mvp_short_subject_vm_thought_event_t13_physical_cost.json")


def test_t14_derived_source_resolves_routing_ownership(tmp_path: Path) -> None:
    merged = _merge_turnover_subject_vm(TURNOVER, SUBJECT_VM, tmp_path / "merged.json")
    cfg = load_config(merged)
    assert cfg.world.initial_entities == 128
    assert cfg.world.max_entities == 2048
    assert cfg.entities.reproduction_threshold == 1.8
    assert cfg.subject_vm.enabled is True
    assert cfg.knowledge.enabled is False
    assert cfg.differentiation.enabled is False
    assert cfg.functional_modules.enabled is True
    assert cfg.physiology.enabled is True


def test_t14_formal_fixture_freezes_qualification_failure() -> None:
    fixture = json.loads(Path("tests/fixtures/thought_event_t14_turnover.json").read_text())
    assert fixture["project_version"] == "0.177.0"
    assert fixture["passed"] is False
    assert fixture["status"] == "t14-turnover-qualification-failed"
    assert fixture["turnover_contract"]["ready_seed_count"] == 0
    assert fixture["turnover_contract"]["real_births_and_deaths_used"] is True
    assert fixture["turnover_contract"]["equal_cost_content_and_no_recall_controls_exact"] is True
    for seed in fixture["per_seed"]:
        assert seed["health_ready_by_arm"]["accounting-only"] is True
        assert seed["health_ready_by_arm"]["physical-identity"] is False
        assert seed["health_ready_by_arm"]["zero-content-equal-cost-control"] is False
        assert seed["health_ready_by_arm"]["no-recall-cost-matched-control"] is False
        assert seed["equal_cost_controls_exact"] is True
        assert seed["equal_cost_world_state_exact"] is True
        assert seed["identity_has_recall_parent_links"] is True
        assert seed["no_recall_control_has_no_parent_links"] is True
