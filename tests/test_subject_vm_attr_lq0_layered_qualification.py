from se.experiments import subject_vm_layered_attribution_qualification as lq

def _r(world,rec,arm):
 causal='stage-a' if world=='exposure-causal' else 'stage-b'; other='stage-b' if causal=='stage-a' else 'stage-a'
 comb={causal:0.5,other:0.0}; ordinary={causal:-0.1,other:0.0}; internal={causal:0.6,other:0.0}; eff={causal:0.25,other:0.0}
 if arm=='causal-recall-cut': comb={causal:0.0,other:0.0}; ordinary={causal:0.0,other:0.0}; internal={causal:0.0,other:0.0}; eff={causal:0.0,other:0.0}
 if arm=='internal-eligibility-cut': internal={causal:0.0,other:0.0}; ordinary={causal:0.3,other:0.0}; comb={causal:0.3,other:0.0}
 if arm in ('zero-value','plasticity-write-cut'): comb={causal:0.0,other:0.0}; ordinary={causal:0.0,other:0.0}; internal={causal:0.0,other:0.0}; eff={causal:0.0,other:0.0}
 paired={s:{'effect':eff[s],'action_equal_fraction':1.0 if eff[s]==0 else 0.75,'contained_equal_fraction':1.0 if eff[s]==0 else 0.75} for s in ('stage-a','stage-b')}
 return {'world':world,'recoding':rec,'arm':arm,'causal_stage':causal,'ordinary_alignment':ordinary,'internal_alignment':internal,'combined_alignment':comb,'causal_ordinary_alignment':ordinary[causal],'causal_internal_alignment':internal[causal],'causal_combined_alignment':comb[causal],'paired':paired,'training':{'microstep_exact':True,'pre_delayed_write_exact':True,'pair_action_fraction':1.0}}

def test_lq0_combined_qualification_does_not_gate_subdepth_sign():
 rows=[_r(w,r,a) for w in lq.WORLDS for r in lq.RECODINGS for a in lq.ARMS]
 out=lq.assess_source(rows); assert out['supported']; assert not any('ordinary_reweight_positive' in k for k in out['gates'])

def test_lq0_target_uses_sg44_source_aggregation():
 t=lq.target_payload(); assert len(t['development_seeds'])==8; assert t['required_supported_sources']==7; assert t['protocol']['record_count_per_seed']==24
