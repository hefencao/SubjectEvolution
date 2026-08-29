from __future__ import annotations
from dataclasses import asdict
import json, sys
from pathlib import Path

STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]; sys.path.insert(0,str(STUDY))
import contract


def _record(*, joint=False, matched=0, staged=0, consumed=0, success=0, reconcile=True):
    return {
        "candidate_emissions": ([{"row":1,"action_id":2,"target_entity_id":9,"argument_coordinates":[3,-1,-1],"cognition_ordinal":1}] if joint else []),
        "ordinary_successes": success,
        "producer_audit": {"candidate_keys_reconciled": reconcile},
        "e6_scheduling_accounting_snapshot": {"matched": matched},
        "e6_lifecycle_accounting_snapshot": {"staged_rows": staged,"consumed_rows": consumed},
        "e6_carrier_accounting_snapshot": {},
    }


def _arm(seed, condition, *, candidate_at=None, counter_ready_at=None, diverge_at=None):
    records=[]
    for i in range(contract.PANEL_TICKS):
        active = counter_ready_at is not None and i >= counter_ready_at
        records.append(_record(
            joint=(candidate_at is not None and i == candidate_at),
            matched=1 if active else 0,
            staged=1 if active and i >= counter_ready_at + 1 else 0,
            consumed=1 if active and i >= counter_ready_at + 2 else 0,
            success=1 if diverge_at is not None and i == diverge_at else 0,
        ))
    return {
        "schema": contract.REPORT_SCHEMA,"study_id": contract.STUDY_ID,"seed":seed,"condition":condition,
        "target_sha256":"a"*64,"graph_initializer_sha256":"g"*64,"parameters":{"ticks":contract.PANEL_TICKS},
        "configuration_contract":{"emission_credit_binding_enabled":condition=="intact","ordinary_feedback_enabled":True,"observer_accounting_feed_back":False},
        "tick_records":records,
    }


def test_fresh_panel_and_no_numeric_temporal_window():
    assert contract.PANEL_SEEDS == tuple(range(95501,95517))
    assert not (set(contract.PANEL_SEEDS) & set(contract.FROZEN_PRIOR_SEEDS))
    assert set(range(95401,95417)).issubset(set(contract.FROZEN_PRIOR_SEEDS))
    assert contract.PANEL_TICKS == 1024


def test_strict_prefix_excludes_divergent_record_and_future_readiness():
    intact=_arm(95501,"intact",candidate_at=101,counter_ready_at=101,diverge_at=100)
    cut=_arm(95501,"e6_binding_cut",candidate_at=101)
    pair=contract.assess_pair(intact,cut,target_sha256="a"*64)
    assert pair["first_divergent_record_index"] == 100
    assert pair["pre_divergence_predicates"]["prefix_len"] == 100
    assert pair["pre_divergence_predicates"]["last_included_record_index"] == 99
    assert pair["pre_divergence_predicates"]["A_READY"] is False
    assert pair["readiness_audit"]["first_A_ready_index"] == 101
    assert pair["temporal_category"] == "NO_PRE_DIVERGENCE_EXPOSURE"


def test_readiness_before_divergence_is_visible_without_fixed_window():
    intact=_arm(95501,"intact",candidate_at=20,counter_ready_at=20,diverge_at=100)
    cut=_arm(95501,"e6_binding_cut",candidate_at=20)
    pair=contract.assess_pair(intact,cut,target_sha256="a"*64)
    assert pair["pre_divergence_predicates"]["A_READY"] is True
    assert pair["pre_divergence_predicates"]["B_READY"] is True
    assert pair["temporal_category"] == "PRE_DIVERGENCE_LIFECYCLE_READY"


def test_first_record_divergence_has_empty_precursor_prefix():
    intact=_arm(95501,"intact",candidate_at=0,counter_ready_at=0,diverge_at=0); cut=_arm(95501,"e6_binding_cut",candidate_at=0)
    pair=contract.assess_pair(intact,cut,target_sha256="a"*64)
    assert pair["first_divergent_record_index"] == 0
    assert pair["pre_divergence_predicates"]["prefix_len"] == 0
    assert pair["pre_divergence_predicates"]["A_READY"] is False


def test_nondivergent_pair_is_censored_not_sufficiency_evidence():
    intact=_arm(95501,"intact",candidate_at=20,counter_ready_at=20); cut=_arm(95501,"e6_binding_cut",candidate_at=20)
    pair=contract.assess_pair(intact,cut,target_sha256="a"*64)
    assert pair["causal_divergence_observed"] is False
    assert pair["pre_divergence_predicates"] is None
    assert pair["temporal_category"] == "CENSORED_NO_DIVERGENCE"


def test_panel_only_claims_predivergence_necessity():
    pairs=[]
    for i,seed in enumerate(contract.PANEL_SEEDS):
        divergent=i<2
        pre={"A_READY":i==0,"B_READY":i==0} if divergent else None
        pairs.append({"seed":seed,"causal_divergence_observed":divergent,"behavior_manifestation_observed":divergent,"pre_divergence_predicates":pre,"temporal_category":("PRE_DIVERGENCE_LIFECYCLE_READY" if i==0 else "NO_PRE_DIVERGENCE_EXPOSURE" if i==1 else "CENSORED_NO_DIVERGENCE")})
    out=contract.assess_panel(pairs)
    assert out["A_predivergence_necessary_compatible"] is False
    assert out["B_predivergence_necessary_compatible"] is False
    assert out["divergent_without_A_precondition_seeds"] == [95502]
    assert out["nondivergent_sufficiency_claim"] is False
    assert out["no_learning_gate_threshold_applied"] is True


def test_worker_semantics_are_explicit_and_process_isolated():
    import run_panel
    assert run_panel.resolve_max_workers(16) == 16
    auto=run_panel.resolve_max_workers(0); assert 1 <= auto <= 16
    for bad in (-1,1,8,32):
        try: run_panel.resolve_max_workers(bad)
        except ValueError: pass
        else: raise AssertionError(bad)


def test_target_identity_is_self_consistent_after_freeze():
    target=STUDY/'target.json'
    if target.exists():
        info=contract.verify_target(project=PROJECT,target=target)
        assert info["panel_seeds"] == list(contract.PANEL_SEEDS)
        payload=json.loads(target.read_text())
        assert payload["panel"]["fixed_numeric_early_window"] is None
        assert payload["execution_contract"]["max_workers_allowed"] == [0,16]
        assert payload["configuration_contract"]["experiment_specific_neural_special_cases_forbidden"] is True


def test_arm_configuration_diff_is_only_binding_and_lifecycle_schema():
    import run_probe
    intact=asdict(run_probe.subject_vm_config(binding_enabled=True)); cut=asdict(run_probe.subject_vm_config(binding_enabled=False)); diffs={}
    def walk(a,b,path=""):
        if isinstance(a,dict) and isinstance(b,dict):
            for key in sorted(set(a)|set(b)): walk(a.get(key),b.get(key),f"{path}.{key}" if path else key)
        elif a!=b: diffs[path]=(a,b)
    walk(intact,cut)
    assert set(diffs)=={"feedback_plasticity.emission_carrier_lifecycle_schema","feedback_plasticity.emission_credit_binding_enabled"}
