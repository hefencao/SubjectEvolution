from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v1 import contract


def test_assignment_and_task_config_contract() -> None:
    units = contract.task_units()
    assert len(units) == 16
    assert len({unit["task_seed"] for unit in units}) == 16
    assert [contract.assignment(i)["E_hidden_X"] for i in range(8)] == [0, 1, 2, 3, 0, 1, 2, 3]
    assert sorted(contract.assignment(i)["F_hidden_Y"] for i in range(8)) == [0, 0, 1, 1, 2, 2, 3, 3]
    assert sorted(contract.assignment(i)["F_fixed_raw_coordinate"] for i in range(8)) == [0, 0, 1, 1, 2, 2, 3, 3]
    assert all(sorted(p) == [0, 1, 2, 3] for p in contract.F_SLOT_PERMUTATIONS)
    cfg = contract.subject_vm_task_config()
    assert cfg.structured_operation_field_readout.enabled
    assert not cfg.founder_initialization.enabled
    assert cfg.feedback_plasticity.eligibility_source_schema == "sampled-policy-decision-v1"
    assert cfg.topology_evolution.node_structured_operation_field_readout_probability == 0.0


def test_frozen_f_sources_retain_four_way_role_geometry() -> None:
    import numpy as np
    from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1.preflight import _is_vertex, _rowspace_basis

    with np.load(contract.SOURCE_SNAPSHOT, allow_pickle=False) as source:
        expressed = np.asarray(source["F__node_expressed"], dtype=bool)
        coeff = np.asarray(source["F__node_structured_operation_field_readout_coeff"], dtype=np.float64)
    descriptors = np.asarray(contract.F_ROLE_DESCRIPTORS, dtype=np.float64)
    assert np.linalg.matrix_rank(descriptors - descriptors.mean(axis=0)) == 3
    for source_ordinal in range(contract.SOURCE_COUNT):
        basis = _rowspace_basis(coeff[source_ordinal, expressed[source_ordinal], 5:11])
        projected = (descriptors @ basis.T).T
        assert all(_is_vertex(projected, role) for role in range(4))


def test_task_fixture_does_not_change_86d_or_source_snapshot() -> None:
    from se.subject_vm.config import subject_vm_input_port_width
    import json

    manifest = json.loads(contract.SOURCE_MANIFEST.read_text(encoding="utf-8"))
    assert contract.file_sha256(contract.SOURCE_SNAPSHOT) == manifest["file_sha256"]
    for task, samples in (("E", 1), ("F", 2)):
        cfg = contract.task_config(1, task)
        assert cfg.policy.partner_samples == samples
        assert cfg.subject_vm.activation.entity_reference_capacity == 5
        assert subject_vm_input_port_width(cfg.subject_vm.activation) == 86
    assert contract.WARMUP_STEP_BUDGET == 48
    assert contract.TRAINING_STEP_BUDGET == 2048
    assert contract.READOUT_STEP_BUDGET == 120
    assert contract.TOTAL_STEP_BUDGET == 2216
