from __future__ import annotations
import json
from pathlib import Path
import sys
import pytest

STUDY=Path(__file__).resolve().parent
sys.path.insert(0,str(STUDY))
import contract as C


def _owner(action:int=1):
    return {
        "policy_features":[0.1,0.2],"genetic_logits":[0.0,1.0],"subject_vm_logits":[0.2,0.0],"combined_logits":[0.2,1.0],
        "action_mask":[True,True],"masked_logits":[0.2,1.0],"probabilities":[0.31,0.69],"cumulative_probabilities":[0.31,1.0],
        "random_context":{"run_seed":7,"tick":3,"phase":50,"stream":1},"random_key_uint64":99,"uniform_draw":0.8,"draw_index":0,
        "sampled_action":action,"canonical_intent":{"final_action":action,"controller_kind":0,"target_index":-1,"target_entity_id":0,"direction_x":0,"direction_y":0,"argument_coordinates":[-1],"argument_values":[0.0]},
        "world_row":0,"microstep_identity_summary":{"recall":None,"candidates":[]},
    }

def _pair():
    return {"10:100":_owner(),"20:200":_owner()},{"10:100":_owner(),"20:200":_owner()}

def test_seed_family_and_blocks_are_fresh_contract():
    assert C.STRUCTURE_CANDIDATE_SEEDS==tuple(range(287101,287125))
    assert C.WORLD_SEEDS==tuple(range(287201,287217))
    assert C.ASSIGNMENT_SEEDS==tuple(range(287301,287317))
    audit=json.loads((STUDY/"fresh_seed_audit.json").read_text())
    assert audit["status"]=="PASS" and audit["selected_numeric_family"]=="287xxx"
    assert audit["v0361_152xxx_reused"] is False and audit["historical_science_used_for_seed_selection"] is False

def test_static_positive_panel_is_24_unique_from_55_candidates():
    selected,counts,total=C.selected_structure_descriptors()
    assert total==55 and sum(counts.values())==55 and len(selected)==24
    assert len({x["structural_sha256"] for x in selected})==24
    assert all(x["candidate_seed"] in C.STRUCTURE_CANDIDATE_SEEDS for x in selected)

def test_assignment_is_deterministic_permutation():
    a=C.assignment_indices(287301); b=C.assignment_indices(287301)
    assert a==b and sorted(a)==list(range(24))

def test_trace_equal_is_no_divergence_even_if_dense_world_row_changes():
    learned,neutral=_pair(); learned["10:100"]["world_row"]=17; neutral["10:100"]["world_row"]=2
    r=C.earliest_trace_difference(learned,neutral,treated_owner_key="10:100")
    assert r["status"]=="COMPLETE_DIAGNOSTIC" and r["first_layer"]=="none"

def test_treated_owner_subject_vm_is_localized_at_subject_vm_layer():
    learned,neutral=_pair(); learned["10:100"]["subject_vm_logits"]=[0.3,0.0]
    r=C.earliest_trace_difference(learned,neutral,treated_owner_key="10:100")
    assert r["first_layer"]=="subject_vm_logits" and r["treated_owner_first"] is True and r["cross_owner_first"] is False

def test_cross_owner_subject_vm_is_diagnostic_not_invalid():
    learned,neutral=_pair(); learned["20:200"]["subject_vm_logits"]=[0.3,0.0]
    r=C.earliest_trace_difference(learned,neutral,treated_owner_key="10:100")
    assert r["status"]=="COMPLETE_DIAGNOSTIC" and r["first_layer"]=="subject_vm_logits"
    assert r["treated_owner_first"] is False and r["cross_owner_first"] is True

def test_owner_cohort_drift_fails_closed():
    learned,neutral=_pair(); neutral.pop("20:200")
    r=C.earliest_trace_difference(learned,neutral,treated_owner_key="10:100")
    assert r["status"]=="INVALID_FAIL_CLOSED" and r["invalid_reason"]=="OWNER_COHORT_DIVERGENCE"

def test_probability_change_without_logit_or_mask_change_fails_closed():
    learned,neutral=_pair(); learned["10:100"]["probabilities"]=[0.4,0.6]
    r=C.earliest_trace_difference(learned,neutral,treated_owner_key="10:100")
    assert r["status"]=="INVALID_FAIL_CLOSED" and r["invalid_reason"]=="PROBABILITY_DIVERGENCE_WITHOUT_LOGIT_OR_MASK_DIVERGENCE"

def test_rng_change_without_sampling_input_change_fails_closed():
    learned,neutral=_pair(); learned["10:100"]["random_key_uint64"]=100
    r=C.earliest_trace_difference(learned,neutral,treated_owner_key="10:100")
    assert r["status"]=="INVALID_FAIL_CLOSED" and r["invalid_reason"]=="SAMPLING_IDENTITY_DIVERGENCE_WITHOUT_SAMPLING_INPUT_DIVERGENCE"

def test_sampled_action_change_without_trace_change_fails_closed():
    learned,neutral=_pair(); learned["10:100"]["sampled_action"]=0; learned["10:100"]["canonical_intent"]["final_action"]=0
    r=C.earliest_trace_difference(learned,neutral,treated_owner_key="10:100")
    assert r["status"]=="INVALID_FAIL_CLOSED" and r["invalid_reason"]=="SAMPLED_ACTION_DIVERGENCE_WITHOUT_UPSTREAM_TRACE"

def test_canonical_intent_change_without_policy_change_fails_closed():
    learned,neutral=_pair(); learned["10:100"]["canonical_intent"]["final_action"]=0
    r=C.earliest_trace_difference(learned,neutral,treated_owner_key="10:100")
    assert r["status"]=="INVALID_FAIL_CLOSED" and r["invalid_reason"]=="CANONICAL_INTENT_DIVERGENCE_WITHOUT_UPSTREAM_POLICY_TRACE"

def test_classifier_ignores_microstep_summary_for_primary_layer():
    learned,neutral=_pair(); learned["20:200"]["microstep_identity_summary"]={"recall":{"event_id":9},"candidates":[]}
    r=C.earliest_trace_difference(learned,neutral,treated_owner_key="10:100")
    assert r["first_layer"]=="none"

def test_target_build_is_zero_simulation_observer_only_and_no_selection():
    t=C.build_target(project=C.PROJECT)
    assert t["mechanical_preflight"]["preregistration_simulation_runs"]==0
    assert t["mechanical_preflight"]["static_candidate_positive_total"]==55
    assert t["mechanical_preflight"]["selected_static_unique_count"]==24
    assert t["branch_contract"]["post_intervention_ticks"]==1
    assert t["branch_contract"]["categorical_sampling_trace_exact_runtime_kernel"] is True
    assert t["branch_contract"]["categorical_sampling_trace_observation_only"] is True
    assert t["branch_contract"]["same_owner_B2_preserved_for_future_selection"] is True
    assert t["diagnostic_contract"]["no_selection_gate"] is True
    assert t["frozen_boundaries"]["selection_qualification"] is False
    assert t["frozen_boundaries"]["latent_ownership_mechanism_admitted"] is False
    assert len(t["source_identity"])==32

def test_target_sources_are_unique_and_all_exist():
    paths=C.target_source_paths(); assert len(paths)==len(set(paths))==32
    assert all((C.PROJECT/p).is_file() for p in paths)

def test_runner_source_uses_parent_first_write_and_exact_sampling_writer_without_old_seeds():
    text=(STUDY/"run_probe.py").read_text()
    assert "PARENT.step_with_predeath_write_capture" in text
    assert "PARENT.neutralize_treated_learned_state" in text
    assert text.count("enable_categorical_sampling_trace")>=2
    assert "152" not in text
    assert "selection_qualification\":False" in text

def test_formal_parallelism_is_only_zero_or_sixteen():
    sys.path.insert(0,str(STUDY)); import run_panel
    assert run_panel.resolve_max_workers(16,16)==16
    assert 1<=run_panel.resolve_max_workers(0,16)<=16
    with pytest.raises(ValueError): run_panel.resolve_max_workers(8,16)
