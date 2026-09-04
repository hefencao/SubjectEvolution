from __future__ import annotations
import hashlib,json
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import Any
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters,_subject_vm_config
from se.subject_vm.storage import SubjectVMStorage

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
RAW=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_input_binding_operation_ecological_source_health_v1/raw.json')
ASSESSMENT=RAW.with_name('assessment.json')
SCHEMA='se-cognition-subject-vm-evolved-structure-causal-transfer-audit-design-review-v1'
SOURCE_COUNT=32
LINEAGES_PER_SOURCE=24
EXTERNAL_SLOTS=(1,2,3,4)
TRACE_PORTS=(1,2,3,4)

def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()

def build_review()->dict[str,Any]:
 raw=json.loads(RAW.read_text()); assessment=json.loads(ASSESSMENT.read_text())
 if assessment['classification']!='GENERIC_INPUT_OPERATION_SOURCE_HEALTH_WITHIN_OR_ABOVE_PROFILE_REFERENCE': raise RuntimeError('fresh423 assessment authority drift')
 endpoints={}
 for source in raw['sources']:
  seed=int(source['source_seed'])
  for rec in source['records']:
   key=(seed,int(rec['lineage']))
   endpoints[key]={'generation':int(rec['generation']),'entity_id':int(rec['child_entity_id']),'subject_id':int(rec['child_subject_id'])}
 if len(endpoints)!=SOURCE_COUNT*LINEAGES_PER_SOURCE: raise RuntimeError('endpoint count drift')
 endpoint_generations=Counter(v['generation'] for v in endpoints.values())
 if endpoint_generations!=Counter({2:628,3:140}): raise RuntimeError(f'endpoint generation drift: {endpoint_generations}')
 cfg=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile='ecological')
 topo=cfg.topology_evolution
 if int(topo.max_expressed_nodes)!=8 or float(topo.node_period_probability)!=0.0: raise RuntimeError('path horizon authority drift')
 storage=SubjectVMStorage(cfg,LINEAGES_PER_SOURCE)
 arrays=tuple(storage.structural_array_names())
 raw_bytes_per_source=sum(int(getattr(storage,n).nbytes) for n in arrays)
 # Production carrier has period 1; period mutation is disabled. Edge routing can only choose delay 0/1.
 lifecycle=(PROJECT/'src/se/subject_vm/lifecycle.py').read_text()
 if 'storage.edge_delay[child_row, edge] = np.uint16(0 if zero_delay_valid' not in lifecycle: raise RuntimeError('edge delay routing contract drift')
 bootstrap=(PROJECT/'src/se/experiments/subject_vm_feedback_mixing_standing_variation.py').read_text()
 if 'storage.edge_delay[row, edge] = np.uint16(1)' not in bootstrap: raise RuntimeError('carrier edge-delay authority drift')
 max_simple_edges=int(topo.max_expressed_nodes)-1
 max_delay_ticks_per_edge=1
 horizon_ticks=max_simple_edges*max_delay_ticks_per_edge+1
 body={
  'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_FUNCTIONAL_AUDIT_DESIGN_REVIEW','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'frozen423_rerun_authorized':False,
  'frozen423':{'raw_sha256':file_sha256(RAW),'assessment_sha256':file_sha256(ASSESSMENT),'source_count':SOURCE_COUNT,'lineages_per_source':LINEAGES_PER_SOURCE,'endpoint_count':len(endpoints),'endpoint_generation_counts':{str(k):v for k,v in sorted(endpoint_generations.items())},'raw_has_structural_snapshots':False},
  'snapshot_contract':{'timing':'after final scheduled birth of every lineage','conditioned_on_mutation_or_motif':False,'all_endpoints_persisted':True,'endpoint_count':len(endpoints),'storage_format':'one compressed NPZ per source plus JSON identity manifest','structural_array_names':list(arrays),'structural_array_count':len(arrays),'owner_entity_subject_identity_persisted':True,'raw_uncompressed_bytes_per_source':raw_bytes_per_source,'raw_uncompressed_bytes_all_sources':raw_bytes_per_source*SOURCE_COUNT,'raw_uncompressed_mib_all_sources':raw_bytes_per_source*SOURCE_COUNT/(1<<20),'dynamic_or_learned_state_persisted':False,'intermediate_birth_snapshots_persisted':False},
  'replay_contract':{'dynamic_state':'fresh zero initialized','learning_writes':False,'recall_feedback_inputs':'zero/absent','external_input_slots':list(EXTERNAL_SLOTS),'matching_trace_ports':list(TRACE_PORTS),'input_intervention':'binary impulse 0→1 at tick0 only','control':'all four audited external observed-current inputs remain zero','horizon_ticks':horizon_ticks,'ticks':list(range(horizon_ticks)),'horizon_authority':{'max_expressed_nodes':int(topo.max_expressed_nodes),'max_simple_edges':max_simple_edges,'max_edge_delay_ticks':max_delay_ticks_per_edge,'node_period_mutation_enabled':False,'carrier_node_period':1},'per_endpoint_matrix_shape':[4,4],'matrix_entry':'max absolute treatment-minus-control trace delta over frozen 8-tick horizon','matching_entries':'diagonal','cross_address_entries':'off-diagonal','exact_nonzero_is_descriptive_not_a_pass_threshold':True,'slot_names_used_symmetrically':True},
  'estimand_design':{'primary_future_estimand':'source support for >=1 endpoint with >=1 exact-nonzero diagonal causal influence','endpoint_prevalence_reported':True,'full_4x4_matrix_summary_reported':True,'off_diagonal_coupling_reported':True,'minimum_positive_required':0,'no_run_until_positive':True,'no_pool_widening_from_zero':True,'direct_same_node_motif_not_used':True},
  'decision':{'snapshot_design_selected':True,'recorder_shared_runtime_change_authorized':False,'fresh_execution_authorized':False,'mechanical_snapshot_replay_preflight_next':True,'selection_qualification':False,'V7_authorized':False,'next_p0':'PREFLIGHT_GENERIC_SUBJECT_VM_EVOLVED_STRUCTURE_FUNCTIONAL_REPLAY_RECORDER'},
  'classification':'ENDPOINT_FULL_STRUCTURAL_SNAPSHOT_AND_8_TICK_4X4_CAUSAL_MATRIX_DESIGN_QUALIFIED_RECORDER_PREFLIGHT_NEXT',
 }
 body['canonical_sha256']=canonical_sha256(body);return body

def main():
 v=build_review();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'classification':v['classification']}))
if __name__=='__main__':main()
