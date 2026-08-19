from se.experiments import subject_vm_layered_attribution_qualification_lq1 as lq


def _mapping(causal):
    base={
      'variants':{
        n:{'policy':{'policy_sum_identity_error':0.0}} for n in ('intact','ordinary-cut','internal-cut','both-cut')
      },
      'ordinary_learned_final_margin_delta':0.8,
      'internal_learned_final_margin_delta':1.2,
      'total_learned_final_margin_delta':2.0,
      'learned_additivity_residual':0.0,
      'both_cut_subject_vm_pair_margin':0.0,
      'intact_minus_both_cut_full_probability':0.35,
    }
    other={**base,'ordinary_learned_final_margin_delta':0.2,'internal_learned_final_margin_delta':0.2,'total_learned_final_margin_delta':0.4,'intact_minus_both_cut_full_probability':0.08}
    return {causal:base, ('stage-b' if causal=='stage-a' else 'stage-a'):other}


def _r(world, rec, arm):
    causal='stage-a' if world=='exposure-causal' else 'stage-b'; other='stage-b' if causal=='stage-a' else 'stage-a'
    # Make world-causal stage stronger so combined and final-policy margin both reweight positively.
    comb={causal:0.5,other:0.1}; ordinary={causal:0.2,other:0.05}; internal={causal:0.3,other:0.05}; eff={causal:0.25,other:0.0}
    if arm=='causal-recall-cut': comb={causal:0.0,other:0.0}; ordinary={causal:0.0,other:0.0}; internal={causal:0.0,other:0.0}; eff={causal:0.0,other:0.0}
    if arm=='internal-eligibility-cut': internal={causal:0.0,other:0.0}; ordinary={causal:0.3,other:0.0}; comb={causal:0.3,other:0.0}
    if arm in ('zero-value','plasticity-write-cut'): comb={causal:0.0,other:0.0}; ordinary={causal:0.0,other:0.0}; internal={causal:0.0,other:0.0}; eff={causal:0.0,other:0.0}
    paired={s:{'effect':eff[s],'action_equal_fraction':1.0 if eff[s]==0 else 0.75,'contained_equal_fraction':1.0 if eff[s]==0 else 0.75} for s in ('stage-a','stage-b')}
    mapping=_mapping(causal) if arm=='intact' else None
    return {'world':world,'recoding':rec,'arm':arm,'causal_stage':causal,'ordinary_alignment':ordinary,'internal_alignment':internal,'combined_alignment':comb,'causal_ordinary_alignment':ordinary[causal],'causal_internal_alignment':internal[causal],'causal_combined_alignment':comb[causal],'paired':paired,'mapping':mapping,'training':{'microstep_exact':True,'pre_delayed_write_exact':True,'pair_action_fraction':1.0}}


def test_lq1_uses_final_policy_margin_reweight_not_paired_effect_reweight():
    rows=[_r(w,r,a) for w in lq.WORLDS for r in lq.RECODINGS for a in lq.ARMS]
    out=lq.assess_source(rows)
    assert out['supported']
    assert any(k.endswith('final_policy_margin_reweight_positive') for k in out['gates'])
    assert not any(k.endswith('paired_physical_reweight_positive') for k in out['gates'])
    assert all('paired_physical_reweight_observer_only' in out['recodings'][r] for r in lq.RECODINGS)


def test_lq1_preserves_per_world_physical_causality_gate():
    rows=[_r(w,r,a) for w in lq.WORLDS for r in lq.RECODINGS for a in lq.ARMS]
    intact=next(x for x in rows if x['world']=='exposure-causal' and x['recoding']=='rest-contained' and x['arm']=='intact')
    intact['paired']['stage-a']['effect']=0.0
    out=lq.assess_source(rows)
    assert not out['supported']
    assert not out['gates']['rest-contained|exposure-causal|causal_paired_effect_positive']


def test_lq1_target_is_fresh_and_stop_first_contract_is_explicit():
    target=lq.target_payload()
    assert target['development_seeds']==list(range(73701,73709))
    assert target['required_supported_sources']==7
    assert target['protocol']['record_count_per_seed']==24
    assert any('cross-world difference' in s for s in target['support_conditions'])
