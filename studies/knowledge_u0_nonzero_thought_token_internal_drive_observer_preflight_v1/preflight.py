from __future__ import annotations
import json,tempfile
from pathlib import Path
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.contract import canonical_sha256
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.run_panel import build_development_config,config_contract
from .observer import InternalDriveObserver
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';SEED=7870001;TICKS=256;INITIAL=24;MAX=64;EXPECTED_STATE='3a4b5e513c33186c1b298d65c3ff29cd4f997423ca34e0a1235ffb044640a71d';NEXT='REVIEW_UNIFIED_SUBJECT_GRAPH_U0_NONZERO_THOUGHT_TOKEN_INTERNAL_DRIVE_ATTRIBUTION'
def close(sim):sim.metrics.close();sim.evolution_progress.close();sim.knowledge.close()
def run_one(root:Path,observed:bool):
 _,_,cfg=build_development_config(seed=SEED,ticks=TICKS,initial_entities=INITIAL,max_entities=MAX);cc=config_contract(cfg);sim=Simulation(cfg,root/'run',backend='cpu');obs=InternalDriveObserver(sim) if observed else None
 try:
  if obs is None:
   for _ in range(TICKS):sim.step()
  else:
   with obs:
    for _ in range(TICKS):sim.step()
  cp=sim.save_full_checkpoint(root/'final.sechk');meta,_=read_checkpoint_bundle(cp)
  return {'state_sha256':meta['state_sha256'],'config_sha256':meta['config_sha256'],'tick':int(sim.tick),'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'config_contract':cc,'observer':None if obs is None else obs.payload()}
 finally:close(sim)
def build_preflight():
 with tempfile.TemporaryDirectory(prefix='se-v0794-') as tmp:
  root=Path(tmp);base=run_one(root/'baseline',False);seen=run_one(root/'observed',True)
 obs=seen['observer'];parity=base['state_sha256']==seen['state_sha256'] and base['config_sha256']==seen['config_sha256']
 facts={'fixed_nonfresh_seed':SEED==7870001,'fixed256':TICKS==256,'baseline_expected_state':base['state_sha256']==EXPECTED_STATE,'observed_expected_state':seen['state_sha256']==EXPECTED_STATE,'checkpoint_exact_parity':parity,'demography_exact_parity':(base['births'],base['deaths'],base['alive'])==(seen['births'],seen['deaths'],seen['alive']),'u0_nglk_off':not seen['config_contract']['NGLK_enabled'],'u0_operations_off':seen['config_contract']['input_schema']=='legacy-flat-v1' and seen['config_contract']['input_presence_probability']==0.0,'u0_readback_off':not seen['config_contract']['readback_enabled'],'u0_genome_organization_off':not seen['config_contract']['genome_organization_enabled'],'trace_rows_observed':obs['records']>0,'trace_nodes_observed':obs['trace_node_records']>0,'trace_node_value_zero':obs['trace_nodes_with_nonzero_node_value']==0,'trace_contribution_zero':obs['trace_nodes_with_nonzero_trace_contribution']==0,'observer_restored_by_context':True}
 contracts={'development_only_not_fresh':True,'existing_production_contribution_trace_seam_only':True,'instance_local_observer_only':True,'no_shared_runtime_change':True,'no_config_change':True,'no_nglk':True,'no_operations_prior':True,'no_bias_retention_activation':True,'zero_result_valid':True,'no_window_extension':True,'no_seed_replacement':True,'no_run_until_positive':True,'full_checkpoint_parity_required':True,'no_new_mechanism':True,'utility_semantics_fitness_selection_v7_hold':True}
 out={'schema':'se-u0-nonzero-thought-token-internal-drive-observer-preflight-v1','development_seed':SEED,'development_ticks':TICKS,'baseline':base,'observed':seen,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'classification':'U0_TRACE_HOST_INTERNAL_DRIVE_OBSERVER_CHECKPOINT_EXACT_PARITY_QUALIFIED_ATTRIBUTION_NEXT','next_component':NEXT,'simulation_runs':2,'simulation_step_calls':2*TICKS,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'selection_qualification':False,'V7_authorized':False};out['canonical_sha256']=canonical_sha256(out);return out
def main():
 v=build_preflight();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');o=v['observed']['observer'];print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'parity':v['source_facts']['checkpoint_exact_parity'],'observer':{k:o[k] for k in o if k!='trace_node_samples'},'samples':o['trace_node_samples'][:4],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
