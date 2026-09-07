from studies.knowledge_compositional_donor_source_health_f_balanced_paired_swap_preflight_v1.preflight import build_preflight

VALUE = build_preflight()


def test_all_source_facts_pass() -> None:
    assert VALUE["source_fact_passed"] == VALUE["source_fact_total"] == 20


def test_actual_common_mask_support_is_nontrivial_without_becoming_a_formal_gate() -> None:
    audit = VALUE["actual_common_mask_audit"]
    assert audit["empirical_detection_adjusted_common_mask_percent"] > 20.0
    assert audit["formal_source_must_use_its_actual_sensor_quality_and_D0R"] is True
    assert audit["quality_curve_is_observer_only_not_formal_gate"] is True


def test_swap_and_contrast_arms_have_exact_common_identity_mask_surface() -> None:
    audit = VALUE["actual_common_mask_audit"]
    assert audit["orientation_identity_mask_exact_all_contexts"] is True
    assert audit["three_contrasts_identity_mask_exact_all_contexts"] is True


def test_production_rng_matches_detection_adjusted_mechanical_expectation() -> None:
    assert VALUE["actual_common_mask_audit"]["empirical_vs_analytic_absolute_error"] < 0.04


def test_private_capacity_is_not_a_pre_action_leak() -> None:
    audit = VALUE["hidden_capacity_nonleakage_audit"]
    assert audit["pre_mask_residual_exact_alias"] is True
    assert audit["working_set_capacity_only_twin_exact"] is True


def test_private_capacity_still_controls_world_settlement() -> None:
    audit = VALUE["hidden_capacity_nonleakage_audit"]
    assert audit["neutral_world_progress"] == 0.0
    assert audit["hidden_world_progress"] > 0.0


def test_no_fresh_or_runtime_change() -> None:
    assert VALUE["fresh_scientific_runs"] == 0
    assert VALUE["formal_target_frozen"] is False
    assert VALUE["shared_runtime_change"] is False
