from dataclasses import replace

import numpy as np

from se.cfg import load_config
from se.experiments.subject_vm_temporal_policy_eligibility_geometry_g5 import (
    DEVELOPMENT_SEEDS,
    Parameters,
    _dual_neutral_config,
)
from se.experiments.subject_vm_value_action_context_generalization_g4 import BASE_CONFIG
from se.subject_vm.config import SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA


def test_g5_contract_uses_new_development_seeds_and_unit_observer_mix() -> None:
    p = Parameters()
    p.validate()
    assert p.seeds == DEVELOPMENT_SEEDS
    assert p.observer_unit_temporal_mix == 1.0


def test_g5_dual_basis_is_subject_neutral_until_graph_owned_mix_changes() -> None:
    base = load_config(BASE_CONFIG)
    p = Parameters(seeds=(DEVELOPMENT_SEEDS[0],))
    cfg = _dual_neutral_config(base, seed=DEVELOPMENT_SEEDS[0], p=p)
    assert cfg.subject_vm.eligibility.temporal_basis_schema == SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA
    assert cfg.subject_vm.eligibility.temporal_mix_clip == 4.0
    # The config enables storage capacity only.  No candidate mix or observer
    # answer is inserted into a subject-side field by the config helper.
    assert np.isfinite(cfg.subject_vm.eligibility.temporal_mix_clip)
