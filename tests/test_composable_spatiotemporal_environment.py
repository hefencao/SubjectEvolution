from __future__ import annotations

from dataclasses import asdict, replace
import json
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.config_identity import strip_inactive_extensions
from se.env.diversity import (
    COMPOSABLE_SPATIOTEMPORAL_ENVIRONMENT_SCHEMA,
    MOVING_PROVINCE_COMPONENT_SCHEMA,
    composable_resource_target_fraction,
    normalized_grid,
    resource_field_component,
)
from se.env.gpu import DeviceEnvironment
from se.env.world import Environment
from se.runtime.sim import Simulation


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs" / "mvp_short_composable_spatiotemporal_resources.json"
LEGACY = ROOT / "configs" / "mvp_short_d3d_persistent_resource_renewal_longrun.json"


def _grid(cfg):
    yy, xx = np.mgrid[0 : cfg.world.grid_y, 0 : cfg.world.grid_x]
    return normalized_grid(
        xx,
        yy,
        grid_x=cfg.world.grid_x,
        grid_y=cfg.world.grid_y,
        xp=np,
    )


def test_composable_config_loads_four_independent_component_lists() -> None:
    cfg = load_config(CONFIG)
    validate_config(cfg)
    assert cfg.environment.schema == COMPOSABLE_SPATIOTEMPORAL_ENVIRONMENT_SCHEMA
    assert [len(items) for items in cfg.environment.resource_field_components] == [
        3,
        3,
        3,
        3,
    ]
    assert all(
        any(item.schema == MOVING_PROVINCE_COMPONENT_SCHEMA for item in items)
        for items in cfg.environment.resource_field_components
    )


def test_each_component_is_zero_mean_and_unit_bounded() -> None:
    cfg = load_config(CONFIG)
    xnorm, ynorm = _grid(cfg)
    for channel in cfg.environment.resource_field_components:
        for component in channel:
            values = resource_field_component(
                component, xnorm, ynorm, tick=71, xp=np
            )
            assert abs(float(values.mean(dtype=np.float64))) < 2.0e-15
            assert float(np.max(np.abs(values))) <= 1.0 + 1.0e-12
            assert float(np.max(np.abs(values))) > 0.99


def test_compositor_preserves_channel_means_across_time() -> None:
    cfg = load_config(CONFIG)
    xnorm, ynorm = _grid(cfg)
    fields = []
    for tick in (0, 37, 113, 251):
        target = composable_resource_target_fraction(
            cfg.environment, xnorm, ynorm, tick=tick, xp=np
        )
        fields.append(target)
        assert np.allclose(
            target.mean(axis=(1, 2), dtype=np.float64),
            cfg.environment.resource_field_baselines,
            atol=2.0e-14,
            rtol=0.0,
        )
        assert float(target.min()) >= cfg.environment.resource_field_floor
        assert float(target.max()) <= cfg.environment.resource_field_ceiling
    assert all(not np.array_equal(fields[0][index], fields[-1][index]) for index in range(4))
    assert len({field[index].tobytes() for index, field in enumerate(fields)}) == 4


def test_moving_province_peak_changes_location_without_mean_change() -> None:
    cfg = load_config(CONFIG)
    xnorm, ynorm = _grid(cfg)
    province = next(
        item
        for item in cfg.environment.resource_field_components[0]
        if item.schema == MOVING_PROVINCE_COMPONENT_SCHEMA
    )
    start = resource_field_component(province, xnorm, ynorm, tick=0, xp=np)
    moved = resource_field_component(
        province,
        xnorm,
        ynorm,
        tick=province.temporal_period,
        xp=np,
    )
    assert np.unravel_index(int(np.argmax(start)), start.shape) != np.unravel_index(
        int(np.argmax(moved)), moved.shape
    )
    assert abs(float(start.mean())) < 2.0e-15
    assert abs(float(moved.mean())) < 2.0e-15


def test_cpu_and_device_composable_fields_match_exactly() -> None:
    cfg = load_config(CONFIG)
    host = Environment(cfg)
    device = DeviceEnvironment(cfg, backend="cpu")
    assert np.array_equal(host.resources, device.resources)
    for tick in (1, 2, 17, 39):
        host.update(tick)
        device.update(tick)
        assert np.array_equal(host.resources, device.resources)
        assert np.array_equal(
            host.resource_renewal_source_step,
            device.resource_renewal_source_step,
        )
        assert np.array_equal(
            host.resource_renewal_sink_step,
            device.resource_renewal_sink_step,
        )


def test_checkpoint_resume_preserves_composable_resource_trajectory(tmp_path: Path) -> None:
    cfg = load_config(CONFIG)
    continuous = Simulation(cfg, tmp_path / "continuous", backend="cpu")
    resumed_source = Simulation(cfg, tmp_path / "source", backend="cpu")
    for _ in range(9):
        continuous.step()
        resumed_source.step()
    checkpoint = resumed_source.save_full_checkpoint(tmp_path / "source.sechk")
    resumed = Simulation.from_checkpoint(
        checkpoint, tmp_path / "resumed", backend="cpu", until_tick=18
    )
    for _ in range(9):
        continuous.step()
        resumed.step()
    assert continuous.tick == resumed.tick == 18
    assert np.array_equal(continuous.environment.resources, resumed.environment.resources)
    assert np.array_equal(
        continuous.environment.total_resource_renewal_source,
        resumed.environment.total_resource_renewal_source,
    )
    assert np.array_equal(
        continuous.environment.total_resource_renewal_sink,
        resumed.environment.total_resource_renewal_sink,
    )


def test_old_config_identity_strips_inert_compositor_defaults() -> None:
    cfg = load_config(LEGACY)
    effective = strip_inactive_extensions(asdict(cfg))
    environment = effective["environment"]
    assert "resource_field_components" not in environment
    assert "resource_field_baselines" not in environment
    assert "resource_field_floor" not in environment
    assert "resource_field_ceiling" not in environment


def test_non_composable_schema_rejects_hidden_components() -> None:
    cfg = load_config(CONFIG)
    invalid = replace(
        cfg,
        environment=replace(
            cfg.environment,
            schema="persistent-multiscale-four-resource-renewal-v3",
        ),
    )
    with pytest.raises(ValueError, match="require the composable"):
        validate_config(invalid)


def test_component_amplitude_budget_prevents_hidden_global_clipping() -> None:
    cfg = load_config(CONFIG)
    first = cfg.environment.resource_field_components[0][0]
    invalid_channel = (
        replace(first, amplitude=0.43),
        *cfg.environment.resource_field_components[0][1:],
    )
    invalid = replace(
        cfg,
        environment=replace(
            cfg.environment,
            resource_field_components=(
                invalid_channel,
                *cfg.environment.resource_field_components[1:],
            ),
        ),
    )
    with pytest.raises(ValueError, match="floor/ceiling-preserving budget"):
        validate_config(invalid)


def test_composable_open_system_ledger_closes() -> None:
    cfg = load_config(CONFIG)
    environment = Environment(cfg)
    initial = environment.resources.sum(axis=(1, 2), dtype=np.float64)
    for tick in range(1, 101):
        environment.update(tick)
    final = environment.resources.sum(axis=(1, 2), dtype=np.float64)
    residual = (
        initial
        + environment.total_resource_renewal_source
        - environment.total_resource_renewal_sink
        - final
        + environment.total_resource_field_roundoff
    )
    scale = np.maximum(1.0, np.maximum(np.abs(initial), np.abs(final)))
    assert np.max(np.abs(residual) / scale) < 8.0e-10
    assert np.all(environment.total_resource_renewal_source > 0.0)
    assert np.all(environment.total_resource_renewal_sink > 0.0)


def test_run_manifest_describes_mechanism_without_ecology_qualification(
    tmp_path: Path,
) -> None:
    cfg = load_config(CONFIG)
    cfg = replace(
        cfg,
        run=replace(
            cfg.run,
            ticks=2,
            metrics_period=1,
            checkpoint_period=2,
            evolution_evaluation_period=2,
        ),
    )
    simulation = Simulation(cfg, tmp_path / "run", backend="cpu")
    simulation.run(until_tick=2)
    manifest = json.loads(
        (tmp_path / "run" / "run_manifest.json").read_text(encoding="utf-8")
    )
    dynamics = manifest["environment_resource_dynamics"]
    assert dynamics["schema"] == COMPOSABLE_SPATIOTEMPORAL_ENVIRONMENT_SCHEMA
    assert dynamics["renewal_contract"] == (
        "composable-moving-target-source-sink-v5"
    )
    assert dynamics["component_count_by_channel"] == [3, 3, 3, 3]
    assert dynamics["component_spatial_mean_contract"] == "zero"
    assert dynamics["global_material_feedback"] is False
    assert dynamics["entity_state_feedback"] is False
    assert dynamics["lineage_feedback"] is False
    assert dynamics["group_feedback"] is False


def test_environment_decision_freezes_mechanism_only_boundary() -> None:
    decision = json.loads(
        (
            ROOT
            / "protocols"
            / "decisions"
            / "environment_composable_spatiotemporal_resources_v1.json"
        ).read_text(encoding="utf-8")
    )
    from se.experiments.subject_vm_short_paired_study import _canonical_sha256

    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["runtime_default_enabled"] is False
    assert decision["formal_environment_plurality_audit_authorized"] is False
    assert "environmental plurality" in decision["not_qualified"]
    assert decision["mechanism_contract"]["global_material_feedback"] is False
    assert decision["mechanism_contract"]["lineage_feedback"] is False
