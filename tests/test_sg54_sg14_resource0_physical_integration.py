from pathlib import Path
import hashlib
import json

import numpy as np

from se.experiments import subject_vm_sg14_evolved_value_physical_integration_sg54 as sg54


def test_identity_hash_panel_is_deterministic_and_identity_only():
    rows = np.asarray([2, 4, 6, 8, 10, 12, 14, 16, 18, 20], dtype=np.int32)
    entity_ids = np.arange(1000, 1021, dtype=np.uint64)
    first = sg54._identity_hash_panel(rows, entity_ids=entity_ids, seed=54001, panel_size=8)
    second = sg54._identity_hash_panel(rows[::-1], entity_ids=entity_ids, seed=54001, panel_size=8)
    assert first == second
    assert len(first) == 8
    assert len(set(first)) == 8


def test_route_audit_forbids_result_conditioned_donor_selection():
    audit = sg54.route_audit()
    assert audit["sg52_hidden_proxy_extended"] is False
    assert audit["selection_owner"].startswith("SG-14")
    assert audit["donor_rule_reads_gate"] is False
    assert audit["donor_rule_reads_gate_sign_or_magnitude"] is False
    assert audit["donor_rule_reads_fitness"] is False
    assert audit["donor_rule_reads_useful_score"] is False
    assert audit["donor_rule_reads_lineage_performance"] is False
    assert audit["donor_rule_reads_physical_outcome"] is False
    assert audit["zero_gate_donor_replaced"] is False
    assert audit["other_nonzero_coordinate_remapping_forbidden"] is True
    assert audit["donor_coordinate"] == "resolution_resource_delta.0"


def test_frozen_panel_shape_and_owner_alignment():
    p = sg54.Parameters(); p.validate()
    payload = sg54.target_payload()
    assert payload["expected_selection_records"] == 2
    assert payload["expected_donors"] == 16
    assert payload["expected_donor_physical_records"] == 256
    assert payload["expected_control_physical_records"] == 16
    assert payload["expected_physical_records"] == 272
    assert payload["development_success_threshold"] is None
    assert sg54.DONOR_NODE == sg54.sg14.RESOURCE0_NODE
    assert sg54.DONOR_FEEDBACK_PORT == sg54.sg14.RESOURCE0_PORT
    assert sg54.DONOR_FEEDBACK_PORT == sg54.sg38.CONTROLLED_LOSS_FEEDBACK_PORT


def test_negative_donor_gate_is_installed_verbatim_and_acquired_state_starts_zero(tmp_path: Path):
    _, audit = sg54._physical_base(
        physical_seed=54101,
        world="exposure-causal",
        recoding="rest-contained",
        integration_arm="evolved-intact",
        donor_gate=-0.37,
        runtime_dir=tmp_path / "physical",
    )
    assert audit["mapping_exact"] is True
    assert np.float32(audit["installed_modulation_gate"]) == np.float32(-0.37)
    assert audit["feedback_port_matches_sg14_resource0"] is True
    assert audit["feedback_port_matches_fixed_physical_loss"] is True
    assert audit["fresh_acquired_node_l1"] == 0.0
    assert audit["fresh_acquired_edge_l1"] == 0.0


def test_frozen_target_keeps_scientific_sources_while_active_mainline_doc_may_evolve():
    root = Path(__file__).resolve().parents[1]
    target_path = root / "studies/d1z_sg14_evolved_value_physical_attribution_integration_sg54_v1/target.json"
    target = json.loads(target_path.read_text(encoding="utf-8"))
    assert target["canonical_sha256"] == "391b440be46f8c1efb14915f8e3ed576785192b231de5ca4abc2e7fbd243772c"
    core = {k: v for k, v in target.items() if k not in {"canonical_sha256", "source_identity"}}
    assert core == sg54.target_payload()
    historical_live_bound_path = "docs/迭代/v0.193_思维链分层归因主实验链路.md"
    active_authority = "docs/alignment/THOUGHT_ATTRIBUTION_MAINLINE.md"
    for row in target["source_identity"]:
        if row["path"] == historical_live_bound_path:
            continue
        path = root / row["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"], row["path"]
    # Frozen SG-54 details belong to the result owner; the active alignment only keeps stable boundaries.
    stage = (root / active_authority).read_text(encoding="utf-8")
    result = (root / "docs/results/SG54_SG14_RESOURCE0_PHYSICAL_INTEGRATION_DEVELOPMENT.md").read_text(encoding="utf-8")
    assert "分层归因的任何正面或负面结果都不自动授权" in stage
    assert "SG-54" in result
    assert "resource0" in result
    assert "donor selector 不读取 gate/sign/fitness/outcome" in result
