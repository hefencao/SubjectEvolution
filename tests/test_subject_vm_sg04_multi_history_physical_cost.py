from __future__ import annotations

from dataclasses import asdict, replace
import json
from pathlib import Path

import numpy as np
import pytest

from se.config_identity import strip_inactive_extensions
from se.subject_vm import (
    SUBJECT_VM_ASSOCIATION_FACT_COST_SCHEMA,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ASSOCIATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B2_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMAssociationConfig,
    SubjectVMAssociationFactReadPhysicalCostConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMRegionConfig,
    SubjectVMTraceConfig,
    build_association_physical_cost_batch,
    validate_subject_vm_config,
)

SAFE_SCALE = 0.0000078125


def _stage3b2_config() -> SubjectVMConfig:
    regions = tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=1, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B2_SCHEMA,
        node_state_width=3,
        regions=regions,
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=4,
            token_clip=8.0,
            capacity_per_subject=4,
            retention_ticks=4,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.5,
            clip=2.0,
            max_age_ticks=3,
        ),
        association=SubjectVMAssociationConfig(
            schema=SUBJECT_VM_ASSOCIATION_SCHEMA,
            request_token_port=3,
            request_threshold=0.5,
            similarity_threshold=0.8,
            min_delay_ticks=1,
            max_delay_ticks=3,
        ),
    )


def _cost() -> SubjectVMAssociationFactReadPhysicalCostConfig:
    return SubjectVMAssociationFactReadPhysicalCostConfig(
        schema=SUBJECT_VM_ASSOCIATION_FACT_COST_SCHEMA,
        enabled=True,
        extra_reference_base_cost_units=1,
        extra_reference_per_coordinate_cost_units=1,
        energy_per_cost_unit=SAFE_SCALE,
    )


def test_association_fact_read_cost_prices_only_references_after_primary() -> None:
    batch = build_association_physical_cost_batch(
        tick=7,
        rows=np.asarray([2, 4, 8], dtype=np.int32),
        selected_reference_count=np.asarray([0, 1, 2], dtype=np.int64),
        cfg=_cost(),
    )
    assert batch.extra_reference_count.tolist() == [0, 0, 1]
    assert batch.extra_coordinate_reads.tolist() == [0, 0, SUBJECT_VM_MODULATION_FACT_WIDTH]
    assert batch.total_cost_units.tolist() == [0, 0, 1 + SUBJECT_VM_MODULATION_FACT_WIDTH]
    assert batch.energy_cost.tolist() == [0.0, 0.0, (1 + SUBJECT_VM_MODULATION_FACT_WIDTH) * SAFE_SCALE]


def test_association_fact_read_cost_validation_is_value_free_and_bounded() -> None:
    cfg = _stage3b2_config()
    validate_subject_vm_config(
        replace(
            cfg,
            association=replace(cfg.association, fact_read_physical_cost=_cost()),
        )
    )
    with pytest.raises(ValueError, match="price at least one operation"):
        validate_subject_vm_config(
            replace(
                cfg,
                association=replace(
                    cfg.association,
                    fact_read_physical_cost=replace(
                        _cost(),
                        extra_reference_base_cost_units=0,
                        extra_reference_per_coordinate_cost_units=0,
                    ),
                ),
            )
        )
    with pytest.raises(ValueError, match="energy_per_cost_unit"):
        validate_subject_vm_config(
            replace(
                cfg,
                association=replace(
                    cfg.association,
                    fact_read_physical_cost=replace(_cost(), energy_per_cost_unit=0.0),
                ),
            )
        )


def test_disabled_fact_read_cost_does_not_change_canonical_config_identity() -> None:
    payload = strip_inactive_extensions({"subject_vm": asdict(_stage3b2_config())})
    association = payload["subject_vm"]["association"]
    assert "fact_read_physical_cost" not in association


def test_sg04_multi_history_physical_cost_formal_fixture_and_epoch() -> None:
    fixture = json.loads(
        Path("tests/fixtures/sg04_multi_history_physical_cost.json").read_text()
    )
    assert fixture["passed"] is True
    assert fixture["qualified_source_count"] == 4
    qualification = fixture["qualification_contract"]
    assert qualification["source_physical_state_exact_count"] == 4
    assert qualification["top1_sham_exact_count"] == 4
    assert qualification["top2_proposal_exact_count"] == 4
    assert qualification["top2_action_sequence_exact_count"] == 4
    assert qualification["cost_reconstruction_exact_count"] == 4
    assert qualification["short_horizon_health_passed_count"] == 4
    assert fixture["scientific_interpretation"]["turnover_health_qualified"] is False
    assert fixture["scientific_interpretation"]["aggregation_normalization_placement_qualified"] is False
    assert fixture["scientific_interpretation"]["runtime_top2_authorized"] is False

    decision = json.loads(
        Path(
            "protocols/decisions/subject_vm_sg04_multi_history_physical_cost_v1.json"
        ).read_text()
    )
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    from se.experiments.subject_vm_short_paired_study import _canonical_sha256

    assert recorded == _canonical_sha256(unsigned)
    assert decision["physical_debit_qualified_at_safe_scale"] is True
    assert decision["turnover_health_qualified"] is False
    assert decision["runtime_multi_history_authorized"] is False

    epoch = json.loads(
        Path("protocols/epochs/subject_graph_vm_v1.json").read_text()
    )
    contract = epoch["subject_vm_sg04_multi_history_physical_cost_contract"]
    assert contract["qualified_source_count"] == 4
    assert contract["cost_units_per_extra_reference"] == 22
    assert contract["turnover_health_qualified"] is False
    assert contract["runtime_multi_history_authorized"] is False
