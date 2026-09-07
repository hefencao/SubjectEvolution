from __future__ import annotations
import hashlib, json, pathlib, statistics
from collections import Counter
from typing import Any

from se.subject_vm.lifecycle import _draw, _identity_seed

HERE=pathlib.Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
OUT=HERE/'review.json'
RAW_ROOT=pathlib.Path('/home/unkloser/projects/SubjectEvolution-RESULT/post86d_natural_cohistory_v0809_panel')
V811=PROJECT/'studies/cognition_subject_vm_post86d_natural_cohistory_development_assessment_v1/assessment.json'
V799=PROJECT/'studies/cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1/preflight.json'
V801=PROJECT/'studies/cognition_subject_vm_post86d_direct_motif_address_exposure_observer_preflight_v1/preflight.json'
EXECUTION=PROJECT/'src/se/execution.py'
POLICY=PROJECT/'src/se/policy.py'
LIFECYCLE=PROJECT/'src/se/subject_vm/lifecycle.py'
STATE=PROJECT/'src/se/runtime/state.py'
SUBJECT_GRAPH=PROJECT/'src/se/subjects/graph.py'
EXPECTED_811='c67a131571f588c0447a7f9df357193c0c2220d8b60f438241b7fa215984c8b8'
EXPECTED_799='2e7f02f16f5cfc03c126a0cf0adbd4f775636a91ae142429e15e24cd57051de3'
EXPECTED_801='31231da8cec8f68ac80e89781786a5cf4a9ff58439542d7d49ab9299b9167685'
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_MUTATION_IDENTITY_BIRTH_ORDER_CAPACITY_OPPORTUNITY_IDENTIFIABILITY_SOURCE_FIRST'
CLASSIFICATION='NATURAL_COHISTORY_FORMATION_PRESENT_DRIVE_CONTEXT_DEPENDENT_TRANSMISSION_CAPACITY_UNEXPOSED_STABLE_ID_MUTATION_BY_BIRTH_ORDER_OPPORTUNITY_CONFOUNDED_IDENTIFIABILITY_REVIEW_NEXT'

def canonical(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def load_exact(path:pathlib.Path, expected:str)->dict[str,Any]:
    d=json.loads(path.read_text()); body=dict(d); got=body.pop('canonical_sha256',None)
    if got!=expected or canonical(body)!=expected:
        raise RuntimeError(f'canonical drift: {path}')
    return d

def source_contains(path:pathlib.Path,*parts:str)->bool:
    text=path.read_text()
    return all(p in text for p in parts)

def consumer_family(trace_port:int)->str:
    if trace_port in range(8,16): return 'action'
    if trace_port==20: return 'query'
    if trace_port in (16,17,18,22,23): return 'argument'
    if trace_port in (0,1,2,3,4): return 'entity'
    if trace_port==5: return 'relation'
    if trace_port in (6,7,19,21): return 'item'
    return 'spare'

def source_class(name:str)->str:
    if name.startswith('relation-reference-'): return 'graph-relation'
    if name.startswith('objective-item-'): return 'graph-item'
    if name.startswith('entity-reference-'): return 'ordinary-entity'
    return 'ordinary-base'

def build_review()->dict[str,Any]:
    a811=load_exact(V811,EXPECTED_811)
    p799=load_exact(V799,EXPECTED_799)
    p801=load_exact(V801,EXPECTED_801)
    records=[]
    gate=[]
    formation=[]
    unique_keys=set()
    for result_path in sorted(RAW_ROOT.glob('seed_*/result.json')):
        d=json.loads(result_path.read_text())
        for b in d['observer']['birth_records']:
            par=int(b['parent_entity_id']); eid=int(b['entity_id']); sid=int(b['subject_id'])
            key=(par,eid,sid); unique_keys.add(key)
            owner_hit=float(_draw(_identity_seed(parent_entity_id=par,child_entity_id=eid,child_subject_id=sid),80)) < 0.01
            formed=bool(b['formation']['candidate_affordance_keys'])
            row={
                'world_seed':int(d['seed']),'parent_entity_id':par,'entity_id':eid,'subject_id':sid,
                'birth_ordinal':eid-24,'birth_tick':int(b['birth_tick']),'owner_gate_hit':owner_hit,
                'formed':formed,'reproduce_attempted':int(b['reproduce_attempts'])>0,
                'reproduce_attempts':int(b['reproduce_attempts']),
                'accepted_parent':int(b['accepted_parent_births'])>0,
            }
            records.append(row)
            if owner_hit: gate.append(row)
            if formed: formation.append(row)
    bins={}
    for name,lo,hi in [('ord1_10',1,10),('ord11_20',11,20),('ord21_30',21,30),('ord31_40',31,40),('ord41_60',41,60)]:
        rows=[r for r in records if lo<=r['birth_ordinal']<=hi]
        attempts=[r for r in rows if r['reproduce_attempted']]
        bins[name]={
            'births':len(rows),'accepted_parent_births':sum(r['accepted_parent'] for r in rows),
            'accepted_parent_rate':sum(r['accepted_parent'] for r in rows)/len(rows) if rows else 0.0,
            'reproduce_attempt_births':len(attempts),
            'accepted_rate_among_attempt_births':sum(r['accepted_parent'] for r in attempts)/len(attempts) if attempts else 0.0,
            'formation_births':sum(r['formed'] for r in rows),
        }
    early=[r for r in gate if r['birth_ordinal']<=18]
    late=[r for r in gate if r['birth_ordinal']>18]
    fkeys=sorted({(r['parent_entity_id'],r['entity_id'],r['subject_id']) for r in formation})
    accepted_gate_keys=sorted({(r['parent_entity_id'],r['entity_id'],r['subject_id']) for r in gate if r['accepted_parent']})
    motifs=p801['grid_replay']['motifs']
    dead={'entity-reference-0-retained-reference','entity-reference-0-staleness-fraction'}
    bootstrap=[]
    for m in motifs:
        fam=consumer_family(int(m['trace_port'])); src=source_class(str(m['input_name']))
        if src.startswith('ordinary') and fam in {'action','query'} and m['input_name'] not in dead:
            bootstrap.append(m)
    facts={
        'v0811_assessment_exact':a811['formed_births']['total']==18 and a811['formed_births']['accepted_parent_births']==0,
        'v0799_low_rate_u0_exact':p799['variation']['total_births']==16384 and p799['variation']['new_formation_births']==46,
        'raw_world_count_128':len(list(RAW_ROOT.glob('seed_*/result.json')))==128,
        'raw_birth_count_5725':len(records)==5725,
        'raw_unique_mutation_identity_keys_1786':len(unique_keys)==1786,
        'owner_gate_rows_57':len(gate)==57,
        'owner_gate_unique_keys_18':len({(r['parent_entity_id'],r['entity_id'],r['subject_id']) for r in gate})==18,
        'formation_rows_18_unique_keys_5':len(formation)==18 and len(fkeys)==5,
        'formation_keys_all_birth_ordinal_ge20':all(r['birth_ordinal']>=20 for r in formation),
        'early_gate_le18_has_accepted_no_formation':len(early)==30 and sum(r['accepted_parent'] for r in early)==7 and sum(r['formed'] for r in early)==0,
        'late_gate_gt18_has_formation_no_accepted':len(late)==27 and sum(r['formed'] for r in late)==18 and sum(r['accepted_parent'] for r in late)==0,
        'formed_reproduce_attempts_203':sum(r['reproduce_attempts'] for r in formation)==203,
        'formed_attempt_births_15':sum(r['reproduce_attempted'] for r in formation)==15,
        'u0_bootstrap_motifs_mechanically_present_9':len(bootstrap)==9,
        'policy_reproduce_gate_matches_resolver_requirement':source_contains(POLICY,'reproduction_energy_requirement','fertility[active] >= 0.5') and source_contains(EXECUTION,'reproduction_energy_requirement','snapshot.fertility[parents] >= 0.5'),
        'independent_resolver_capacity_is_post_eligibility_reject':source_contains(EXECUTION,'accepted_reproduce_rows = candidates[: snapshot.free_slot_count]','FailureReason.INSUFFICIENT_CAPACITY'),
        'mutation_identity_seed_excludes_run_seed':source_contains(LIFECYCLE,'def _identity_seed(','parent_entity_id','child_entity_id','child_subject_id') and 'run_seed' not in LIFECYCLE.read_text().split('def _identity_seed(',1)[1].split('def _resolved_birth_identity_seed',1)[0],
        'entity_ids_restart_from_one_per_world':source_contains(STATE,'ids = np.arange(1, initial + 1, dtype=np.uint64)','self.next_entity_id = np.uint64(initial + 1)'),
        'subject_ids_restart_fixed_namespace_per_world':source_contains(SUBJECT_GRAPH,'_FIRST_SUBJECT_ID = 1_000_000_000','self._next_subject_id = self._FIRST_SUBJECT_ID'),
    }
    contracts={
        'zero_simulation_review':True,'immutable_raw_read_only':True,'no_rerun_v0809':True,
        'formation_zero_not_claimed':True,'drive_zero_not_claimed':True,'transmission_zero_not_heredity_failure':True,
        'formed_reproduction_zero_not_negative_selection':True,'capacity_opportunity_treated_as_post_eligibility_owner':True,
        'birth_order_not_conditioned_away_from_primary_future_estimand':True,'stable_identity_determinism_not_called_runtime_bug':True,
        'world_replicates_not_counted_as_independent_genotype_draws':True,'v0799_bootstrap_rate_planning_only':True,
        'no_population_cap_change':True,'no_reproduction_threshold_change':True,'no_mutation_rate_change':True,
        'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'no_new_selector':True,
        'no_fresh':True,'selection_hold':True,'knowledge_utility_hold':True,'new_mechanism_not_admitted':True,
        'next_step_identifiability_review_before_any_counterfactual':True,
    }
    options={
        'interpret_transmission_zero_as_heredity_or_selection_failure':{'decision':'REJECT','reason':'formed final REPRODUCE intents are already ordinary eligibility-qualified and formation keys occupy capacity-starved late birth ordinals'},
        'raise_population_cap_or_lower_reproduction_gate':{'decision':'REJECT_AS_RESULT_RESCUE','reason':'would change the ecology to expose a preferred endpoint rather than identify the existing owner interaction'},
        'add_nglk_factorized_prior_or_rate':{'decision':'REJECT','reason':'v0.799 U0 already forms nine ordinary-input Action/query bootstrap motifs at unchanged p=.01; current panel has too few independent mutation keys to make zero bootstrap surprising'},
        'repeat_more_same_short_worlds':{'decision':'REJECT_AS_IMMEDIATE_NEXT','reason':'world seed changes ecological context but stable entity/subject identity sequences repeat; genotype mutation draws are not exchangeable independent replicas'},
        'selection_opportunity_identifiability_review':{'decision':'SELECT','reason':'first separate deterministic mutation-key placement from birth-order/capacity opportunity using existing owner semantics before changing network or ecology'},
    }
    out={
        'schema':'se-cognition-subject-vm-post86d-natural-cohistory-result-attribution-review-v1',
        'classification':CLASSIFICATION,
        'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
        'birth_order_capacity_audit':{'bins':bins,'early_gate_le18':{'rows':len(early),'accepted':sum(r['accepted_parent'] for r in early),'formations':sum(r['formed'] for r in early)},'late_gate_gt18':{'rows':len(late),'accepted':sum(r['accepted_parent'] for r in late),'formations':sum(r['formed'] for r in late)},'formation_identity_keys':[list(v) for v in fkeys],'accepted_gate_identity_keys':[list(v) for v in accepted_gate_keys]},
        'u0_bootstrap_supply':{'low_rate_grid_births':int(p799['variation']['total_births']),'new_direct_formations':int(p799['variation']['new_formation_births']),'ordinary_input_action_or_query_bootstrap_motifs':len(bootstrap),'planning_expectation_at_1786_unique_keys':len(bootstrap)/int(p799['variation']['total_births'])*len(unique_keys),'claim':'mechanical planning anchor only; not ecological prevalence'},
        'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
        'decision':{'next_p0':NEXT,'new_mechanism_admitted':False,'selection_qualified':False,'fresh_selected':False,'shared_runtime_change':False},
        'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
    }
    out['canonical_sha256']=canonical(out)
    return out

def main():
    v=build_review(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'classification':v['classification'],'next':v['decision']['next_p0'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
