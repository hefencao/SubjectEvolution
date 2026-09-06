from __future__ import annotations
import hashlib,json,statistics
from pathlib import Path
from typing import Any

HERE=Path(__file__).resolve().parent
FRESH_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')
M_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2')
V0737=Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2_assessment/assessment.json')
V0737_CANON='3d9093027688002fe1a6221b6ffb48ba0d668c39b7722406219149e7716b9760'
PACKET_POSITIVE={66100107,66100220}
NEXT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_POST_CONVERSION_RESOURCE_REPLENISHMENT_OBSERVER'
CLASS='POST_CONVERSION_RESIDUAL_MAJORITY_REPLENISHMENT_INSUFFICIENT_MINORITY_GROSS_SUFFICIENT_OUTFLOW_SECOND_STAGE_OBSERVER_PREFLIGHT_NEXT'

def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def q(vals:list[float])->dict[str,float]:
 qs=statistics.quantiles(vals,n=4,method='inclusive') if len(vals)>1 else [vals[0]]*3
 return {'mean':statistics.fmean(vals),'median':statistics.median(vals),'q1':qs[0],'q3':qs[2],'min':min(vals),'max':max(vals)}

def source_rows()->list[dict[str,Any]]:
 rows=[]
 for d in sorted(FRESH_ROOT.glob('source_*')):
  raw=json.loads((d/'raw.json').read_text())
  if not raw.get('branch_invoked'):continue
  t=raw['paired']['T'];rec=t['records'];end=float(t['endpoint_energy']);starts=[0.0]*len(rec);ends=[0.0]*len(rec)
  for i in range(len(rec)-1,-1,-1):
   ends[i]=end;start=end-float(rec[i]['income'])+float(rec[i]['effective_outflow']);starts[i]=start;end=start
  e0=starts[0]; income=[float(x['income']) for x in rec]; out=[float(x['effective_outflow']) for x in rec]; conv=[float(x['converted0']) for x in rec]
  upper=e0+sum(income);cum=e0;cumout=0.0;cross=None;out_at=None
  for i,(inc,cost) in enumerate(zip(income,out),1):
   cum+=inc;cumout+=cost
   if cross is None and cum>=1.8:cross=i;out_at=cumout
  rows.append({'seed':int(raw['seed']),'panel':raw['panel'],'packet_positive':int(raw['seed']) in PACKET_POSITIVE,'e0':e0,'total_income':sum(income),'total_outflow':sum(out),'no_outflow_upper':upper,'no_outflow_gross_sufficient':upper>=1.8,'no_outflow_shortfall':max(0.0,1.8-upper),'no_outflow_cross_step':cross,'outflow_at_no_outflow_cross':out_at,'T_max_policy':float(t['max_policy_visible_energy']),'T_endpoint_energy':float(t['endpoint_energy']),'T_alive_endpoint':bool(t['source_alive_at_endpoint']),'conversion_positive_ticks':sum(x>1e-9 for x in conv),'income_positive_ticks':sum(x>1e-9 for x in income),'first6_income':sum(income[:6]),'last6_income':sum(income[-6:]),'last6_outflow':sum(out[-6:]),'first6_income_fraction':sum(income[:6])/sum(income) if sum(income)>1e-12 else 0.0})
 return rows

def build_review()->dict[str,Any]:
 v737=json.loads(V0737.read_text())
 if v737['canonical_sha256']!=V0737_CANON:raise RuntimeError('v0.737 identity drift')
 rows=source_rows();neg=[x for x in rows if not x['packet_positive']];ins=[x for x in neg if not x['no_outflow_gross_sufficient']];gross=[x for x in neg if x['no_outflow_gross_sufficient']]
 # Cross-check the backward energy reconstruction against direct v0.736 T start energy for the 29 M-unseen sources.
 err=[]
 byseed={x['seed']:x for x in rows}
 for d in M_ROOT.glob('source_*'):
  raw=json.loads((d/'raw.json').read_text()); err.append(abs(float(raw['T']['records'][0]['start_energy'])-float(byseed[int(raw['seed'])]['e0'])))
 facts={
  'v0737_exact':True,'natural_exposure32':len(rows)==32,'packet_positive2':sum(x['packet_positive'] for x in rows)==2,'packet_negative30':len(neg)==30,
  'backward_energy_reconstruction_matches_direct29':max(err,default=0.0)<=1e-12,
  'packet_negative_gross_insufficient25':len(ins)==25,'packet_negative_gross_sufficient5':len(gross)==5,
  'gross_insufficient_shortfall_not_marginal':statistics.median([x['no_outflow_shortfall'] for x in ins])>0.7 and sum(x['no_outflow_shortfall']<=0.2 for x in ins)==1,
  'sparse_conversion_majority':sum(x['conversion_positive_ticks']<=3 for x in neg)==26 and statistics.median([x['conversion_positive_ticks'] for x in neg])==2,
  'frontloaded_income_majority':statistics.median([x['first6_income_fraction'] for x in neg])>0.8,
  'late_income_below_outflow_majority':sum(x['last6_income']<x['last6_outflow']-1e-9 for x in neg)==27,
  'gross_sufficient_all_alive':all(x['T_alive_endpoint'] for x in gross),
 }
 contracts={
  'zero_simulation_review':True,'no_outflow_envelope_is_optimistic_fixed_trajectory_bound_not_counterfactual_claim':True,
  'packet_positive2_retained_as_context_not_general_bottleneck':True,'packet_negative30_primary_general_residual_description':True,
  'majority_replenishment_insufficiency_precedes_outflow_repricing':True,'gross_sufficient5_retained_as_second_stage_outflow_stratum':True,
  'do_not_raise_conversion_capacity_again':True,'do_not_adjust_environment_or_resource_supply_from_this_review':True,
  'next_observer_reuses_v0712_acquisition_store_authority':True,'future_replay_keeps_all32_checkpoints_then_stratifies_packet_negative30':True,
  'future_T_must_exact_rebuild_frozen_v0727':True,'observer_read_only_no_shared_runtime_change':True,'no_new_fresh_first':True,'selection_v7_hold':True,
 }
 result={
  'schema':'se-first-newborn-post-conversion-residual-reserve-budget-review-v1',
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
  'context':{'natural_exposure_count':32,'packet_positive_count':2,'packet_negative_count':30},
  'packet_negative30':{
   'gross_insufficient_count':len(ins),'gross_sufficient_count':len(gross),'alive_endpoint_count':sum(x['T_alive_endpoint'] for x in neg),
   'insufficient_shortfall':q([x['no_outflow_shortfall'] for x in ins]),'insufficient_shortfall_le_0p2_count':sum(x['no_outflow_shortfall']<=0.2 for x in ins),
   'conversion_positive_ticks':q([float(x['conversion_positive_ticks']) for x in neg]),'conversion_positive_ticks_le3_count':sum(x['conversion_positive_ticks']<=3 for x in neg),
   'first6_income_fraction':q([x['first6_income_fraction'] for x in neg]),'last6_income_lt_outflow_count':sum(x['last6_income']<x['last6_outflow']-1e-9 for x in neg),
  },
  'gross_sufficient5':{
   'no_outflow_cross_step':q([float(x['no_outflow_cross_step']) for x in gross]),
   'outflow_at_no_outflow_cross':q([float(x['outflow_at_no_outflow_cross']) for x in gross]),
   'actual_T_max_shortfall':q([1.8-x['T_max_policy'] for x in gross]),
   'all_alive_endpoint':all(x['T_alive_endpoint'] for x in gross),
  },
  'identifiability_gap':{
   'current_raw_can_show':'energy income/outflow, converted0 cadence and fixed-trajectory gross sufficiency',
   'current_raw_cannot_distinguish':['source did not select HARVEST','HARVEST selected but resolver/resource unavailable','successful raw acquisition but channel/store affinity limited','object/share raw-store ingress versus HARVEST ingress','processing/support limitation after store refill'],
   'selected_observer_fields':['HARVEST selected','HARVEST resolution success/failure','raw resource delta','harvest store delta','object/raw-share store delta','direct energy share','store pre/post metabolism/end','converted/decayed by channel','processing support/requested/realized energy'],
  },
  'classification':CLASS,'next_component':NEXT,'simulation_runs':0,'raw_mutation':False,'intervention_authorized':False,'environment_change_authorized':False,'conversion_repricing_authorized':False,'packet_repricing_authorized':False,'selection_qualified':False,'V7_authorized':False,
 }
 result['canonical_sha256']=canon(result);return result

def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({k:r[k] for k in ('packet_negative30','gross_sufficient5','identifiability_gap','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
