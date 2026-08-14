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

def test_frozen_sg27_result_keeps_observer_boundary():
    import json
    from pathlib import Path
    a=json.loads(Path('studies/d1z_subject_vm_positive_lineage_turnover_attribution_sg27_v1/formal/sg27_assessment.json').read_text())
    assert a['baseline_projection_exact_count']==16 and a['capacity_saturation_arm_count']==0
    assert a['qualified_capability_claim'] is False
    assert a['all_sources']['age_bands']['0-8']['death_fraction_did']['zero_count']==8
    assert a['all_sources']['acquisition_checkpoints']['1']['alive_after_fraction_did']['zero_count']==8
    assert a['all_sources']['acquisition_checkpoints']['2']['alive_after_fraction_did']['zero_count']==8
    n=a['grouped_by_frozen_sg25_final_sign']['nonpositive']
    assert n['age_bands']['17-32']['death_fraction_did']['positive_count']==5
    assert n['age_bands']['17-32']['energy_cause_fraction_did']['positive_count']==5
    assert n['age_bands']['17-32']['integrity_cause_fraction_did']['zero_count']==5
    assert n['successful_acquisition_bins']['2']['available_source_count']==3
    assert n['successful_acquisition_bins']['2']['final_survival_did']['negative_count']==3
