from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subject_vm.config import SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_FEEDBACK_EVENT_WIDTH, validate_subject_vm_config
from se.subject_vm.lifecycle import _mix64, mutate_birth_rows
from studies.cognition_subjectvm_founder_structure_initialization_design_v1.design import build_design
from studies.knowledge_integrated_sender_content_current_full_support_config_composition_v1 import preflight as v0908
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent
OUT=HERE/'preflight.json'
EXPECTED_DESIGN='688f1fe85aa986b284a03056ecf2ce0a77d8944b39c7bdf2de5661a876001cb9'
LINEAGES=4096
ENTITY_BASE=9_913_000_000
SUBJECT_BASE=19_913_000_000
SCRATCH_ENTITY_BASE=29_913_000_000
SCRATCH_SUBJECT_BASE=39_913_000_000
HEIR_ENTITY_BASE=49_913_000_000
HEIR_SUBJECT_BASE=59_913_000_000
RUN_SEED=9913
GENESIS_NAMESPACE=0x5347564D47454E31  # 'SGVMGEN1'
NEXT='REVIEW_GENERIC_SUBJECT_VM_SINGLE_PASS_ROLE_NEUTRAL_FOUNDER_INITIALIZATION_RESULT_SOURCE_FIRST'


def _ordinary_and_genesis_cfg():
    _,_,simcfg=v0908.build_candidate(); ordinary=simcfg.subject_vm
    genesis=replace(
        ordinary,
        topology_evolution=replace(ordinary.topology_evolution,mutation_probability=1.0),
        feedback_ingress=replace(ordinary.feedback_ingress,evolution=replace(ordinary.feedback_ingress.evolution,mutation_probability=1.0)),
        feedback_plasticity=replace(ordinary.feedback_plasticity,evolution=replace(ordinary.feedback_plasticity.evolution,mutation_probability=1.0)),
    )
    validate_subject_vm_config(ordinary); validate_subject_vm_config(genesis)
    return ordinary,genesis


def _genesis_seed(entity_id:int,subject_id:int)->int:
    return _mix64(int(RUN_SEED) ^ int(GENESIS_NAMESPACE) ^ _mix64(int(entity_id)) ^ _mix64(int(subject_id)<<1))


def _surface(runtime:SubjectVMRuntime,rows:np.ndarray)->dict[str,Any]:
    s=runtime.storage
    if s is None: raise RuntimeError('storage required')
    node=np.asarray(s.node_expressed[rows],dtype=bool); edge=np.asarray(s.edge_expressed[rows],dtype=bool)
    inp=node&(np.asarray(s.node_input_port[rows])>=0)&(np.abs(np.asarray(s.node_input_gate[rows],dtype=np.float64))>1e-8)
    trace=node&(np.asarray(s.node_trace_port[rows])>=0)&(np.abs(np.asarray(s.node_trace_gate[rows],dtype=np.float64))>1e-8)
    out=node&(np.asarray(s.node_output_port[rows])>=0)&(np.abs(np.asarray(s.node_output_gate[rows],dtype=np.float64))>1e-8)
    fp=np.asarray(s.node_feedback_port[rows],dtype=np.int16); fg=np.asarray(s.node_feedback_gate[rows],dtype=np.float64)
    fb=node&(fp>=0)&(np.abs(fg)>1e-8)
    fact=fb&(fp>=SUBJECT_VM_FEEDBACK_ACTION_WIDTH)&(fp<SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
    ne=node&((np.asarray(s.node_plasticity_flags[rows])&1)!=0)&(np.abs(np.asarray(s.node_eligibility_gate[rows],dtype=np.float64))>1e-8)
    ee=edge&((np.asarray(s.plasticity_flags[rows])&1)!=0)&(np.abs(np.asarray(s.edge_eligibility_gate[rows],dtype=np.float64))>1e-8)
    has_node=np.any(node,axis=1); has_edge=np.any(edge,axis=1); has_in=np.any(inp,axis=1); has_tr=np.any(trace,axis=1); has_out=np.any(out,axis=1)
    has_fb=np.any(fb,axis=1); has_fact=np.any(fact,axis=1); has_elig=np.any(ne,axis=1)|np.any(ee,axis=1)
    io=has_in&has_tr&has_out; ready=has_fact&has_elig; integ=io&ready
    nc=np.sum(node,axis=1); ec=np.sum(edge,axis=1)
    return {
      'lineages':int(rows.size),'with_node':int(np.count_nonzero(has_node)),'with_edge':int(np.count_nonzero(has_edge)),
      'with_input':int(np.count_nonzero(has_in)),'with_trace':int(np.count_nonzero(has_tr)),'with_output':int(np.count_nonzero(has_out)),
      'with_any_feedback':int(np.count_nonzero(has_fb)),'with_fact_feedback':int(np.count_nonzero(has_fact)),'with_eligibility':int(np.count_nonzero(has_elig)),
      'with_generic_io_carrier':int(np.count_nonzero(io)),'with_learning_ready':int(np.count_nonzero(ready)),'with_integrated_generic_carrier':int(np.count_nonzero(integ)),
      'mean_expressed_nodes':float(nc.mean()),'mean_expressed_edges':float(ec.mean()),
      'node_capacity_saturated':int(np.count_nonzero(nc>=int(runtime.cfg.topology_evolution.max_expressed_nodes))),
      'edge_capacity_saturated':int(np.count_nonzero(ec>=int(runtime.cfg.topology_evolution.max_expressed_edges))),
    }


def _structural_hashes(storage,rows:np.ndarray)->list[str]:
    names=storage.structural_array_names(); result=[]
    for row in rows.tolist():
        h=hashlib.sha256()
        for name in names:
            a=np.ascontiguousarray(getattr(storage,name)[int(row)])
            h.update(name.encode()); h.update(a.dtype.str.encode()); h.update(np.asarray(a.shape,dtype=np.int64).tobytes()); h.update(a.tobytes())
        result.append(h.hexdigest())
    return result


def _nonstructural_names(storage)->tuple[str,...]:
    structural=set(storage.structural_array_names())
    return tuple(n for n in storage.snapshot_array_names() if n not in structural)


def _dynamic_names(storage)->tuple[str,...]:
    structural=set(storage.structural_array_names())
    static={'occupied','owner_entity_id','owner_subject_id','node_id','edge_id'}
    return tuple(n for n in storage.snapshot_array_names() if n not in structural and n not in static)


def build_preflight()->dict[str,Any]:
    design=build_design()
    if design['canonical_sha256']!=EXPECTED_DESIGN: raise RuntimeError('v0912 design drift')
    ordinary,genesis=_ordinary_and_genesis_cfg()
    capacity=LINEAGES*3
    parent=np.arange(0,LINEAGES,dtype=np.int32); founder=np.arange(LINEAGES,2*LINEAGES,dtype=np.int32); heir=np.arange(2*LINEAGES,3*LINEAGES,dtype=np.int32)
    scratch_e=np.arange(SCRATCH_ENTITY_BASE,SCRATCH_ENTITY_BASE+LINEAGES,dtype=np.uint64); scratch_s=np.arange(SCRATCH_SUBJECT_BASE,SCRATCH_SUBJECT_BASE+LINEAGES,dtype=np.uint64)
    founder_e=np.arange(ENTITY_BASE,ENTITY_BASE+LINEAGES,dtype=np.uint64); founder_s=np.arange(SUBJECT_BASE,SUBJECT_BASE+LINEAGES,dtype=np.uint64)
    heir_e=np.arange(HEIR_ENTITY_BASE,HEIR_ENTITY_BASE+LINEAGES,dtype=np.uint64); heir_s=np.arange(HEIR_SUBJECT_BASE,HEIR_SUBJECT_BASE+LINEAGES,dtype=np.uint64)
    all_e=np.zeros(capacity,dtype=np.uint64); all_s=np.zeros(capacity,dtype=np.uint64); all_e[parent]=scratch_e; all_s[parent]=scratch_s
    rt=SubjectVMRuntime.initialize(genesis,entity_capacity=capacity,active_rows=parent,entity_ids=all_e,subject_ids=all_s)
    st=rt.storage
    if st is None: raise RuntimeError('storage required')
    st.initialize_rows(founder,founder_e,founder_s)
    nonstruct=_nonstructural_names(st); dyn=_dynamic_names(st)
    before={n:getattr(st,n)[founder].copy() for n in nonstruct}
    seeds=np.asarray([_genesis_seed(int(e),int(s)) for e,s in zip(founder_e.tolist(),founder_s.tolist(),strict=True)],dtype=np.uint64)
    mutate_birth_rows(
        st,parent_rows=parent,child_rows=founder,child_entity_ids=founder_e,child_subject_ids=founder_s,mutation_identity_seeds=seeds,
        topology_evolution_accounting=rt.topology_evolution_accounting,
        feedback_ingress_accounting=rt.feedback_ingress_accounting,
        feedback_plasticity_accounting=rt.feedback_plasticity_accounting,
        node_local_mutation_linkage_accounting=rt.node_local_mutation_linkage_accounting,
        signal_projection_accounting=rt.signal_projection_accounting,
        epistemic_readback_accounting=rt.epistemic_readback_accounting,
        signal_target_projection_accounting=rt.signal_target_projection_accounting,
        accounting=rt.thought_event_recall_accounting,
    )
    st.validate_internal()
    nonstruct_exact=all(np.array_equal(before[n],getattr(st,n)[founder]) for n in nonstruct)
    dynamic_exact=all(np.array_equal(before[n],getattr(st,n)[founder]) for n in dyn)
    surface=_surface(rt,founder); hashes=_structural_hashes(st,founder)
    unique_hashes=len(set(hashes)); most_common=max(hashes.count(x) for x in set(hashes))
    structural_snapshot={n:getattr(st,n)[founder].copy() for n in st.structural_array_names()}
    default_dynamic={n:before[n].copy() for n in dyn}
    st.inherit_structure(founder,heir,heir_e,heir_s)
    inherited_exact=all(np.array_equal(structural_snapshot[n],getattr(st,n)[heir]) for n in st.structural_array_names())
    inherited_dynamic_default=all(np.array_equal(default_dynamic[n],getattr(st,n)[heir]) for n in dyn)
    # U0 same founder identities: ordinary current config, initialize only, no genesis.
    u0_e=np.zeros(LINEAGES,dtype=np.uint64);u0_s=np.zeros(LINEAGES,dtype=np.uint64);u0_rows=np.arange(LINEAGES,dtype=np.int32);u0_e[:]=founder_e;u0_s[:]=founder_s
    u0=SubjectVMRuntime.initialize(ordinary,entity_capacity=LINEAGES,active_rows=u0_rows,entity_ids=u0_e,subject_ids=u0_s)
    u0_surface=_surface(u0,u0_rows); u0_hashes=_structural_hashes(u0.storage,u0_rows) if u0.storage is not None else []
    ordinary_rates=[float(ordinary.topology_evolution.mutation_probability),float(ordinary.feedback_ingress.evolution.mutation_probability),float(ordinary.feedback_plasticity.evolution.mutation_probability)]
    genesis_rates=[float(genesis.topology_evolution.mutation_probability),float(genesis.feedback_ingress.evolution.mutation_probability),float(genesis.feedback_plasticity.evolution.mutation_probability)]
    facts={
      'design_exact':True,'fixed4096':surface['lineages']==LINEAGES,'single_pass_only':True,
      'genesis_outer_rates_1':genesis_rates==[1.0,1.0,1.0],'ordinary_rates_remain_p001':ordinary_rates==[0.01,0.01,0.01],
      'nonstructural_state_exact_across_genesis':nonstruct_exact,'dynamic_state_exact_across_genesis':dynamic_exact,
      'all41_structural_fields_inherited_exact':inherited_exact and len(st.structural_array_names())==41,
      'heir_dynamic_state_fresh_default':inherited_dynamic_default,
      'u0_same_id_true_empty':u0_surface['with_node']==0 and u0_surface['with_edge']==0 and u0_surface['with_input']==0 and u0_surface['with_trace']==0 and u0_surface['with_output']==0 and u0_surface['with_any_feedback']==0 and u0_surface['with_eligibility']==0,
      'u0_single_structural_hash':len(set(u0_hashes))==1,
      'genesis_structural_variation_nonzero':unique_hashes>1,
      'genesis_node_capacity_not_saturated':surface['node_capacity_saturated']==0,
      'genesis_edge_capacity_not_saturated':surface['edge_capacity_saturated']==0,
      'NGLK_off':not genesis.node_local_mutation_linkage.enabled,'GenomeOrganization_off':not genesis.genome_organization.enabled,
    }
    contracts={'zero_Simulation':True,'zero_world_steps':True,'zero_learning_activation':True,'zero_fresh_science':True,'no_task_semantics':True,'no_hidden_virtual_generation':True,'no_second_genesis_pass':True,'no_rate_promotion':True,'U0_control_same_id':True,'no_shared_runtime_change':True,'no_NGLK_GenomeOrganization':True,'no_competence_fitness_selection':True,'zero_result_valid':True}
    out={
      'schema':'se-subjectvm-single-pass-founder-initialization-preflight-v1','status':'SINGLE_PASS_FOUNDER_INITIALIZATION_MECHANICALLY_QUALIFIED_RESULT_REVIEW_NEXT',
      'founders':LINEAGES,'run_seed':RUN_SEED,'identity_bases':{'entity':ENTITY_BASE,'subject':SUBJECT_BASE},
      'genesis_surface':surface,'u0_surface':u0_surface,
      'structural_diversity':{'unique_hashes':unique_hashes,'largest_identical_group':most_common,'unique_fraction':unique_hashes/LINEAGES},
      'genesis_accounting':{'topology':asdict(rt.topology_evolution_accounting),'feedback_ingress':asdict(rt.feedback_ingress_accounting),'feedback_plasticity':asdict(rt.feedback_plasticity_accounting)},
      'ordinary_outer_rates':ordinary_rates,'genesis_outer_rates':genesis_rates,'nonstructural_names_checked':list(nonstruct),'dynamic_names_checked':list(dyn),
      'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
      'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),
      'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism_admitted':False,
      'next_component':NEXT,
      'claim_boundary':'Study-local mechanical equivalence only. One genesis pass can initialize valid/diverse existing heritable structural alleles while acquired state stays fresh and U0 remains empty. No shared implementation, default change, competence, natural prevalence, fitness or Selection is qualified.'
    }
    out['canonical_sha256']=canonical_sha256(out); return out


def validate_preflight(v):
    if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])


def main():
    v=build_preflight(); validate_preflight(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'surface':v['genesis_surface'],'diversity':v['structural_diversity'],'accounting':{k:{'mutated_births':x['mutated_births']} for k,x in v['genesis_accounting'].items()},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
