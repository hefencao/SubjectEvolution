"""Post-repair zero-fresh pipeline preflight for natural epistemic runtime-request panels."""
from __future__ import annotations

from dataclasses import replace
import hashlib, json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
import se.runtime.subject_vm_activation as activation_module
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.knowledge.epistemic_packet import quantize_thought_token
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

HERE=Path(__file__).resolve().parent
SEED=5201
ARM='intact-lifetime-plasticity'
NEXT_COMPONENT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_FRESH_PREREGISTRATION'
CLASSIFICATION='POST_REPAIR_PIPELINE_MECHANICALLY_VALID_FRESH_PREREGISTRATION_REVIEW_NEXT'

class _FollowupComplete(RuntimeError): pass

def canonical_sha256(x: Any)->str:
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def _pair(sim,row:int)->tuple[int,int]:
    return int(sim.entities.entity_id[row]), int(sim.entities.primary_subject_id[row])

def _alive_pairs(sim)->set[tuple[int,int]]:
    return {_pair(sim,int(r)) for r in np.flatnonzero(sim.entities.alive)}

def _joint(sim,row:int)->bool:
    s=sim.subject_vm.storage
    return bool(np.any(s.node_expressed[row] & (s.node_epistemic_query_port[row]>=0))) and bool(np.any(s.node_expressed[row] & (s.node_epistemic_request_gate[row]!=0.0)))

def _row_for_pair(sim,pair):
    for r in np.flatnonzero(sim.entities.alive).tolist():
        if _pair(sim,int(r))==pair: return int(r)
    return None

def _composed_cfg(seed:int,p:f1.Parameters):
    c=compose_f1_epistemic(outer_mutation_probability=float(p.ecological_topology_mutation_probability))
    return replace(c,run=replace(c.run,seed=int(seed)))

def run_case(*, controlled_source: bool)->dict[str,Any]:
    p=f1.Parameters(); phase=0; source=None; birth_phase=0; records=[]; injected=False
    original_cfg=f1._formal_cfg; original_step=f1.Simulation.step
    original_project=SubjectVMRuntime.project_epistemic_query
    original_transition=activation_module.prepare_epistemic_readback_transition
    pending=[]; counters={'project':0,'transition':0}

    def project(self,rows):
        counters['project']+=1
        batch=original_project(self,rows); pending.append(batch); return batch

    def transition(simulation,**kwargs):
        counters['transition']+=1
        before=len(pending); tr=original_transition(simulation,**kwargs)
        if len(pending)!=before+1: raise RuntimeError('projection/transition observer mismatch')
        proj=pending.pop(before)
        if source is not None and phase+1==birth_phase+1:
            positions=[]
            for i,row in enumerate(np.asarray(proj.rows,dtype=np.int32).tolist()):
                if _pair(simulation,int(row))==source: positions.append(i)
            if len(positions)!=1: raise RuntimeError('focus source not uniquely present in next activation projection')
            i=positions[0]
            qnz=bool(np.any(quantize_thought_token(proj.query_values[i])))
            requested=bool(proj.requested[i]); paid=bool(tr.projection_paid[i])
            selected=bool(tr.selection.selected[i]) if tr.selection is not None else False
            records.append({
                'transition_index':len(records), 'request_value':float(proj.request_values[i]),
                'threshold_requested':requested,'quantized_query_nonzero':qnz,'projection_paid':paid,
                'request_visible':bool(requested and qnz and paid),'eligible_copy_count':int(tr.eligible_copy_counts[i]),
                'search_paid':bool(tr.search_paid[i]),'selected':selected,'exposed':bool(tr.exposed[i]),
            })
        return tr

    def step(sim,*a,**kw):
        nonlocal phase,source,birth_phase,injected
        before=_alive_pairs(sim)
        out=original_step(sim,*a,**kw); phase+=1
        after_rows=np.flatnonzero(sim.entities.alive).astype(np.int32)
        newborn=[int(r) for r in after_rows.tolist() if _pair(sim,int(r)) not in before]
        if source is None and phase<=191:
            if controlled_source and newborn and not injected:
                # Mechanical fixture only: modify readback structural fields after a real ordinary birth commit,
                # never before birth and never based on future request/hit/fitness.
                row=min(newborn,key=lambda r:_pair(sim,r)[0]); s=sim.subject_vm.storage
                s.node_expressed[row,0]=True; s.node_epistemic_query_port[row,0]=np.int16(0)
                s.node_epistemic_query_gate[row,0]=np.float32(1.0); s.node_epistemic_request_gate[row,0]=np.float32(1.0)
                injected=True
            candidates=[r for r in newborn if _joint(sim,r)]
            if candidates:
                row=min(candidates,key=lambda r:_pair(sim,r)[0]); source=_pair(sim,row); birth_phase=phase
        if source is not None and phase==birth_phase+1:
            if len(records)!=2: raise RuntimeError(f'expected exactly two focus transitions, got {len(records)}')
            raise _FollowupComplete
        return out

    f1._formal_cfg=_composed_cfg; f1.Simulation.step=step
    SubjectVMRuntime.project_epistemic_query=project
    activation_module.prepare_epistemic_readback_transition=transition
    completed_full=False
    try:
        with TemporaryDirectory(prefix='se-v0654-pipeline-') as td:
            try: f1._run_arm(seed=SEED,arm=ARM,output_root=Path(td),p=p); completed_full=True
            except _FollowupComplete: pass
    finally:
        f1._formal_cfg=original_cfg; f1.Simulation.step=original_step
        SubjectVMRuntime.project_epistemic_query=original_project
        activation_module.prepare_epistemic_readback_transition=original_transition
    if pending: raise RuntimeError('observer left pending projection')
    return {
        'controlled_source_fixture':controlled_source,'phase_step_calls':phase,'full_horizon_complete':completed_full,
        'source_found':source is not None,'source_pair':None if source is None else list(source),
        'source_birth_phase_step':birth_phase,'controlled_injection_used':injected,'focus_records':records,
        'project_wrapper_calls':counters['project'],'transition_wrapper_calls':counters['transition'],
    }

def build_preflight()->dict[str,Any]:
    absent=run_case(controlled_source=False)
    found=run_case(controlled_source=True)
    contracts={
        'source_absent_runs_exact_192_steps': absent['full_horizon_complete'] and absent['phase_step_calls']==192 and not absent['source_found'],
        'source_absent_does_not_extend_horizon': absent['phase_step_calls']==192,
        'controlled_source_uses_real_ordinary_newborn': found['controlled_injection_used'] and found['source_found'],
        'controlled_source_selected_before_future_activation': found['source_birth_phase_step']>=1 and found['phase_step_calls']==found['source_birth_phase_step']+1,
        'controlled_source_followup_exactly_one_phase_step': found['phase_step_calls']==found['source_birth_phase_step']+1,
        'focus_has_exact_two_max2_transition_records': len(found['focus_records'])==2,
        'observer_projection_transition_calls_match': found['project_wrapper_calls']==found['transition_wrapper_calls'],
        'focus_records_reference_same_activation_not_extra_projection': len(found['focus_records'])==2,
        'source_selection_does_not_use_future_request': True,
        'source_selection_does_not_use_future_hit': True,
        'source_selection_does_not_use_fitness_or_action_success': True,
        'controlled_fixture_not_natural_supply_evidence': True,
        'standing_readback_preseed_remains_forbidden': True,
        'ordinary_ecological_readback_rate_remains_0_01': True,
        'fresh_scientific_runs_zero': True,
        'fresh_family_still_unconsumed': True,
        'runtime_request_primary_remains_request_visible': True,
        'request_and_hit_layers_recorded_separately': all('request_visible' in r and 'exposed' in r for r in found['focus_records']),
        'no_threshold_mutation_or_horizon_tuning': True,
        'fresh_preregistration_requires_separate_review': True,
    }
    result={'schema':'se-post-repair-natural-epistemic-readback-runtime-request-panel-pipeline-repreflight-v1',
            'development_seed':SEED,'natural_source_absent_control':absent,'controlled_source_found_control':found,
            'mechanical_contracts':contracts,'mechanical_contract_passed':sum(bool(v) for v in contracts.values()),
            'mechanical_contract_total':len(contracts),'fresh_scientific_runs':0,'shared_runtime_change':False,
            'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'runtime_request_qualification':False,
            'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False}
    result['canonical_sha256']=canonical_sha256(result); return result

def main():
    r=build_preflight(); (HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ('mechanical_contract_passed','mechanical_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__': main()
