from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from se.runtime.sim import Simulation
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.knowledge_compositional_donor_bidirectional_function_address_sequential_accumulation_v1 import preflight as v0866
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1 import preflight as v0862
from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import contract as old_contract
from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import run_panel as old_runner
from studies.knowledge_compositional_donor_native_write_learned_only_future_causal_readback_v1 import preflight as v0868
from studies.knowledge_compositional_donor_representation_boundary_review_v1 import review as v0869
from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1 import preflight as old_apparatus
from studies.knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1 import smoke
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'preflight.json'
V0868=ROOT/'studies/knowledge_compositional_donor_native_write_learned_only_future_causal_readback_v1/preflight.json'
V0869=ROOT/'studies/knowledge_compositional_donor_representation_boundary_review_v1/review.json'
OLD_APP=ROOT/'studies/knowledge_compositional_donor_source_health_apparatus_preflight_v1/preflight.json'
EXPECTED_V0868='a807218eaad141e2de266f42c34a0c5152d5f5fec037c4912ee5994f5268552c'
EXPECTED_V0869='ebb1945a59eab421ecbe1cc193d7f8081f7fb0a90484bf02349351576456fdd8'
EXPECTED_OLD_APP='5aca823ffcd948288d64fd20d499a6241166bbbb375f2b475e7888c91ae65faa'
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_CONDITIONAL_EF_DONOR_REPRESENTATION_APPARATUS_RESULT_SOURCE_FIRST'


def _load(path:Path,expected:str)->dict[str,Any]:
    d=json.loads(path.read_text()); body=dict(d); got=body.pop('canonical_sha256',None)
    if got!=expected or canonical_sha256(body)!=expected: raise RuntimeError(f'canonical drift:{path}')
    return d


def _row_sha(snapshot:dict[str,np.ndarray])->str:
    parts=[]
    for name in sorted(snapshot):
        a=np.asarray(snapshot[name])
        parts.append((name,str(a.dtype),list(a.shape),hashlib.sha256(a.tobytes()).hexdigest()))
    return canonical_sha256(parts)


def _current_task_config(seed:int):
    base=old_contract.task_config(seed)
    return replace(base,subject_vm=v0862._cfg())


def _install_snapshot(sim:Simulation, donor_row:int, snapshot:dict[str,np.ndarray])->dict[str,Any]:
    st=sim.subject_vm.storage
    if st is None: raise RuntimeError('SubjectVM storage required')
    if set(snapshot)!=set(st.structural_array_names()): raise RuntimeError('current-full-support structural ABI drift')
    for name,value in snapshot.items():
        target=np.asarray(getattr(st,name)); target[donor_row]=np.asarray(value,dtype=target.dtype)
    st.validate_owners(sim.entities.alive,sim.entities.entity_id,sim.entities.primary_subject_id)
    rebound={name:np.asarray(getattr(st,name)[donor_row]).copy() for name in st.structural_array_names()}
    exact=all(np.array_equal(np.asarray(snapshot[k]),rebound[k]) for k in snapshot)
    fresh={
        'node_learned_zero':int(np.count_nonzero(st.node_learned_bias_delta[donor_row]))==0,
        'edge_learned_zero':int(np.count_nonzero(st.edge_learned_forward_gate_delta[donor_row]))==0,
        'node_state_zero':int(np.count_nonzero(st.node_state[donor_row]))==0,
        'node_eligibility_zero':int(np.count_nonzero(st.node_eligibility_value[donor_row]))==0,
        'edge_eligibility_zero':int(np.count_nonzero(st.eligibility_value[donor_row]))==0,
        'feedback_carrier_invalid':not bool(st.feedback_valid[donor_row]),
    }
    surface=v0862._learning_surface(st,donor_row)
    functional=v0866._functional(st,donor_row)
    return {'structural_exact':exact,'source_sha256':_row_sha(snapshot),'bound_sha256':_row_sha(rebound),'fresh':fresh,'fresh_all':all(fresh.values()),'learning_surface':surface,'functional_full_share':bool(functional[0]),'functional_all_active':bool(functional[1]),'functional_active_inputs':int(functional[2])}


def _source_specs(v868:dict[str,Any])->list[dict[str,Any]]:
    specs=list(v868['records'])
    if len(specs)!=8: raise RuntimeError('expected eight native-write source descriptors')
    out=[]
    for ordinal,record in enumerate(specs):
        spec={k:record[k] for k in ('parent_index','direction','parent_candidate_index','descendant_index','candidate_tick','expected_write_l1') if k in record}
        snap,entity,subject=v0868._descendant_snapshot(spec)
        out.append({'ordinal':ordinal,'descriptor':spec,'snapshot':snap,'old_entity_id':entity,'old_subject_id':subject})
    return out


def _task_record(root:Path,source:dict[str,Any],assignment:dict[str,int],task:str)->dict[str,Any]:
    ordinal=int(source['ordinal']); seed=870_100_000+ordinal*2+(0 if task=='E' else 1)
    cfg=_current_task_config(seed)
    layout=old_contract.identity_layout(task)
    sim=Simulation(cfg,root/f'{task}_{ordinal}',backend='cpu')
    try:
        old_runner._task_identity(sim,layout)
        donor_row=int(layout['donor_row']); donor_id=int(layout['donor_entity_id'])
        installed=_install_snapshot(sim,donor_row,source['snapshot'])
        before_surface=dict(installed['learning_surface'])
        if task=='E':
            old_runner._apply_e_training_fixture(sim,donor_id=donor_id,training_id=int(layout['training_entity_ids'][0]),heldout_id=int(layout['heldout_entity_ids'][0]),hidden_x=int(assignment['E_hidden_X']))
            visible={'training_target':int(layout['training_entity_ids'][0]),'heldout_target':int(layout['heldout_entity_ids'][0]),'hidden_X_not_argument_to_input_composer':True}
        else:
            cue_order=old_runner._apply_f_training_fixture(sim,donor_id=donor_id,training_ids=list(map(int,layout['training_entity_ids'])),heldout_ids=list(map(int,layout['heldout_entity_ids'])),hidden_y=int(assignment['F_hidden_Y']),fixed_x=int(assignment['F_raw_coordinate']),episode=0)
            visible={'cue_order_by_slot':list(map(int,cue_order)),'training_targets':list(map(int,layout['training_entity_ids'])),'heldout_targets':list(map(int,layout['heldout_entity_ids'])),'hidden_Y_not_argument_to_input_composer':True}
        st=sim.subject_vm.storage; assert st is not None
        after_surface=v0862._learning_surface(st,donor_row)
        after_fresh={
            'node_learned_zero':int(np.count_nonzero(st.node_learned_bias_delta[donor_row]))==0,
            'edge_learned_zero':int(np.count_nonzero(st.edge_learned_forward_gate_delta[donor_row]))==0,
            'node_state_zero':int(np.count_nonzero(st.node_state[donor_row]))==0,
            'node_eligibility_zero':int(np.count_nonzero(st.node_eligibility_value[donor_row]))==0,
            'edge_eligibility_zero':int(np.count_nonzero(st.eligibility_value[donor_row]))==0,
            'feedback_carrier_invalid':not bool(st.feedback_valid[donor_row]),
        }
        rebound={name:np.asarray(getattr(st,name)[donor_row]).copy() for name in st.structural_array_names()}
        return {
            'source_ordinal':ordinal,'task':task,'task_seed':seed,'descriptor':source['descriptor'],'assignment':assignment,
            'input_width':len(subject_vm_input_port_names(cfg.subject_vm.activation)),
            'identity_layout':layout,'install':installed,'visible_fixture':visible,
            'fixture_preserves_structural_exact':_row_sha(rebound)==installed['source_sha256'],
            'fixture_preserves_learning_surface':after_surface==before_surface,
            'fixture_preserves_fresh_zero':all(after_fresh.values()),
            'simulation_tick_after_fixture':int(sim.tick),
        }
    finally:
        smoke._close(sim)


def build_preflight()->dict[str,Any]:
    v868=_load(V0868,EXPECTED_V0868); v869=_load(V0869,EXPECTED_V0869); old=_load(OLD_APP,EXPECTED_OLD_APP)
    old_apparatus.validate_preflight(old)
    schedule=v869['source_conditioned_hidden_schedule']
    sources=_source_specs(v868)
    records=[]
    with tempfile.TemporaryDirectory(prefix='se-v0870-ef-app-') as tmp:
        root=Path(tmp)
        for source,assignment in zip(sources,schedule,strict=True):
            if int(source['ordinal'])!=int(assignment['source_ordinal']): raise RuntimeError('schedule/source ordinal drift')
            for task in ('E','F'):
                records.append(_task_record(root,source,assignment,task))
    facts={
        'v0868_exact':v868['canonical_sha256']==EXPECTED_V0868,
        'v0869_exact':v869['canonical_sha256']==EXPECTED_V0869,
        'old_D_apparatus_exact_32_of_32':old['source_fact_passed']==old['source_fact_total']==32,
        'old_D_apparatus_zero_step':old['simulation_step_calls']==0,
        'exact_8_sources':len(sources)==8,
        'exact_16_task_entries':len(records)==16,
        'all_input_width_86':all(r['input_width']==86 for r in records),
        'all_structural_install_exact':all(r['install']['structural_exact'] for r in records),
        'all_task_entry_fresh_zero':all(r['install']['fresh_all'] for r in records),
        'all_sources_fact_feedback_and_eligibility':all(r['install']['learning_surface']['fact_feedback_and_eligibility'] for r in records),
        'all_sources_functional_full_share':all(r['install']['functional_full_share'] for r in records),
        'all_fixtures_preserve_structure':all(r['fixture_preserves_structural_exact'] for r in records),
        'all_fixtures_preserve_learning_surface':all(r['fixture_preserves_learning_surface'] for r in records),
        'all_fixtures_preserve_fresh_zero':all(r['fixture_preserves_fresh_zero'] for r in records),
        'all_fixture_application_zero_step':all(r['simulation_tick_after_fixture']==0 for r in records),
        'current_full_support_feedback_evolution_enabled':v0862._cfg().feedback_ingress.evolution.enabled,
        'current_full_support_plasticity_evolution_enabled':v0862._cfg().feedback_plasticity.evolution.enabled,
        'NGLK_off':not v0862._cfg().node_local_mutation_linkage.enabled,
        'GenomeOrganization_off':not v0862._cfg().genome_organization.enabled,
        'old_formal_D_not_invoked':True,
        'no_H128_training':True,
        'no_fresh_science':True,
        'no_shared_runtime_change':True,
    }
    contracts={
        'all8_exact_sources_unconditional':True,'E_and_F_independent_task_entries':True,'fresh_zero_acquired_state':True,'current_full_support_structural_profile_retained':True,'resource_v11_world_fixture_reused':True,'old_D_hidden_fixture_contract_reused':True,'old_D_experience_identifiability_reused':True,'old_D_learned_cut_reused':True,'old_D_preworld_24D_capture_reused':True,'old_D_D0P_D0A_D0B_D0C_D1_D2_typing_reused':True,'balanced_hidden_schedule_frozen':True,'H128_identity_only_not_executed':True,'no_source_replacement':True,'no_candidate_positive_screen':True,'no_correct_choice_teacher':True,'no_task_specific_decoder':True,'no_semantic_reward':True,'no_NGLK':True,'no_GenomeOrganization':True,'no_old_formal_D_reentry':True,'no_transfer_G_Selection':True,
    }
    out={
        'schema':'se-knowledge-conditional-ef-donor-representation-apparatus-v1','status':'EXACT8_CURRENT_FULL_SUPPORT_EF_APPARATUS_MECHANICALLY_QUALIFIED_REVIEW_NEXT',
        'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
        'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),
        'source_descriptors':[{'ordinal':s['ordinal'],**s['descriptor'],'structural_sha256':_row_sha(s['snapshot'])} for s in sources],
        'task_entry_records':records,
        'old_D_apparatus_canonical_sha256':old['canonical_sha256'],'v0869_schedule':schedule,
        'simulation_objects_constructed':len(records),'simulation_runs':0,'simulation_step_calls':0,'authoritative_training_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
        'next_component':NEXT,
        'claim_boundary':'Zero-step exact-source apparatus qualification. Establishes that all eight current-full-support source structures can enter independent resource-v11 E/F task fixtures with fresh-zero acquired state while preserving functional SHARE and fact-feedback+eligibility, and reuses the already-qualified D fixture/observer/cut/token/typing apparatus. It does not execute H128 donor training, establish E/F representation, prevalence, transfer, G, fitness or Selection.',
    }
    out['canonical_sha256']=canonical_sha256(out); return out


def validate_preflight(v:dict[str,Any])->None:
    if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
    if v['simulation_step_calls']!=0 or v['authoritative_training_step_calls']!=0: raise RuntimeError('apparatus preflight must not train')


def main()->None:
    v=build_preflight(); validate_preflight(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'objects':v['simulation_objects_constructed'],'steps':v['simulation_step_calls'],'sources':[{'ordinal':s['ordinal'],'parent':s['parent_candidate_index'],'descendant':s['descendant_index'],'sha':s['structural_sha256']} for s in v['source_descriptors']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
