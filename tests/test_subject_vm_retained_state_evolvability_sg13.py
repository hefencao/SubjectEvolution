from dataclasses import asdict, replace

import numpy as np
import pytest

from se.cfg import load_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.experiments.subject_vm_retained_state_evolvability_sg13 import _cfg, _runtime, _birth, run
from se.subject_vm import SubjectVMTopologyEvolutionConfig, validate_subject_vm_config


def test_sg13_retention_mutation_creates_real_cross_tick_retained_state() -> None:
    result = run()
    assert result["qualified"] is True
    assert result["control"]["child_retention"] == 0.0
    assert result["control"]["tick2_zero_input_state"] == 0.0
    assert 0.0 < result["treatment"]["child_retention"] <= 1.0
    assert result["treatment"]["tick2_zero_input_state"] > 0.0
    assert result["treatment"]["topology_accounting"]["node_retention_mutations"] == 1
    assert result["node_retention_is_structural"] is True
    assert result["reads_action"] is False and result["reads_feedback"] is False
    assert result["reads_value"] is False and result["reads_outcome"] is False


def test_sg13_zero_mutation_inherits_nonzero_retention_exactly() -> None:
    cfg = _cfg(mutate_retention=False)
    runtime = _runtime(cfg)
    storage = runtime.storage
    assert storage is not None
    storage.node_retention[0, 0] = np.float32(0.625)
    _birth(runtime, child_entity=9002, child_subject=9902)
    assert float(storage.node_retention[1, 0]) == pytest.approx(0.625)
    assert runtime.topology_evolution_accounting.node_retention_mutations == 0


def test_sg13_new_disabled_fields_preserve_legacy_topology_identity() -> None:
    base = load_config("configs/mvp_small.json")
    legacy = _cfg(mutate_retention=False)
    payload = strip_inactive_extensions(asdict(replace(base, subject_vm=legacy)))
    topology = payload["subject_vm"]["topology_evolution"]
    assert "node_retention_probability" not in topology
    assert "retention_mutation_std" not in topology
    assert "retention_min" not in topology
    assert "retention_max" not in topology
    explicit_defaults = replace(
        legacy,
        topology_evolution=replace(
            legacy.topology_evolution,
            node_retention_probability=0.0,
            retention_mutation_std=0.0,
            retention_min=0.0,
            retention_max=0.0,
        ),
    )
    assert config_sha256(replace(base, subject_vm=legacy)) == config_sha256(
        replace(base, subject_vm=explicit_defaults)
    )


def test_sg13_retention_mutation_parameters_are_not_dormant_when_disabled() -> None:
    cfg = _cfg(mutate_retention=False)
    bad = replace(
        cfg,
        topology_evolution=replace(cfg.topology_evolution, retention_mutation_std=0.1),
    )
    with pytest.raises(ValueError, match="disabled subject_vm retention mutation"):
        validate_subject_vm_config(bad)
