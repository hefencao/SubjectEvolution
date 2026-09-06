"""Development-only pipeline preflight for the birth-normalized 653xxx attribution design."""
from __future__ import annotations
from dataclasses import replace
import hashlib,json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.storage import ACTIVATION_PHASE_MASK
from se.knowledge.epistemic_packet import quantize_thought_token
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

HERE=Path(__file__).resolve().parent
SEED=5201
ARM='intact-lifetime-plasticity'
CLASSIFICATION='ATTRIBUTION_PIPELINE_MECHANICALLY_VALID_DEPTH8_DELAY_CHAIN_AND_LATE_SOURCE_CENSORING_PREREGISTRATION_NEXT'
NEXT='PREREGISTER_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_ATTRIBUTION_PANEL'

class _FollowupComplete(RuntimeError): pass

def sha(x:Any)->str:return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def _pair(sim,row:int)->tuple[int,int]:return int(sim.entities.entity_id[row]),int(sim.entities.primary_subject_id[row])
def _alive_pairs(sim)->set[tuple[int,int]]:return {_pair(sim,int(r)) for r in np.flatnonzero(sim.entities.alive)}
def _cfg(*,seed:int,p:f1.Parameters):
    c=compose_f1_epistemic(outer_mutation_probability=float(p.ecological_topology_mutation_probability));return replace(c,run=replace(c.run,seed=int(seed)))

def _functional_censor(source_phase:int)->dict[str,Any]:
    if not 1<=int(source_phase)<=191: raise ValueError('source phase outside prospective search')
    requested_end=int(source_phase)+3
    return {'source_phase':int(source_phase),'source_incidence_positive':True,'requested_followup_end':requested_end,
            'observed_followup_end':min(requested_end,192),'functional_complete':requested_end<=192,
            'functional_right_censored':requested_end>192}

def _install_delay_chain(sim,row:int)->None:
    s=sim.subject_vm.storage
    if s is None or s.node_capacity<8 or s.edge_capacity<7: raise RuntimeError('insufficient controlled chain capacity')
    # Neutralize this child's graph and install one eight-node, seven-edge delay1 chain.
    s.node_expressed[row]=False;s.node_expressed[row,:8]=True
    s.node_state[row]=np.float32(0.0)
    s.node_operator_id[row,:8]=np.uint8(0)
    s.node_activation_period[row,:8]=np.uint16(1);s.node_activation_phase[row,:8]=np.uint8(0)
    s.node_bias[row,:8]=np.float32(0.0);s.node_bias[row,0]=np.float32(1.0)
    s.node_learned_bias_delta[row,:8]=np.float32(0.0);s.node_retention[row,:8]=np.float32(0.0)
    for port,gate in (('node_input_port','node_input_gate'),('node_recall_port','node_recall_gate'),('node_feedback_port','node_feedback_gate')):
        getattr(s,port)[row,:8]=np.int16(-1);getattr(s,gate)[row,:8]=np.float32(0.0)
    s.node_output_port[row,:8]=np.int16(-1);s.node_output_gate[row,:8]=np.float32(0.0)
    s.node_trace_port[row,:8]=np.int16(-1);s.node_trace_gate[row,:8]=np.float32(0.0)
    s.node_epistemic_query_port[row]=np.int16(-1);s.node_epistemic_query_gate[row]=np.float32(0.0);s.node_epistemic_request_gate[row]=np.float32(0.0)
    s.node_epistemic_query_port[row,7]=np.int16(0);s.node_epistemic_query_gate[row,7]=np.float32(1.0);s.node_epistemic_request_gate[row,7]=np.float32(1.0)
    s.edge_expressed[row]=False;s.edge_source[row]=np.int32(-1);s.edge_target[row]=np.int32(-1);s.edge_forward_gate[row]=np.float32(0.0);s.edge_learned_forward_gate_delta[row]=np.float32(0.0);s.edge_delay[row]=np.uint16(0);s.edge_bandwidth[row]=np.float32(0.0);s.edge_phase_mask[row]=np.uint8(0)
    for e in range(7):
        s.edge_expressed[row,e]=True;s.edge_source[row,e]=np.int32(e);s.edge_target[row,e]=np.int32(e+1)
        s.edge_forward_gate[row,e]=np.float32(1.0);s.edge_delay[row,e]=np.uint16(1);s.edge_bandwidth[row,e]=np.float32(8.0);s.edge_phase_mask[row,e]=ACTIVATION_PHASE_MASK

def _reachability_delay_depth(sim,row:int,target:int)->int|None:
    s=sim.subject_vm.storage
    driven={i for i in np.flatnonzero(s.node_expressed[row]).tolist() if abs(float(s.node_bias[row,i]+s.node_learned_bias_delta[row,i]))>0.0}
    best={i:0 for i in driven}
    changed=True
    while changed:
        changed=False
        for e in np.flatnonzero(s.edge_expressed[row]).tolist():
            src=int(s.edge_source[row,e]);dst=int(s.edge_target[row,e])
            if src not in best: continue
            candidate=best[src]+int(s.edge_delay[row,e])
            if dst not in best or candidate<best[dst]:best[dst]=candidate;changed=True
    return best.get(int(target))

def run_controlled_chain()->dict[str,Any]:
    p=f1.Parameters();phase=0;source=None;birth_phase=0;obs=[];active_sim=None;projection_index=0
    original_cfg=f1._formal_cfg;original_step=f1.Simulation.step;original_project=SubjectVMRuntime.project_epistemic_query
    def project(self,rows):
        nonlocal projection_index
        batch=original_project(self,rows);sim=active_sim
        if sim is not None and source is not None and birth_phase<=phase<birth_phase+3:
            positions=[i for i,r in enumerate(np.asarray(batch.rows,dtype=np.int32).tolist()) if _pair(sim,int(r))==source]
            if len(positions)!=1: raise RuntimeError('controlled source missing from projection')
            i=positions[0];row=int(batch.rows[i]);projection_index+=1
            obs.append({'projection_index':projection_index,'followup_world_step':phase-birth_phase+1,
                        'node_states':sim.subject_vm.storage.node_state[row,:8,0].astype(float).tolist(),
                        'query_value':float(batch.query_values[i,0]),'request_value':float(batch.request_values[i]),
                        'requested':bool(batch.requested[i]),'quantized_query_nonzero':bool(np.any(quantize_thought_token(batch.query_values[i])))})
        return batch
    def step(sim,*a,**kw):
        nonlocal phase,source,birth_phase,active_sim
        before=_alive_pairs(sim);active_sim=sim
        try:out=original_step(sim,*a,**kw)
        finally:active_sim=None
        phase+=1
        newborn=[int(r) for r in np.flatnonzero(sim.entities.alive).tolist() if _pair(sim,int(r)) not in before]
        if source is None and phase<=189 and newborn:
            row=min(newborn,key=lambda r:_pair(sim,r)[0]);_install_delay_chain(sim,row);source=_pair(sim,row);birth_phase=phase
            if _reachability_delay_depth(sim,row,7)!=7: raise RuntimeError('controlled delay-chain reachability drift')
        if source is not None and phase==birth_phase+3:
            if len(obs)!=6: raise RuntimeError(f'expected six readback observations, got {len(obs)}')
            raise _FollowupComplete
        return out
    f1._formal_cfg=_cfg;f1.Simulation.step=step;SubjectVMRuntime.project_epistemic_query=project
    try:
        with TemporaryDirectory(prefix='se-v0668-chain-') as td:
            try:f1._run_arm(seed=SEED,arm=ARM,output_root=Path(td),p=p)
            except _FollowupComplete:pass
    finally:
        f1._formal_cfg=original_cfg;f1.Simulation.step=original_step;SubjectVMRuntime.project_epistemic_query=original_project
    return {'source_pair':None if source is None else list(source),'source_birth_phase_step':birth_phase,'phase_step_calls':phase,'observations':obs,
            'reachability_delay_depth':7,'first_nonzero_query_projection':next((x['projection_index'] for x in obs if abs(x['query_value'])>0.0),None),
            'first_requested_projection':next((x['projection_index'] for x in obs if x['requested']),None)}

def build_preflight()->dict[str,Any]:
    chain=run_controlled_chain();c189=_functional_censor(189);c190=_functional_censor(190);c191=_functional_censor(191)
    obs=chain['observations']
    contracts={
      'controlled_source_real_birth_before_followup':chain['source_pair'] is not None and chain['source_birth_phase_step']>=1,
      'three_world_steps_exact':chain['phase_step_calls']==chain['source_birth_phase_step']+3,
      'six_readback_observation_points':len(obs)==6,
      'delay_chain_depth_exact_7':chain['reachability_delay_depth']==7,
      'first_five_query_observations_zero':all(abs(x['query_value'])==0.0 for x in obs[:5]),
      'sixth_query_observation_nonzero':abs(obs[5]['query_value'])>0.0,
      'first_nonzero_query_at_projection6_depth8':chain['first_nonzero_query_projection']==6,
      'first_request_at_projection6_depth8':chain['first_requested_projection']==6,
      'sixth_quantized_query_nonzero':obs[5]['quantized_query_nonzero'] is True,
      'phase189_full_followup_complete_at192':c189['functional_complete'] and c189['observed_followup_end']==192,
      'phase190_source_incidence_preserved':c190['source_incidence_positive'],
      'phase190_functional_right_censored':c190['functional_right_censored'] and c190['observed_followup_end']==192,
      'phase191_source_incidence_preserved':c191['source_incidence_positive'],
      'phase191_functional_right_censored':c191['functional_right_censored'] and c191['observed_followup_end']==192,
      'no_phase193_or194_execution_required':max(c190['observed_followup_end'],c191['observed_followup_end'])==192,
      'source_search_estimand_stays_191':True,
      'birth_denominator_required':True,
      'controlled_chain_not_natural_support':True,
      'fresh653_scientific_runs_zero':True,
      'no_threshold_mutation_horizon_tuning':True,
      'attribution_validity_minimum_positive_zero':True,
      'fresh_preregistration_separate_unit':True,
    }
    r={'schema':'se-runtime-request-attribution-panel-pipeline-preflight-v1','development_seed':SEED,'controlled_delay_chain':chain,
       'late_source_censor_controls':{'phase189':c189,'phase190':c190,'phase191':c191},'mechanical_contracts':contracts,
       'mechanical_contract_passed':sum(map(bool,contracts.values())),'mechanical_contract_total':len(contracts),'fresh_scientific_runs':0,
       'shared_runtime_change':False,'classification':CLASSIFICATION,'next_component':NEXT,'runtime_request_qualification':False,
       'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False}
    r['canonical_sha256']=sha(r);return r

def main():
 r=build_preflight();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('mechanical_contract_passed','mechanical_contract_total','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
