from __future__ import annotations
from pathlib import Path
import numpy as np

from se.experiments import subject_vm_layered_attribution_identifiability as li
from se.experiments import subject_vm_original_thought_attribution_sg38 as sg38
from se.runtime.sim import Simulation


def test_attr_li0_stage_root_emits_internal_query_and_both_depths_reach_policy_eligibility(tmp_path: Path) -> None:
    seed=73101; p=li.Parameters(); recoding='rest-contained'; arm='intact'; world='exposure-causal'
    sim=Simulation(li._cfg(seed=seed,arm=arm,recoding=recoding,p=p),tmp_path/'sim',backend='cpu')
    requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3]); obj=0
    li._configure_graph(sim,responder=responder,arm=arm,recoding=recoding,p=p)
    sim.tick=11001
    sg38._reset_episode(sim,responder=responder,requester=requester,object_index=obj,p=sg38.Parameters(seeds=(seed,)))
    action,_,_,micro=li._stage_action(
        sim,responder=responder,requester=requester,object_index=obj,stage=sg38.EARLY_STAGE,
        root_event_id=li._event_id(seed,recoding,arm,world,0,'early-root'),recall_enabled=True,
        requester_contact=False,seed=seed,recoding=recoding,arm=arm,world=world,episode=0,p=p,
    )
    s=sim.subject_vm.storage; assert s is not None
    assert action in (0,5)  # REST/SIGNAL pair fixture
    assert micro['executed_microsteps']==1
    assert micro['target_selected'] is True
    assert micro['internal_feedback_plasticity_steps']==0
    assert float(s.node_state[responder,li.RETAINED_CONTEXT_A,0]) != 0.0
    assert np.any(s.edge_policy_eligibility_value[responder,np.asarray(li.ORDINARY_EDGES)] != 0.0)
    assert np.any(s.edge_policy_eligibility_value[responder,np.asarray(li.INTERNAL_EDGES)] != 0.0)


def _ideal_record(world: str, recoding: str, arm: str) -> dict:
    causal='stage-a' if world=='exposure-causal' else 'stage-b'
    other='stage-b' if causal=='stage-a' else 'stage-a'
    # Deliberately allow ordinary causal contribution to be negative in intact;
    # internal contribution compensates so combined stage attribution is correct.
    ordinary={causal:-0.10,other:0.0}
    internal={causal:0.60,other:0.0}
    combined={s:ordinary[s]+internal[s] for s in ('stage-a','stage-b')}
    gain={causal:0.40,other:0.0}
    if arm=='causal-recall-cut': ordinary={causal:0.0,other:0.0}; internal={causal:0.0,other:0.0}; combined={causal:0.0,other:0.0}; gain={causal:0.0,other:0.0}
    elif arm=='noncausal-recall-cut': pass
    elif arm=='internal-eligibility-cut': ordinary={causal:0.30,other:0.0}; internal={causal:0.0,other:0.0}; combined={causal:0.30,other:0.0}
    elif arm in ('zero-value','plasticity-write-cut'): ordinary={causal:0.0,other:0.0}; internal={causal:0.0,other:0.0}; combined={causal:0.0,other:0.0}; gain={causal:0.0,other:0.0}
    abl={stage:{a:{'effect':0.0,'microstep_exact':True} for a in ('ordinary','internal','both')} for stage in ('stage-a','stage-b')}
    return {
      'world':world,'recoding':recoding,'arm':arm,'causal_stage':causal,'noncausal_stage':other,
      'microstep_exact':True,'pre_delayed_write_exact':True,'max_pre_delayed_write_l1':0.0,'pair_action_fraction':1.0,
      'causal_contained_gain':gain[causal],'contained_gain':gain,
      'causal_ordinary_alignment':ordinary[causal],'causal_internal_alignment':internal[causal],
      'causal_combined_alignment':combined[causal],'ordinary_alignment':ordinary,'internal_alignment':internal,'combined_alignment':combined,
      'ablations':abl,
    }


def test_attr_li0_assessment_qualifies_combined_reweight_without_subdepth_sign_gate() -> None:
    records=[_ideal_record(w,r,a) for w in li.WORLDS for r in li.RECODINGS for a in li.ARMS]
    out=li.assess_source(records,li.Parameters())
    assert out['supported'] is True
    assert out['recodings']['rest-contained']['ordinary_reweight'] < 0.0
    assert out['recodings']['rest-contained']['internal_reweight'] > 0.0
    assert out['recodings']['rest-contained']['combined_reweight'] > 0.0
    assert not any('ordinary_reweight_positive' in k or 'internal_reweight_positive' in k for k in out['gates'])


def test_attr_li0_target_contract_excludes_diagnostic_and_keeps_fresh_formal_panel() -> None:
    payload=li.target_payload()
    assert payload['development_seeds']==[73201,73202,73203,73204]
    assert payload['diagnostic_seed_family_excluded']=='731xx'
    assert payload['parameters']==li.Parameters().__dict__
    assert payload['protocol']['record_count_per_seed']==24
    assert payload['protocol']['execution'].startswith('record-isolated subprocesses')
    assert 'ordinary/internal coefficient signs' in payload['stop_conditions'][-1]
