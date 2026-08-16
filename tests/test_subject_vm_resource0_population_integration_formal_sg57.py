from __future__ import annotations
import json
from pathlib import Path
import pytest
from se.experiments import subject_vm_resource0_population_integration_formal_sg57 as sg57


def _dist(pos,neg,zero,mean=0.0):
    n=pos+neg+zero
    return {'count':n,'positive':pos,'negative':neg,'zero':zero,'positive_fraction_nonzero':pos/(pos+neg) if pos+neg else 0.0,'mean':mean,
            'carrier_prevalence':(pos+neg)/n if n else 0.0,'positive_prevalence':pos/n if n else 0.0,'negative_prevalence':neg/n if n else 0.0}

def _record(arm, all_d, desc_d, supply):
    return {'founder_readout_exact_neutral':True,'resource_budget_exact_every_tick':True,'checkpoints':[{'tick':960,'resource0_all':all_d,'resource0_descendants':desc_d,'neutral_parent_resource0_mutation_supply':supply}]}

def test_population_selection_gate_uses_sign_composition_not_total_carrier_prevalence():
    intact=_record('intact',_dist(5,0,15,2.0),_dist(5,0,10,2.5),_dist(2,8,0,-3.0))
    # cut has MORE total nonzero carriers but wrong sign composition.
    cut=_record('write-cut',_dist(3,8,9,-1.0),_dist(3,8,4,-1.2),_dist(6,4,0,1.0))
    gate=sg57.population_selection_gate(intact,cut)
    assert all(gate.values())
    assert intact['checkpoints'][0]['resource0_all']['carrier_prevalence'] < cut['checkpoints'][0]['resource0_all']['carrier_prevalence']

def test_population_selection_gate_rejects_nonpositive_intact_balance():
    intact=_record('intact',_dist(4,5,11,-0.1),_dist(4,5,6,-0.2),_dist(4,6,0,-1.0))
    cut=_record('write-cut',_dist(2,8,10,-2.0),_dist(2,8,5,-2.2),_dist(5,5,0,0.0))
    gate=sg57.population_selection_gate(intact,cut)
    assert gate['intact_final_positive_prevalence_gt_cut']
    assert not gate['intact_final_sign_balance_positive']

def test_donor_required_arms_never_filters_primary_population():
    assert sg57.donor_required_arms(0.0)==(sg57.PRIMARY_ARM,)
    assert sg57.donor_required_arms(-0.37)==(sg57.PRIMARY_ARM,)
    assert sg57.donor_required_arms(0.37)==(sg57.PRIMARY_ARM,*sg57.CUT_ARMS)

def test_target_payload_has_source_level_no_sampling_contract():
    payload=sg57.target_payload()
    audit=payload['route_audit']
    assert audit['replication_unit']=='fresh long-horizon selection source'
    assert audit['all_final_alive_intact_entities_enter_primary_physical_aggregate']
    assert audit['population_mean_written_to_runtime'] is False
    assert audit['fixed_donor_panel_present'] is False
    assert payload['criteria']['required_source_count']==7
    assert payload['physical_record_count_is_selection_derived'] is True

def test_frozen_target_verifies():
    project=Path(__file__).resolve().parents[1]
    target=project/'studies/d1z_subject_vm_resource0_population_integration_formal_sg57_v1/target.json'
    if not target.is_file(): pytest.skip('target generated later in preregistration flow')
    result=sg57.verify_target(project=project,target=target)
    assert result['status']=='VERIFIED'
