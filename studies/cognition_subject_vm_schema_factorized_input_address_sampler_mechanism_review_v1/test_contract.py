from __future__ import annotations

import json
from pathlib import Path

import importlib.util

_SPEC = importlib.util.spec_from_file_location("v0555_review", Path(__file__).with_name("review.py"))
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)
build_review = _MOD.build_review

ROOT = Path(__file__).resolve().parent


def test_review_is_deterministic_and_zero_simulation() -> None:
    a = build_review(); b = build_review()
    assert a == b
    assert a['simulation_runs'] == 0
    assert a['simulation_step_calls'] == 0
    assert a['fresh_scientific_runs'] == 0


def test_extension_impossibility_routes_to_local_mass_invariant() -> None:
    r = build_review()['normalized_extension_impossibility']
    assert r['can_preserve_all_old_absolute_leaf_probabilities'] is False
    assert r['admitted_replacement_invariant'] == 'subtree-local mass preservation under extension'


def test_mechanism_admission_is_generic_default_off_and_flat_compatible() -> None:
    r = build_review()
    c = r['engineering_contract']
    assert c['mechanism_admitted'] is True
    assert c['canonical_factorized_descriptor_required'] is True
    assert c['descriptor_must_be_bijective_with_existing_flat_port'] is True
    assert c['new_sampler_must_be_default_off'] is True
    assert c['runtime_storage_checkpoint_flat_port_may_remain_unchanged'] is True
    assert c['task_semantic_weights_allowed'] is False
    assert c['production_disable_probability_selected'] is False


def test_more_invasive_or_task_weighted_repairs_remain_deferred_or_rejected() -> None:
    r = build_review()
    a = r['alternatives']
    assert a['tree-local-sibling-symmetric-global-resample']['verdict'] == 'ADMIT_DEFAULT_OFF_ENGINEERING_CONTRACT'
    assert a['fixed-family-or-feature-weights']['verdict'] == 'REJECT'
    assert a['active-address-local-retarget']['verdict'].startswith('DEFER')
    assert a['latent-factorized-address-genotype-plus-enable-bit']['verdict'].startswith('DEFER')
    assert r['decision']['fresh_supply_authorized'] is False
    assert r['decision']['selection_qualification'] is False
