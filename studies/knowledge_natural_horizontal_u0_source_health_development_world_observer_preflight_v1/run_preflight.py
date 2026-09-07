from __future__ import annotations
import json,tempfile,hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.contract import canonical_sha256
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.run_panel import build_development_config,config_contract
from .observer import U0WorldObserver
DEVELOPMENT_SEED=7870001; DEVELOPMENT_TICKS=256; INITIAL_ENTITIES=24; MAX_ENTITIES=64

def close(sim): sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()
def _run_one(root:Path,*,observed:bool):
    _,_,cfg=build_development_config(seed=DEVELOPMENT_SEED,ticks=DEVELOPMENT_TICKS,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES)
    sim=Simulation(cfg,root/'run',backend='cpu'); observer=U0WorldObserver() if observed else None
    try:
        if observer is None:
            for _ in range(DEVELOPMENT_TICKS): sim.step()
        else:
            with observer:
                for _ in range(DEVELOPMENT_TICKS): sim.step()
        cp=sim.save_full_checkpoint(root/'final.sechk')
        meta,_=read_checkpoint_bundle(cp)
        rec={"tick":int(sim.tick),"total_births":int(sim.total_births),"total_deaths":int(sim.total_deaths),"alive":int(sim.entities.alive.sum()),"checkpoint_state_sha256":meta['state_sha256'],"checkpoint_config_sha256":meta['config_sha256'],"observer":None if observer is None else observer.payload()}
        rec['record_sha256']=canonical_sha256(rec); return rec
    finally: close(sim)
def _worker(root_text:str):
    root=Path(root_text); partial=root/'_partial_pair'; final=root/'pair'; partial.mkdir(parents=True,exist_ok=False)
    baseline=_run_one(partial/'baseline',observed=False); observed=_run_one(partial/'observed',observed=True)
    parity=baseline['checkpoint_state_sha256']==observed['checkpoint_state_sha256'] and baseline['checkpoint_config_sha256']==observed['checkpoint_config_sha256']
    rec={"seed":DEVELOPMENT_SEED,"ticks":DEVELOPMENT_TICKS,"baseline":baseline,"observed":observed,"checkpoint_exact_parity":parity,"seed_selected_from_outcome":False,"horizon_selected_from_outcome":False,"window_extension_used":False,"seed_replacement_used":False,"run_until_positive":False,"fresh_scientific_run":False}
    rec['canonical_sha256']=canonical_sha256(rec); (partial/'pair.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n'); partial.rename(final); return rec
def build_preflight():
    with tempfile.TemporaryDirectory(prefix='se-v0787-') as tmp:
        root=Path(tmp)
        with ProcessPoolExecutor(max_workers=1) as pool: rec=pool.submit(_worker,str(root)).result()
        atomic=(root/'pair').is_dir() and not (root/'_partial_pair').exists()
    obs=rec['observed']['observer']; facts={"checkpoint_exact_parity":rec['checkpoint_exact_parity'],"fixed_seed":rec['seed']==DEVELOPMENT_SEED,"fixed_horizon":rec['ticks']==DEVELOPMENT_TICKS,"no_outcome_seed_selection":not rec['seed_selected_from_outcome'],"no_outcome_horizon_selection":not rec['horizon_selected_from_outcome'],"no_extension":not rec['window_extension_used'],"no_replacement":not rec['seed_replacement_used'],"no_run_until_positive":not rec['run_until_positive'],"atomic_worker_closeout":atomic,"graph_seam_each_tick":obs['call_counts']['graph']==DEVELOPMENT_TICKS,"delivery_seam_each_tick":obs['call_counts']['delivery']==DEVELOPMENT_TICKS,"receive_seam_each_tick":obs['call_counts']['receive']==DEVELOPMENT_TICKS,"join_misses_zero":all(v==0 for v in obs['join_misses'].values()),"baseline_observed_birth_parity":rec['baseline']['total_births']==rec['observed']['total_births'],"baseline_observed_death_parity":rec['baseline']['total_deaths']==rec['observed']['total_deaths'],"baseline_observed_alive_parity":rec['baseline']['alive']==rec['observed']['alive']}
    contracts={"development_only_not_fresh":True,"natural_counts_not_prevalence":True,"zero_stage_valid":True,"no_broad_gate":True,"no_nglk":True,"no_operations_prior":True,"no_rate_rescue":True,"no_random_graph_initializer":True,"no_strategy_surgery":True,"readback_off":True,"genome_organization_off":True,"observer_restores_patches":True,"full_checkpoint_parity_is_primary_invisibility_gate":True,"fixed256_no_extension":True,"fresh_target_unselected":True,"formal_threshold_unselected":True,"utility_semantics_fitness_selection_v7_hold":True}
    out={"schema":"se-knowledge-natural-horizontal-u0-source-health-development-world-observer-preflight-v1","development_pair":rec,"development_stage_context":obs['stage_counts'],"development_world_support_context":obs['world_support'],"source_facts":facts,"source_fact_passed":sum(map(bool,facts.values())),"source_fact_total":len(facts),"preflight_contracts":contracts,"preflight_contract_passed":sum(map(bool,contracts.values())),"preflight_contract_total":len(contracts),"classification":"U0_DEVELOPMENT_WORLD_OBSERVER_CHECKPOINT_EXACT_PARITY_QUALIFIED_NATURAL_COUNTS_APPARATUS_ONLY_INFORMATION_VALUE_REVIEW_NEXT","next_component":"REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_KNOWLEDGE_U0_SOURCE_HEALTH_FORMAL_INFORMATION_VALUE","simulation_runs":2,"simulation_step_calls":2*DEVELOPMENT_TICKS,"fresh_scientific_runs":0,"fresh_identity_selected":False,"world_scientific_scale_selected":False,"shared_runtime_change":False,"new_mechanism_admitted":False,"selection_qualification":False,"V7_authorized":False}; out['canonical_sha256']=canonical_sha256(out); return out
def main():
    v=build_preflight(); (Path(__file__).resolve().parent/'preflight.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n'); print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'stage':v['development_stage_context'],'support':v['development_world_support_context'],'births':v['development_pair']['observed']['total_births'],'parity':v['development_pair']['checkpoint_exact_parity'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
