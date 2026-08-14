from se.experiments.subject_vm_positive_lineage_turnover_attribution_sg27 import AGE_BANDS, ACQ_CHECKPOINTS, _label, _summarize

def test_observer_bins_are_frozen_and_descriptive():
    assert AGE_BANDS==((0,8),(9,16),(17,32),(33,None))
    assert ACQ_CHECKPOINTS==(1,2,3)
    assert [_label(*x) for x in AGE_BANDS]==['0-8','9-16','17-32','>=33']

def test_age_hazard_uses_at_risk_denominator():
    rec={1:{'role':'focal','birth_tick':0,'death_tick':10,'death_cause':1,'death_alive_population_pre':5,'final_alive':False,'birth_alive_population':4,'successful_acquisitions':0,'acq':{}},2:{'role':'focal','birth_tick':0,'death_tick':None,'death_cause':0,'death_alive_population_pre':None,'final_alive':True,'birth_alive_population':4,'successful_acquisitions':0,'acq':{}}}
    s=_summarize(rec,'focal',40)
    assert s['age_bands']['0-8']['death_fraction']==0.0
    assert s['age_bands']['9-16']['at_risk']==2 and s['age_bands']['9-16']['death_fraction']==0.5
