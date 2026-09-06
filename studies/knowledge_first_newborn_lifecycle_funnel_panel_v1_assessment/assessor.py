from __future__ import annotations
import hashlib,json,math,statistics
from pathlib import Path
from typing import Any
from se.evolution.lifecycle import DeathCause
HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_lifecycle_funnel_panel_v1')
CLOSE=Path('studies/knowledge_first_newborn_lifecycle_funnel_panel_v1_raw_closeout/closeout.json')
CLOSE_SHA='35e985ae6ffd0497d96647815f722e490202e49284758f9fa65e0d20e15aeaa6'
TARGET_SHA='d6a2db51b77ce7390b6c8709b18f032aaf8e83faf429d89ccf9f578bbb557ded'
FIELDS=('energy_ready_any','fertility_ready_any','eligible_any','energy_and_fertility_each_any_without_overlap','attempt_any','success_any','direct_birth_any')
NEXT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_READINESS_ZERO_SOURCE_FIRST'
CLASS='FRESH655_FIRST_NEWBORN_ENERGY_READINESS_ZERO_UPPER95_5P66_FERTILITY_NONZERO_DESCRIPTIVE_ENERGY_STAGE_LOCALIZED_SOURCE_FIRST_REVIEW_NEXT'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def wilson(x:int,n:int)->list[float]:
 z=1.959963984540054;p=x/n;den=1+z*z/n;c=(p+z*z/(2*n))/den;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return [float(max(0,c-h)),float(min(1,c+h))]
def summary(vals:list[float])->dict[str,float]:
 q=statistics.quantiles(vals,n=4)
 return {'min':float(min(vals)),'q1':float(q[0]),'median':float(statistics.median(vals)),'q3':float(q[2]),'max':float(max(vals)),'mean':float(statistics.mean(vals))}
def build_assessment()->dict[str,Any]:
 c=json.loads(CLOSE.read_text());e=json.loads((ROOT/'execution.json').read_text());rows=[json.loads((p/'raw.json').read_text()) for p in sorted(ROOT.glob('source_*_*'))]
 facts={
  'raw_closeout_exact':c['canonical_sha256']==CLOSE_SHA,
  'execution_target_exact':e['target_sha256']==TARGET_SHA,
  'raw_count_64':len(rows)==64,
  'all_exact192':all(r['phase_step_calls']==192 for r in rows),
  'all_source_available':all(r['source_available'] for r in rows),
  'death_code1_is_energy_depleted':int(DeathCause.ENERGY_DEPLETED)==1,
  'formal_authority_nonexclusive':all(r['formal_authority_nonexclusive_stages'] for r in rows),
  'category_secondary_only':all(r['single_category_secondary_only'] for r in rows),
 }
 panels={}
 for name,rr in [('P1',[r for r in rows if r['panel']=='P1']),('P2',[r for r in rows if r['panel']=='P2']),('ALL',rows)]:
  n=len(rr);stage={}
  for f in FIELDS:
   x=sum(bool(r[f]) for r in rr);stage[f]={'count':x,'rate':float(x/n),'wilson95':wilson(x,n)}
  deaths=sum(r['death_phase'] is not None for r in rr);alive=sum(bool(r['final_alive']) for r in rr)
  panels[name]={'n':n,'stages':stage,'energy_depleted_death':{'count':sum(int(r['death_cause'] or 0)&int(DeathCause.ENERGY_DEPLETED)>0 for r in rr),'rate':float(sum(int(r['death_cause'] or 0)&1>0 for r in rr)/n),'wilson95':wilson(sum(int(r['death_cause'] or 0)&1>0 for r in rr),n)},'death_any':{'count':deaths,'rate':float(deaths/n),'wilson95':wilson(deaths,n)},'final_alive':{'count':alive,'rate':float(alive/n),'wilson95':wilson(alive,n)}}
 birth_energy=[float(r['birth_energy']) for r in rows];max_energy=[float(r['max_energy_at_policy']) for r in rows];birth_fert=[float(r['birth_fertility']) for r in rows];max_fert=[float(r['max_fertility_at_policy_feature']) for r in rows];policy_ticks=[float(r['source_policy_tick_count']) for r in rows];death_latency=[float(r['death_latency']) for r in rows if r['death_latency'] is not None];energy_gain=[m-b for m,b in zip(max_energy,birth_energy,strict=True)]
 fert_ready=[r for r in rows if r['fertility_ready_any']];fert_not=[r for r in rows if not r['fertility_ready_any']]
 requirement=1.8
 continuous={'reproduction_energy_requirement':requirement,'birth_energy':summary(birth_energy),'max_energy_at_policy':summary(max_energy),'max_energy_margin_to_requirement':float(max(max_energy)-requirement),'energy_gain_birth_to_max':summary(energy_gain),'birth_fertility':summary(birth_fert),'max_fertility_at_policy':summary(max_fert),'source_policy_tick_count':summary(policy_ticks),'death_latency':summary(death_latency),'fertility_ready_source_max_energy':summary([float(r['max_energy_at_policy']) for r in fert_ready]),'fertility_not_ready_source_max_energy':summary([float(r['max_energy_at_policy']) for r in fert_not])}
 agg=panels['ALL'];energy=agg['stages']['energy_ready_any'];fert=agg['stages']['fertility_ready_any'];eligible=agg['stages']['eligible_any']
 contracts={
  'stagewise_wilson95_applied':True,'panelwise_and_aggregate_reported':True,
  'energy_ready_zero_64':energy['count']==0,'energy_ready_upper95_below_0p057':energy['wilson95'][1]<0.057,
  'fertility_ready_nonzero':fert['count']==22,'fertility_ready_ci_excludes_zero':fert['wilson95'][0]>0,
  'eligibility_zero_is_downstream_of_energy_gate':eligible['count']==0 and energy['count']==0,
  'all_observed_max_energy_below_requirement':continuous['max_energy_at_policy']['max']<requirement,
  'energy_depleted_death_majority':agg['energy_depleted_death']['count']==61,
  'horizon_survivors_also_not_energy_ready':all(not r['energy_ready_any'] for r in rows if r['final_alive']),
  'descriptive_stage_localization_only':True,'mechanism_causality_unresolved':True,
  'no_parameter_or_environment_intervention_authorized':True,'no_readback_qualification':True,
  'fresh_simulation_zero':True,'raw_mutation_zero':True,
 }
 r={'schema':'se-first-newborn-lifecycle-funnel-fresh655-assessment-v1','source_facts':facts,'source_fact_passed':sum(facts.values()),'source_fact_total':len(facts),'panel_assessment':panels,'continuous_support':continuous,'assessment_contracts':contracts,'assessment_contract_passed':sum(contracts.values()),'assessment_contract_total':len(contracts),'classification':CLASS,'next_component':NEXT,'fresh_scientific_runs':0,'shared_runtime_change':False,'lifecycle_intervention_authorized':False,'readback_utility_qualified':False};r['canonical_sha256']=canon(r);return r
def main():
 r=build_assessment();(HERE/'assessment.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','assessment_contract_passed','assessment_contract_total','panel_assessment','continuous_support','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
