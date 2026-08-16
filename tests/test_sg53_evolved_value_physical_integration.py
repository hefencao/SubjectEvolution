import numpy as np

from se.experiments import subject_vm_evolved_value_physical_attribution_integration_sg53 as sg53


def test_identity_donor_ignores_gate_and_uses_lineage_then_entity_identity():
    rows = np.asarray([2, 4, 6, 8], dtype=np.int32)
    lineages = np.asarray([0, 0, 50, 0, 40, 0, 40, 0, 70], dtype=np.uint64)
    entity_ids = np.asarray([0, 0, 900, 0, 800, 0, 700, 0, 600], dtype=np.uint64)
    # Minimum living lineage is 40; within it entity 700 (row 6) wins identity tie-break.
    assert sg53._identity_donor(rows, lineages=lineages, entity_ids=entity_ids) == 6


def test_route_audit_forbids_result_baked_donor_selection():
    audit = sg53.route_audit()
    assert audit["sg52_hidden_proxy_extended"] is False
    assert audit["donor_rule_reads_gate"] is False
    assert audit["donor_rule_reads_fitness"] is False
    assert audit["donor_rule_reads_context_observer"] is False
    assert audit["population_mean_synthesizes_donor"] is False
    assert audit["top_k_or_winner_synthesizes_donor"] is False
    assert audit["donor_coordinate"] == "resolution_resource_delta.0"
    assert audit["controlled_value_role"] == "fixture-health-control-only"


def test_frozen_panel_shape_and_loss_owner_are_exact():
    p = sg53.Parameters(); p.validate()
    payload = sg53.target_payload()
    assert payload["expected_selection_records"] == 4
    assert payload["expected_physical_records"] == 96
    assert payload["development_success_threshold"] is None
    assert sg53.DONOR_NODE == int(sg53.sg52f.FACT_NODES[sg53.DONOR_COORDINATE_INDEX])
    assert sg53.sg38.CONTROLLED_LOSS_FEEDBACK_PORT >= 0
