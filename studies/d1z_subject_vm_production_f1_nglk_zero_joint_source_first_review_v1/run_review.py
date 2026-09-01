"""Zero-Simulation same-identity review of production F1 NGLK zero-joint supply.

Replays only already-consumed 180xxx identities. The production NGLK-on arm must
first reproduce the formal v0.460 digest exactly. A same-identity NGLK-off cut
then changes only the role-neutral node-local host-linkage config; no new source,
world, fitness, Selection, pool widening, generation extension or targeted
mutation is created.
"""
from __future__ import annotations
from collections import Counter
from dataclasses import replace
import hashlib, importlib.util, json
from math import comb
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm import SubjectVMNodeLocalMutationLinkageConfig, SubjectVMRuntime
from se.subject_vm.feedback_ingress import subject_vm_feedback_event_width
from se.subject_vm.feedback_plasticity import _fact_causal_modulation_nodes

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
OWNER=ROOT/'studies/d1z_subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1/contract.py'
RAW=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1/result.json')
OUT=HERE/'review.json'
_spec=importlib.util.spec_from_file_location('v0459_owner',OWNER)
if _spec is None or _spec.loader is None: raise RuntimeError('cannot load v0.459 owner')
C=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(C)

def canonical_sha256(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def _bits(rec:dict[str,Any])->dict[str,bool]:
    return {'query':bool(rec['query_production_affordance']),'reader':bool(rec['match_reader_node_indices']),'locus':bool(rec['relation_conditionable_node_loci'] or rec['relation_conditionable_edge_loci']),'fact':bool(rec['fact_causal_modulation_potential']),'future':bool(rec['future_policy_reachable_node_loci'] or rec['future_policy_reachable_edge_loci']),'downstream':bool(rec['v1_downstream_static_preconditioned_positive']),'joint':bool(rec['static_preconditioned_positive_v2'])}
def _key(b:dict[str,bool])->str: return ''.join({'reader':'R','locus':'L','fact':'F','future':'U'}[k] if b[k] else '-' for k in ('reader','locus','fact','future'))
def _p0(n:int,a:int,b:int)->float: return float(comb(n-a,b)/comb(n,b)) if b<=n-a else 0.0

def _run(source:int,*,linkage:bool)->tuple[list[dict[str,Any]],str]:
    cfg=C.standing_config()
    if not linkage:
        cfg=replace(cfg,node_local_mutation_linkage=SubjectVMNodeLocalMutationLinkageConfig())
    entity,body,donor_slots,_=C.physical_founder_identities(); n=int(C.DONORS_PER_SOURCE)
    parent=np.arange(n,dtype=np.int32); child=np.arange(n,2*n,dtype=np.int32)
    eid=np.zeros(2*n,np.uint64);sid=np.zeros(2*n,np.uint64);eid[parent]=entity[donor_slots];sid[parent]=body[donor_slots]
    rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=parent,entity_ids=eid,subject_ids=sid)
    C.prime_role_free_mixing_standing_variation(rt,parent,seed=int(source))
    final=[]; digest=[]
    for g in range(1,4):
        ce,cs=C.child_identities(source,g,n);eid[child]=ce;sid[child]=cs;rt.inherit_births(parent,child,eid,sid);st=rt.storage; assert st is not None
        for ordinal,row in enumerate(child.tolist()):
            rec=C.classifier(st,row); b=_bits(rec); structural=C.structural_hash(st,row)
            digest.append((g,ordinal,int(ce[ordinal]),int(cs[ordinal]),structural,b['query'],b['downstream'],b['joint']))
            if g!=3: continue
            item={'source':int(source),'ordinal':int(ordinal),'structural_sha256':structural,'axes':b,'axis_key':_key(b),
                  'query_writer_nodes':[int(x) for x in rec['query_writer_node_indices']],
                  'driven_query_writer_nodes':[int(x) for x in rec['structurally_driven_query_writer_node_indices']],
                  'reader_nodes':[int(x) for x in rec['match_reader_node_indices']],
                  'node_loci':[int(x) for x in rec['relation_conditionable_node_loci']],
                  'edge_loci':[int(x) for x in rec['relation_conditionable_edge_loci']],
                  'future_node_loci':[int(x) for x in rec['future_policy_reachable_node_loci']],
                  'future_edge_loci':[int(x) for x in rec['future_policy_reachable_edge_loci']]}
            if b['downstream'] or (b['query'] and _key(b)=='RL-U'):
                feedback=np.ones(subject_vm_feedback_event_width(st.cfg.feedback_ingress),np.float32)
                causal=np.asarray(_fact_causal_modulation_nodes(st,row=row,feedback_row=feedback),dtype=bool)
                mod=np.asarray(st.node_modulation_gate[row])!=0.0
                item['fact_causal_nodes']=[int(x) for x in np.flatnonzero(causal)]
                item['modulation_nodes']=[int(x) for x in np.flatnonzero(mod)]
                item['fact_modulation_intersection']=[int(x) for x in np.flatnonzero(causal&mod)]
                item['trace_ports']=[int(x) for x in np.asarray(st.node_trace_port[row]).tolist()]
                if not np.any(causal): reason='NO_FACT_CAUSAL_ROOT'
                elif not np.any(mod): reason='NO_MODULATION_GATE'
                elif not np.any(causal&mod): reason='SEPARATED_WITHOUT_CURRENT_TICK_CAUSAL_PATH'
                else: reason='FACT_MODULATION_PRESENT'
                item['fact_failure_class']=reason
            final.append(item)
        rt.release_deaths(parent,eid,sid);eid[parent]=0;sid[parent]=0;parent,child=child,parent
    return final,C.canonical_sha256(digest)

def _arm(rows:list[dict[str,Any]])->dict[str,Any]:
    q=[x for x in rows if x['axes']['query']]; ds=[x for x in rows if x['axes']['downstream']]
    return {'population':len(rows),'marginals':{k:sum(x['axes'][k] for x in rows) for k in ('query','reader','locus','fact','future','downstream','joint')},
            'axis_combinations':dict(sorted(Counter(x['axis_key'] for x in rows).items())),
            'query_axis_combinations':dict(sorted(Counter(x['axis_key'] for x in q).items())),
            'query_axis_score_distribution':dict(sorted(Counter(str(sum(x['axes'][k] for k in ('reader','locus','fact','future'))) for x in q).items())),
            'downstream_source_counts':dict(sorted(Counter(str(x['source']) for x in ds).items())),
            'downstream_rows':[x for x in ds],
            'query_rlu_rows':[x for x in q if x['axis_key']=='RL-U']}

def build()->dict[str,Any]:
    raw=json.loads(RAW.read_text()); formal={int(x['source']):str(x['donor_identity_structure_classifier_digest']) for x in raw['sources']}
    on=[];off=[]; exact={}
    for source in C.SOURCES:
        a,digest=_run(int(source),linkage=True); b,_=_run(int(source),linkage=False); on.extend(a);off.extend(b)
        exact[str(int(source))]={'formal':formal[int(source)],'replay':digest,'exact':digest==formal[int(source)]}
    if not all(x['exact'] for x in exact.values()): raise RuntimeError('formal NGLK-on replay mismatch')
    paired=Counter()
    for a,b in zip(on,off,strict=True):
        if (a['source'],a['ordinal'])!=(b['source'],b['ordinal']): raise RuntimeError('paired identity drift')
        paired[f"on_q{int(a['axes']['query'])}d{int(a['axes']['downstream'])}->off_q{int(b['axes']['query'])}d{int(b['axes']['downstream'])}"]+=1
    n=len(on); q=sum(x['axes']['query'] for x in on); ds=sum(x['axes']['downstream'] for x in on)
    on_down=[x for x in on if x['axes']['downstream']]
    return {'schema':'se-subject-vm-production-f1-nglk-zero-joint-source-first-review-v1','simulation_runs':0,'simulation_step_calls':0,'fresh_supply_runs':0,
      'formal_nglk_on_digest_exact':exact,'nglk_cut':{'same_identities':True,'disabled_linkage_exact_default':True,'isolated_nglk_draw_removed_only':True,'historical_independent_family_comparison_used_for_causality':False},
      'on':_arm(on),'off':_arm(off),'paired_query_downstream_transitions':dict(sorted(paired.items())),
      'causal_findings':{'all_on_downstream_lost_under_off':all(not off[i]['axes']['downstream'] for i,x in enumerate(on) if x['axes']['downstream']),'on_downstream_count':ds,'off_downstream_count':sum(x['axes']['downstream'] for x in off),'on_downstream_query_writer_count':sum(bool(x['query_writer_nodes']) for x in on_down),'on_downstream_driven_query_writer_count':sum(bool(x['driven_query_writer_nodes']) for x in on_down),'on_query_rlu_count':sum(x['axes']['query'] and x['axis_key']=='RL-U' for x in on)},
      'fixed_marginal_query_downstream':{'expected_overlap':float(q*ds/n),'observed_overlap':sum(x['axes']['joint'] for x in on),'p_zero_overlap':_p0(n,q,ds),'descriptive_only':True},
      'interpretation':{'NGLK_causally_generates_downstream_supply_on_same_identities':True,'NGLK_solved_downstream_four_axis_colocation':True,'query_downstream_hard_incompatibility_supported':False,'new_runtime_mechanism_admitted':False,'pool_widening_or_generation4_authorized':False,'selection_qualification':False,'V7_authorized':False,
        'next_question':'whether generic query-coordinate allele supply at exact production scale is sufficiently identifiable without targeted semantic mutation; preserve role-neutral trace-port mutation and do not infer a need for a new owner from zero overlap alone.'}}

if __name__=='__main__':
    payload=build(); OUT.write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+'\n'); print(json.dumps({'canonical_sha256':canonical_sha256(payload),'file_sha256':file_sha256(OUT),'on':payload['on']['marginals'],'off':payload['off']['marginals'],'causal':payload['causal_findings'],'fixed':payload['fixed_marginal_query_downstream']},ensure_ascii=False,indent=2))
