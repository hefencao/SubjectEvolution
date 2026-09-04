from __future__ import annotations
import inspect
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import preflight as P
import se.subject_vm.lifecycle as lifecycle


def test_minimal_profile_is_current_unified_and_isolated_from_f1_learning_stack():
    audit = P.profile_audit()
    assert audit["frozen422_to_unified_capability_diff_count"] == 5
    assert audit["frozen422_input_width"] == 58
    assert audit["unified_input_width"] == 462
    assert audit["trace_width"] == 24
    assert audit["standing_full_config_diff_count"] == 33
    assert audit["standing_outside_subject_vm_diff_count"] == 0
    assert audit["standing_topology_owner_probability"] == 0.75
    assert audit["ecological_topology_owner_probability"] == 0.01
    assert audit["node_input_probability"] == audit["node_trace_probability"] == 0.65
    assert audit["node_expression_probability"] == audit["node_output_probability"] == audit["edge_expression_probability"] == 0.0
    assert audit["nglk_enabled"] is True
    assert audit["feedback_ingress_evolution_enabled"] is False
    assert audit["feedback_plasticity_evolution_enabled"] is False
    assert audit["interaction_event_reception_enabled"] is False


def test_small_paired_birth_smoke_preserves_marginals_and_nglk_host_contract():
    result = P._run_chunk(0, 256)
    assert result["births"] == 256
    assert result["stream_mismatch"] == 0
    assert result["topology_accounting_nglk_on"] == result["topology_accounting_nglk_off"]
    assert result["nglk_on_same_host_births"] == result["active_input_trace_births"]
    assert result["nglk_off_same_host_births"] <= result["active_input_trace_births"]


def test_generic_topology_mutator_is_semantic_blind_to_movement_currentness():
    source = inspect.getsource(lifecycle._mutate_topology_row)
    for forbidden in ("MOVE_SOCIAL", "observed-current", "currentness", "partner_entity", "fitness"):
        assert forbidden not in source


def test_report_identity_and_mechanical_boundaries():
    data = P.verify_report()
    assert data["mechanical_identity_budget"] == 65_536
    assert data["simulation_runs"] == data["simulation_step_calls"] == data["fresh_scientific_runs"] == 0
    assert data["future_seed_family_selected"] is False
    assert data["paired_nglk_contract"]["stream_mismatch_count"] == 0
    assert data["paired_nglk_contract"]["topology_accounting_exact_between_nglk_on_off"] is True
    assert data["paired_nglk_contract"]["nglk_on_same_host_births"] == data["paired_nglk_contract"]["active_input_trace_births"]
    assert data["cost_reconstruction"]["exact"] is True
    assert data["inheritance_fixture"]["generic_structural_inheritance_exact"] is True
    assert data["role_neutral_coordinate_supply"]["input_active_coordinate_support_count"] == 462
    assert data["role_neutral_coordinate_supply"]["trace_active_coordinate_support_count"] == 24
    assert data["descriptive_address_projection"]["used_for_identity_selection"] is False
    assert data["descriptive_address_projection"]["used_as_scientific_prevalence"] is False
    assert data["descriptive_address_projection"]["direct_observed_current_matching_trace_nglk_on"] > 0
