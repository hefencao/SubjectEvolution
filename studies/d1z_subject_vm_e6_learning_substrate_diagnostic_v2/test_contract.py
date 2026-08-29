from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
import contract


def _record(*, joint=False, matched=0, staged=0, consumed=0, success=0):
    return {
        "candidate_emissions": ([{"row": 1, "action_id": 2, "target_entity_id": 9, "argument_coordinates": [3, -1, -1], "cognition_ordinal": 1}] if joint else []),
        "ordinary_successes": success,
        "producer_audit": {"candidate_keys_reconciled": True},
        "e6_scheduling_accounting_snapshot": {"matched": matched},
        "e6_lifecycle_accounting_snapshot": {"staged_rows": staged, "consumed_rows": consumed},
        "e6_carrier_accounting_snapshot": {},
    }


def _arm(seed, condition, *, joint=False, matched=0, staged=0, consumed=0, diverge=False):
    records=[]
    for i in range(contract.PANEL_TICKS):
        records.append(_record(
            joint=joint and i == 0,
            matched=matched if i >= 1 else 0,
            staged=staged if i >= 2 else 0,
            consumed=consumed if i >= 3 else 0,
            success=(1 if diverge and i == 100 else 0),
        ))
    return {
        "schema": contract.REPORT_SCHEMA,
        "study_id": contract.STUDY_ID,
        "seed": seed,
        "condition": condition,
        "target_sha256": "a" * 64,
        "graph_initializer_sha256": "g" * 64,
        "parameters": {"ticks": contract.PANEL_TICKS},
        "configuration_contract": {
            "emission_credit_binding_enabled": condition == "intact",
            "ordinary_feedback_enabled": True,
            "observer_accounting_feed_back": False,
        },
        "tick_records": records,
    }


def test_fresh_panel_is_disjoint_and_has_outcome_independent_window():
    assert contract.PANEL_SEEDS == tuple(range(95401, 95417))
    assert not (set(contract.PANEL_SEEDS) & set(contract.FROZEN_PRIOR_SEEDS))
    assert set(range(94001, 94017)).issubset(set(contract.FROZEN_PRIOR_SEEDS))
    assert set(range(95301, 95317)).issubset(set(contract.FROZEN_PRIOR_SEEDS))
    assert contract.PANEL_TICKS == 1024
    assert contract.EARLY_WINDOW_TICKS == 64


def test_predicate_categories_are_mechanical():
    no_a = contract.early_predicates([_record() for _ in range(64)])
    assert no_a["substrate_category"] == "NO_EARLY_EXPOSURE"
    a_only = [_record(joint=i == 0, matched=1 if i >= 1 else 0, staged=0, consumed=0) for i in range(64)]
    assert contract.early_predicates(a_only)["substrate_category"] == "EARLY_EXPOSURE_NO_LIFECYCLE"
    ready = [_record(joint=i == 0, matched=1 if i >= 1 else 0, staged=1 if i >= 2 else 0, consumed=1 if i >= 3 else 0) for i in range(64)]
    assert contract.early_predicates(ready)["substrate_category"] == "EARLY_LIFECYCLE_READY"


def test_pair_assessor_keeps_predicates_separate_from_full_window_outcome():
    intact = _arm(95401, "intact", joint=True, matched=1, staged=1, consumed=1, diverge=True)
    cut = _arm(95401, "e6_binding_cut", joint=True)
    pair = contract.assess_pair(intact, cut, target_sha256="a" * 64)
    assert pair["early_predicates"]["substrate_category"] == "EARLY_LIFECYCLE_READY"
    assert pair["causal_divergence_observed"] is True
    assert pair["first_divergent_tick"] == 100
    assert pair["learning_gate_qualification_claim"] is False


def test_panel_assessor_has_no_learning_threshold():
    pairs=[]
    for i, seed in enumerate(contract.PANEL_SEEDS):
        pairs.append({
            "seed": seed,
            "causal_divergence_observed": i < 2,
            "behavior_manifestation_observed": i < 2,
            "early_predicates": {
                "A_READY": i < 8,
                "B_READY": i < 4,
                "substrate_category": (
                    "EARLY_LIFECYCLE_READY" if i < 4 else
                    "EARLY_EXPOSURE_NO_LIFECYCLE" if i < 8 else
                    "NO_EARLY_EXPOSURE"
                ),
            },
        })
    out=contract.assess_panel(pairs)
    assert out["causal_divergence_pair_count"] == 2
    assert out["A_ready_discriminating_support"] is True
    assert out["B_ready_discriminating_support"] is True
    assert out["no_learning_gate_threshold_applied"] is True


def test_target_identity_is_self_consistent_after_freeze():
    target = STUDY / "target.json"
    if target.exists():
        info = contract.verify_target(project=PROJECT, target=target)
        assert info["panel_seeds"] == list(contract.PANEL_SEEDS)
        payload = json.loads(target.read_text(encoding="utf-8"))
        assert payload["engineering_prerequisite_experiment_id"] == "SUBJECT-NN-THOUGHT-EVENT-ID-COLLISION-REPAIR"
        assert payload["panel"]["no_pool_with_v0290"] is True


def test_arm_configuration_diff_is_only_binding_and_lifecycle_schema():
    from dataclasses import asdict
    import run_probe

    intact = asdict(run_probe.subject_vm_config(binding_enabled=True))
    cut = asdict(run_probe.subject_vm_config(binding_enabled=False))
    diffs = {}

    def walk(a, b, path=""):
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(set(a) | set(b)):
                walk(a.get(key), b.get(key), f"{path}.{key}" if path else key)
        elif a != b:
            diffs[path] = (a, b)

    walk(intact, cut)
    assert set(diffs) == {
        "feedback_plasticity.emission_carrier_lifecycle_schema",
        "feedback_plasticity.emission_credit_binding_enabled",
    }
    assert diffs["feedback_plasticity.emission_credit_binding_enabled"] == (True, False)
