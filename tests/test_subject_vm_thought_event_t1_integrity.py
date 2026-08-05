from __future__ import annotations

import hashlib
import json
from pathlib import Path

from se.analysis.subject_vm_thought_event_t1_integrity import verify


def test_thought_event_t1_integrity_and_protocol_checksum(tmp_path: Path) -> None:
    output = tmp_path / "integrity.json"
    report = verify(output)
    assert report["passed"] is True
    assert report["action_potential_identity"] is True
    assert report["authoritative_graph_state_identity"] is True
    assert report["legacy_trace_state_identity"] is True
    assert report["forward_recall_enabled"] is False
    assert report["parent_count_for_runtime_t1"] == 0
    protocol = json.loads(
        Path("protocols/decisions/subject_vm_thought_event_t1_v1.json").read_text(
            encoding="utf-8"
        )
    )
    assert (
        protocol["integrity_gate"]["integrity_assessment_sha256"]
        == report["assessment_sha256"]
    )


def test_epoch_contract_marks_t1_through_t13_completed_with_t14_next() -> None:
    epoch = json.loads(
        Path("protocols/epochs/subject_graph_vm_v1.json").read_text(encoding="utf-8")
    )
    assert epoch["project_version"] == "0.176.0"
    assert epoch["current_stage"] == "thought-event-t13-physical-cost-frozen"
    assert epoch["thought_event_t1_contract"]["forward_recall"] is False
    design = epoch["thought_event_language_design_contract"]
    assert design["t1_unified_arena_implemented"] is True
    assert design["t2_read_only_audit_completed"] is True
    assert design["t3_mechanism_smoke_completed"] is True
    assert design["t4_delayed_recovery_completed"] is True
    assert design["t5_graph_transformation_completed"] is True
    assert design["t6_cross_coordinate_composition_completed"] is True
    assert design["t6_historical_current_source_composition"] is True
    assert design["t7_multigeneration_recomposition_completed"] is True
    assert design["t7_composed_child_as_next_parent"] is True
    assert design["t8_chain_dynamics_completed"] is True
    assert design["t9_evolvable_recall_structure_completed"] is True
    assert design["t9_birth_mutation_deterministic_from_stable_identity"] is True
    assert design["t9_invalid_structure_neutralization"] is True
    assert design["t10_source_health_audit_authorized"] is True
    assert design["t10_source_health_audit_completed"] is True
    assert design["t10_natural_selection_claim_authorized"] is False
    assert design["t11_selection_separation_audit_authorized"] is True
    assert design["t11_selection_separation_audit_completed"] is True
    assert design["t11_downstream_expression_selection_response_observed"] is True
    assert design["t11_cost_support_source_balanced"] is False
    assert design["t11_natural_selection_claim_authorized"] is False
    assert design["t12_phenotype_sensitive_cost_substrate_authorized"] is True
    assert design["t12_phenotype_sensitive_cost_substrate_completed"] is True
    assert design["t12_energy_debited"] is False
    assert design["t13_physical_cost_coupling_audit_authorized"] is True
    assert design["t13_physical_cost_coupling_completed"] is True
    assert design["t13_turnover_qualified"] is False
    assert design["t14_turnover_qualification_authorized"] is True
    assert design["next_implementation_stage"].startswith("T14-")


def test_thought_event_documentation_keeps_language_blocked_and_t13_narrow() -> None:
    text = Path("docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md").read_text(
        encoding="utf-8"
    )
    assert "T4：延迟信息恢复与 lineage echo 审计" in text
    assert "T5：图中介 parent-child 变换审计" in text
    assert "T6：跨 coordinate 历史—当前图组合审计" in text
    assert "T7：多代重组合审计" in text
    assert "T8：有界链动力学审计" in text
    assert "T9：可演化 recall 结构底物" in text
    assert "T10：source-health 与遗传变异审计" in text
    assert "T11：共享 source 选择分离审计" in text
    assert "T12：表型敏感、价值中立的结构成本" in text
    assert "T13：价值中立的物理成本耦合" in text
    assert "不能自动升级为完整思维链" in text
    assert "communication interface" in text
