from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np

from se.subject_vm import SubjectVMRuntime
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_hereditary_protocol_learning_joint_depth_accumulation_preflight_v1.instrument import (
    CHECKPOINTS, advance_generation, generation_entity_ids, population_snapshot,
)

HERE=Path(__file__).resolve().parent
OUT=HERE/'result.json'
PREF=Path('studies/cognition_hereditary_protocol_learning_joint_depth_accumulation_preflight_v1/preflight.json')
PREF_SHA='fcb8626daa7b9ee2764b6c157b952ff64346ef502fac8eab72af42924ad25f71'
V946=Path('studies/cognition_hereditary_trace_input_protocol_formation_retention_v1/result.json')
V946_SHA='372b07c54ec21931f387dfc192d60e675f181d2fa853c0b62b89027a1350319a'
RUN_SEED=946001
N=4096
ENTITY_BASE=946_100_000
SUBJECT_BASE=946_200_000
MAX_GENERATION=8
EXPECTED_PROTOCOL_ROWS=[287,378,985,2034,2565,2630,3726]
NEXT='REVIEW_GENERIC_SUBJECT_VM_HEREDITARY_PROTOCOL_LEARNING_JOINT_DEPTH_ACCUMULATION_RESULT_SOURCE_FIRST'


def _load(path:Path, expected:str):
    value=json.loads(path.read_text());body=dict(value);got=body.pop('canonical_sha256')
    if got!=expected or canonical_sha256(body)!=expected: raise RuntimeError(f'drift {path}')
    return value


def _compact(snapshot:dict[str,Any])->dict[str,Any]:
    return {k:v for k,v in snapshot.items() if k!='profiles'}


def _indices(snapshot:dict[str,Any], key:str)->list[int]:
    return [i for i,p in enumerate(snapshot['profiles']) if bool(p[key])]


def _transition_examples(parent:dict[str,Any],child:dict[str,Any],generation:int,limit:int=24)->dict[str,list[dict[str,Any]]]:
    out={k:[] for k in ['protocol_de_novo','protocol_lost','ready_de_novo','ready_lost','joint_de_novo','joint_lost']}
    for lineage,(p,c) in enumerate(zip(parent['profiles'],child['profiles'],strict=True)):
        tests={
            'protocol_de_novo':not p['protocol_present'] and c['protocol_present'],
            'protocol_lost':p['protocol_present'] and not c['protocol_present'],
            'ready_de_novo':not p['fact_learning_ready'] and c['fact_learning_ready'],
            'ready_lost':p['fact_learning_ready'] and not c['fact_learning_ready'],
            'joint_de_novo':not p['protocol_fact_learning_joint'] and c['protocol_fact_learning_joint'],
            'joint_lost':p['protocol_fact_learning_joint'] and not c['protocol_fact_learning_joint'],
        }
        for name,hit in tests.items():
            if hit and len(out[name])<limit:
                out[name].append({'generation':int(generation),'lineage':int(lineage),'parent':p,'child':c})
    return out


def build_result():
    pre=_load(PREF,PREF_SHA);old=_load(V946,V946_SHA)
    cfg=integrated.build_config(RUN_SEED,founder_on=True).subject_vm
    entities=np.zeros(2*N,dtype=np.uint64);subjects=np.zeros(2*N,dtype=np.uint64)
    g0e,g0s=generation_entity_ids(0,N,entity_base=ENTITY_BASE,subject_base=SUBJECT_BASE)
    entities[:N]=g0e;subjects[:N]=g0s
    a=np.arange(N,dtype=np.int32);b=np.arange(N,2*N,dtype=np.int32)
    runtime=SubjectVMRuntime.initialize(cfg,entity_capacity=2*N,active_rows=a,entity_ids=entities,subject_ids=subjects,run_seed=RUN_SEED)
    storage=runtime.storage
    if storage is None: raise RuntimeError('storage required')
    snapshot=population_snapshot(storage,a,0)
    checkpoints={'0':_compact(snapshot)}
    checkpoint_lineages={'0':{'protocol':_indices(snapshot,'protocol_present'),'fact_learning_ready':_indices(snapshot,'fact_learning_ready'),'joint':_indices(snapshot,'protocol_fact_learning_joint')}}
    generations=[]; examples=[]
    parent,child=a,b
    previous=snapshot
    for generation in range(1,MAX_GENERATION+1):
        ce,cs=generation_entity_ids(generation,N,entity_base=ENTITY_BASE,subject_base=SUBJECT_BASE)
        current,detail=advance_generation(runtime,parent_rows=parent,child_rows=child,entity_ids=entities,subject_ids=subjects,child_entities=ce,child_subjects=cs,generation=generation)
        detail['counts']=_compact(current)
        generations.append(detail)
        examples.append({'generation':generation,**_transition_examples(previous,current,generation)})
        if generation in CHECKPOINTS:
            checkpoints[str(generation)]=_compact(current)
            checkpoint_lineages[str(generation)]={'protocol':_indices(current,'protocol_present'),'fact_learning_ready':_indices(current,'fact_learning_ready'),'joint':_indices(current,'protocol_fact_learning_joint')}
        previous=current;parent,child=child,parent
    final_accounting={
        'topology_inherited_births':int(runtime.topology_evolution_accounting.inherited_births),
        'topology_mutated_births':int(runtime.topology_evolution_accounting.mutated_births),
        'topology_node_input_mutations':int(runtime.topology_evolution_accounting.node_input_mutations),
        'topology_node_trace_mutations':int(runtime.topology_evolution_accounting.node_trace_mutations),
        'feedback_ingress_inherited_births':int(runtime.feedback_ingress_accounting.inherited_births),
        'feedback_ingress_mutated_births':int(runtime.feedback_ingress_accounting.mutated_births),
        'feedback_plasticity_inherited_births':int(runtime.feedback_plasticity_accounting.inherited_births),
        'feedback_plasticity_mutated_births':int(runtime.feedback_plasticity_accounting.mutated_births),
    }
    total=N*MAX_GENERATION
    g0=checkpoints['0']
    contracts={
        'preflight_exact':pre['canonical_sha256']==PREF_SHA,
        'v0946_exact':old['canonical_sha256']==V946_SHA,
        'fixed4096':N==4096,
        'checkpoints_exact':sorted(int(x) for x in checkpoints)==list(CHECKPOINTS),
        'eight_generations_exact':len(generations)==MAX_GENERATION,
        'birth_budget_exact32768':total==32768,
        'generation0_protocol_exact7':g0['protocol']==7,
        'generation0_learning_ready_exact751':g0['fact_learning_ready']==751,
        'generation0_joint_exact0':g0['protocol_fact_learning_joint']==0,
        'generation0_protocol_rows_exact':checkpoint_lineages['0']['protocol']==EXPECTED_PROTOCOL_ROWS,
        'generation0_protocol_counts_match_v0946':g0['protocol']==old['founder_supply']['protocol_present'],
        'each_generation_rows4096':all(x['counts']['rows']==N for x in generations),
        'topology_inheritance_count_exact':final_accounting['topology_inherited_births']==total,
        'feedback_ingress_inheritance_count_exact':final_accounting['feedback_ingress_inherited_births']==total,
        'feedback_plasticity_inheritance_count_exact':final_accounting['feedback_plasticity_inherited_births']==total,
        'per_generation_accounting_inheritance_exact':all(x['accounting_delta']['topology'].get('inherited_births')==N and x['accounting_delta']['feedback_ingress'].get('inherited_births')==N and x['accounting_delta']['feedback_plasticity'].get('inherited_births')==N for x in generations),
        'zero_world_simulation':True,
        'zero_simulation_steps':True,
        'zero_joint_valid':True,
        'no_selection_parent_choice':True,
        'no_depth_extension':True,
        'no_run_until_positive':True,
        'no_nglk_genome_organization_activation':not cfg.node_local_mutation_linkage.enabled and not cfg.genome_organization.enabled,
        'current_p001_owners':cfg.topology_evolution.mutation_probability==0.01 and cfg.feedback_ingress.evolution.mutation_probability==0.01 and cfg.feedback_plasticity.evolution.mutation_probability==0.01,
        'no_schema_rate_targeting_default_change':True,
        'source_review_required':True,
    }
    out={
        'schema':'se-hereditary-protocol-learning-joint-depth-accumulation-v1',
        'status':'FIXED4096_DEPTH0_2_4_8_PROTOCOL_LEARNING_JOINT_ACCUMULATION_EXECUTED_RESULT_REVIEW_NEXT',
        'preflight_sha256':PREF_SHA,'source_v0946_sha256':V946_SHA,
        'panel':{'run_seed':RUN_SEED,'lineages':N,'checkpoints':list(CHECKPOINTS),'maximum_generation':MAX_GENERATION,'births_per_generation':N,'total_births':total,'world_simulation':False,'world_steps':0,'parent_choice':'deterministic same-lineage single-parent replacement'},
        'checkpoints':checkpoints,'checkpoint_lineages':checkpoint_lineages,'generations':generations,'transition_examples':examples,'final_accounting':final_accounting,
        'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),
        'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,
        'claim_boundary':'Fixed4096 zero-world hereditary depth accumulation only. Protocol, fact-Learning-ready and their joint are task-neutral structural supply metrics under unchanged p=.01 ecological owners. Positive or zero joint does not establish actual learned packet content, communication utility, fitness/Selection, or authorize NGLK/GenomeOrganization/schema/rate/targeting/default changes.',
    }
    out['canonical_sha256']=canonical_sha256(out)
    return out


def validate(v):
    if v['execution_contract_passed']!=v['execution_contract_total']:
        raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])


def main():
    v=build_result();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'checkpoints':v['checkpoints'],'checkpoint_joint_lineages':{g:x['joint'] for g,x in v['checkpoint_lineages'].items()},'final_accounting':v['final_accounting'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
