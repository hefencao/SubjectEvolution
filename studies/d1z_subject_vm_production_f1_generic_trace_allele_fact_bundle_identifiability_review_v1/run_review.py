"""Frozen-180xxx trace allele / fact-bundle identifiability review.

Uses only already-consumed standing identities, verifies the v0.460 formal digest,
and reads historical frozen SG-47 scale/results only as a descriptive ecological
opportunity anchor.  No fresh supply, world, fitness, or Selection is executed.
"""
from __future__ import annotations
from collections import Counter
import hashlib, importlib.util, json, statistics
from math import comb
from pathlib import Path
from typing import Any
import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
OWNER=ROOT/'studies/d1z_subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1/contract.py'
RAW=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1/result.json')
SG47_TARGET=ROOT/'protocols/targets/subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1.json'
SG47_RECORDS=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_thought_attribution_catalytic_selection_bridge_sg47_formal/records')
OUT=HERE/'review.json'
_spec=importlib.util.spec_from_file_location('v0459_owner',OWNER)
if _spec is None or _spec.loader is None: raise RuntimeError('cannot load v0.459 owner')
C=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(C)
from se.subject_vm import SubjectVMRuntime
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters,_subject_vm_config

def canonical_sha256(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def _p0(n:int,a:int,b:int)->float: return float(comb(n-a,b)/comb(n,b)) if b<=n-a else 0.0

def _bits(rec:dict[str,Any])->dict[str,bool]:
    return {'query':bool(rec['query_production_affordance']),'reader':bool(rec['match_reader_node_indices']),'locus':bool(rec['relation_conditionable_node_loci'] or rec['relation_conditionable_edge_loci']),'fact':bool(rec['fact_causal_modulation_potential']),'future':bool(rec['future_policy_reachable_node_loci'] or rec['future_policy_reachable_edge_loci']),'downstream':bool(rec['v1_downstream_static_preconditioned_positive']),'joint':bool(rec['static_preconditioned_positive_v2'])}
def _key(b:dict[str,bool])->str: return ''.join({'reader':'R','locus':'L','fact':'F','future':'U'}[k] if b[k] else '-' for k in ('reader','locus','fact','future'))

def _record(st:Any,row:int,source:int,ordinal:int,generation:int)->dict[str,Any]:
    rec=C.classifier(st,int(row)); b=_bits(rec)
    ports=np.asarray(st.node_trace_port[int(row)],dtype=np.int32); gates=np.asarray(st.node_trace_gate[int(row)],dtype=np.float32)
    active=np.flatnonzero((ports>=0)&(gates!=0.0)).astype(np.int32)
    return {'source':source,'ordinal':ordinal,'generation':generation,'axes':b,'axis_key':_key(b),
      'active_trace_ports':[int(ports[n]) for n in active.tolist()],
      'query_writer_nodes':[int(x) for x in rec['query_writer_node_indices']],
      'driven_query_writer_nodes':[int(x) for x in rec['structurally_driven_query_writer_node_indices']]}

def _replay()->tuple[dict[tuple[int,int],list[dict[str,Any]]],dict[str,Any]]:
    raw=json.loads(RAW.read_text()); formal={int(x['source']):str(x['donor_identity_structure_classifier_digest']) for x in raw['sources']}
    histories={}; exact={}
    for sv in C.SOURCES:
        source=int(sv); cfg=C.standing_config(); entity,body,donors,_=C.physical_founder_identities(); n=int(C.DONORS_PER_SOURCE)
        parent=np.arange(n,dtype=np.int32); child=np.arange(n,2*n,dtype=np.int32)
        eid=np.zeros(2*n,np.uint64); sid=np.zeros(2*n,np.uint64); eid[parent]=entity[donors];sid[parent]=body[donors]
        rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=parent,entity_ids=eid,subject_ids=sid)
        C.prime_role_free_mixing_standing_variation(rt,parent,seed=source); st=rt.storage; assert st is not None
        for ordinal,row in enumerate(parent.tolist()): histories[(source,ordinal)]=[_record(st,row,source,ordinal,0)]
        digest=[]
        for g in range(1,4):
            ce,cs=C.child_identities(source,g,n);eid[child]=ce;sid[child]=cs;rt.inherit_births(parent,child,eid,sid);st=rt.storage; assert st is not None
            for ordinal,row in enumerate(child.tolist()):
                rec=C.classifier(st,row); b=_bits(rec); structural=C.structural_hash(st,row)
                digest.append((g,ordinal,int(ce[ordinal]),int(cs[ordinal]),structural,b['query'],b['downstream'],b['joint']))
                histories[(source,ordinal)].append(_record(st,row,source,ordinal,g))
            rt.release_deaths(parent,eid,sid);eid[parent]=0;sid[parent]=0;parent,child=child,parent
        got=C.canonical_sha256(digest); exact[str(source)]={'formal':formal[source],'replay':got,'exact':got==formal[source]}
    if not all(x['exact'] for x in exact.values()): raise RuntimeError('180xxx replay drift')
    return histories,exact

def _historical_sg47_birth_anchor()->dict[str,Any]:
    target=json.loads(SG47_TARGET.read_text()); scale=target['scale']
    totals=[]
    for seed in target['formal_seeds']:
        p=SG47_RECORDS/f'{int(seed)}__identity.json'
        d=json.loads(p.read_text()); ca=d['cohort_accounting']
        totals.append(int(ca['intact']['births'])+int(ca['write-cut']['births']))
    return {'founders_per_world':int(scale['founders']),'cycles':int(scale['cycles']),'source_count':len(target['formal_seeds']),
      'identity_world_total_births':totals,'births_range':[min(totals),max(totals)],'births_median':float(statistics.median(totals)),
      'historical_only_not_current_supply_proof':True}

def build()->dict[str,Any]:
    histories,exact=_replay(); generations={}; port_counts={}
    for g in range(4):
        rows=[h[g] for h in histories.values()]; pc=Counter(p for x in rows for p in x['active_trace_ports'])
        port_counts[str(g)]={str(i):int(pc[i]) for i in range(24)}
        generations[str(g)]={'query':sum(x['axes']['query'] for x in rows),'downstream':sum(x['axes']['downstream'] for x in rows),'joint':sum(x['axes']['joint'] for x in rows),'active_trace_bindings':sum(len(x['active_trace_ports']) for x in rows),'port20_active_bindings':int(pc[20])}
    final_pc={int(k):int(v) for k,v in port_counts['3'].items()}; vals=list(final_pc.values()); total=sum(vals)
    qtrans=Counter(); dtrans=Counter(); ever=Counter(); final_down_hist=[]; final_q_rlu=[]
    for ident,h in histories.items():
        formal=h[1:]; qgs=[x['generation'] for x in formal if x['axes']['query']]; dgs=[x['generation'] for x in formal if x['axes']['downstream']]
        ever[(bool(qgs),bool(dgs))]+=1
        for a,b in zip(h[:-1],h[1:]):
            qtrans[f"g{a['generation']}->{b['generation']}:{int(a['axes']['query'])}->{int(b['axes']['query'])}"]+=1
            dtrans[f"g{a['generation']}->{b['generation']}:{int(a['axes']['downstream'])}->{int(b['axes']['downstream'])}"]+=1
        if h[-1]['axes']['downstream']:
            final_down_hist.append({'source':ident[0],'ordinal':ident[1],'history':[{'generation':x['generation'],'query':x['axes']['query'],'downstream':x['axes']['downstream'],'axis_key':x['axis_key'],'query_writer_nodes':x['query_writer_nodes']} for x in h]})
        if h[-1]['axes']['query'] and h[-1]['axis_key']=='RL-U':
            final_q_rlu.append({'source':ident[0],'ordinal':ident[1],'history':[{'generation':x['generation'],'query':x['axes']['query'],'downstream':x['axes']['downstream'],'axis_key':x['axis_key'],'query_writer_nodes':x['query_writer_nodes']} for x in h]})
    n=len(histories); ever_q=sum(v for (q,d),v in ever.items() if q); ever_d=sum(v for (q,d),v in ever.items() if d); ever_both=ever[(True,True)]
    standing=C.standing_config(); eco=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile='ecological')
    width=int(standing.trace.token_width); nodes=8
    def rates(cfg:Any)->dict[str,float]:
        top=cfg.topology_evolution; owner=float(top.mutation_probability); field=float(top.node_trace_probability)
        return {'topology_owner_probability':owner,'node_trace_field_probability':field,
          'specific_coordinate_creation_per_birth':owner*field/(width+1),
          'existing_specific_coordinate_same_node_overwrite_per_birth':owner*field*(1/nodes)*(width/(width+1))}
    sg47=_historical_sg47_birth_anchor(); eco_rate=rates(eco)['specific_coordinate_creation_per_birth']
    historical_global=[float(x)*eco_rate for x in sg47['identity_world_total_births']]
    # Descriptive proportional-background calculation only; no lineage-exchangeability claim.
    downstream_fraction=9/2048
    proportional_8world=float(sum(sg47['identity_world_total_births'])*downstream_fraction*eco_rate)
    return {'schema':'se-subject-vm-production-f1-generic-trace-allele-fact-bundle-identifiability-review-v1','simulation_runs':0,'simulation_step_calls':0,'fresh_supply_runs':0,
      'formal_180xxx_digest_exact':exact,'generation_counts':generations,'trace_port_counts':port_counts,
      'final_trace_coordinate_summary':{'trace_width':width,'active_bindings':total,'per_coordinate_mean':float(total/width),'minimum':min(vals),'maximum':max(vals),'port20_count':final_pc[20],'port20_descending_rank':1+sum(v>final_pc[20] for v in vals),'port20_anomalous_absence_supported':False},
      'cross_generation':{'ever_query_lineages':ever_q,'ever_downstream_lineages':ever_d,'ever_query_and_downstream_lineages':ever_both,'neither':ever[(False,False)],'query_only':ever[(True,False)],'downstream_only':ever[(False,True)],
        'fixed_marginal_expected_ever_overlap':float(ever_q*ever_d/n),'fixed_marginal_p_zero_ever_overlap':_p0(n,ever_q,ever_d),'query_transitions':dict(sorted(qtrans.items())),'downstream_transitions':dict(sorted(dtrans.items())),
        'overwrite_explains_zero_joint':False,'final_downstream_histories':final_down_hist,'final_query_RLU_histories':final_q_rlu},
      'mutation_timescale':{'standing':rates(standing),'ecological':rates(eco),'role_neutral_coordinate_choices':width+1,'expressed_node_count':nodes,
        'interpretation':'standing creates coordinate alleles cheaply; ecological inheritance overwhelmingly preserves existing coordinate alleles and only rarely creates one specified coordinate on a birth.'},
      'historical_selection_opportunity_anchor':{**sg47,'specific_coordinate_creation_expectation_per_identity_world':historical_global,'specific_coordinate_creation_expectation_range':[min(historical_global),max(historical_global)],'specific_coordinate_creation_expectation_median':float(statistics.median(historical_global)),
        'observed_production_standing_downstream_fraction':downstream_fraction,'proportional_background_expected_port20_mutations_across_8_historical_identity_world_birth_totals':proportional_8world,
        'proportional_background_assumption_is_descriptive_only':True},
      'gate_review':{'old_literal_rule_standing_entry_joint_required':False,'replacement_identifiability_rule':'Before interpreting a Selection fitness estimand, selectable joint structural supply must be qualified either at entry or through a separately preregistered ordinary-ecological supply path within the target opportunity regime.','selection_can_be_run_now':False,
        'reason':'No joint exists at standing entry; query-only and downstream-only lineages never overlap in three standing generations; reproduction is single-parent; ecological creation of one specified trace coordinate is rare and actual joint bridge supply has not been qualified. A Selection negative would remain supply-confounded.',
        'new_runtime_mechanism_admitted':False,'query_targeted_mutation_admitted':False,'recombination_admitted':False,'latent_ownership_admitted':False,'V7_authorized':False,
        'next_p0':'PREREGISTER_PRODUCTION_F1_NGLK_ECOLOGICAL_BRIDGE_OPPORTUNITY_AUDIT'}}

if __name__=='__main__':
    payload=build(); OUT.write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'canonical_sha256':canonical_sha256(payload),'file_sha256':file_sha256(OUT),'generation_counts':payload['generation_counts'],'trace':payload['final_trace_coordinate_summary'],'cross_generation':{k:v for k,v in payload['cross_generation'].items() if k not in {'final_downstream_histories','final_query_RLU_histories','query_transitions','downstream_transitions'}},'timescale':payload['mutation_timescale'],'historical':payload['historical_selection_opportunity_anchor'],'gate':payload['gate_review']},ensure_ascii=False,indent=2))
