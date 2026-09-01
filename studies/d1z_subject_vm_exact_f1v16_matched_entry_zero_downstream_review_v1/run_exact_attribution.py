"""Frozen-result exact attribution for v0.454.

Replays only already-consumed 179xxx donor identities from v0.453, verifies each
formal digest first, then decomposes the frozen structural classifier axes.  No
fresh source, birth identity, world, fitness or Selection execution is created.
"""
from __future__ import annotations
from collections import Counter
import importlib.util, json
from math import comb
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm.feedback_ingress import subject_vm_feedback_event_width
from se.subject_vm.feedback_plasticity import _fact_causal_modulation_nodes

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
OWNER=PROJECT/'studies/d1z_subject_vm_exact_f1v16_matched_modern_standing_entry_supply_v1/contract.py'
RAW=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_f1v16_matched_modern_standing_entry_supply_v1/result.json')
OUT=HERE/'attribution.json'
_spec=importlib.util.spec_from_file_location('v0452_owner',OWNER)
if _spec is None or _spec.loader is None: raise RuntimeError('cannot load v0.452 owner')
C=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(C)

def _bits(rec:dict[str,Any])->dict[str,bool]:
 return {'query':bool(rec['query_production_affordance']),'reader':bool(rec['match_reader_node_indices']),'locus':bool(rec['relation_conditionable_node_loci'] or rec['relation_conditionable_edge_loci']),'fact':bool(rec['fact_causal_modulation_potential']),'future':bool(rec['future_policy_reachable_node_loci'] or rec['future_policy_reachable_edge_loci']),'downstream':bool(rec['v1_downstream_static_preconditioned_positive']),'joint':bool(rec['static_preconditioned_positive_v2'])}
def _key(b:dict[str,bool])->str:
 return ''.join({'reader':'R','locus':'L','fact':'F','future':'U'}[k] if b[k] else '-' for k in ('reader','locus','fact','future'))
def _p0(n:int,a:int,b:int)->float:
 return float(comb(n-a,b)/comb(n,b)) if b<=n-a else 0.0

def build()->dict[str,Any]:
 raw=json.loads(RAW.read_text()); formal={int(x['source']):str(x['donor_identity_structure_classifier_digest']) for x in raw['sources']}
 exact={}
 for source in C.SOURCES:
  got=str(C.run_source(int(source))['donor_identity_structure_classifier_digest']); want=formal[int(source)]
  exact[str(source)]={'formal':want,'replay':got,'exact':got==want}
 if not all(x['exact'] for x in exact.values()): raise RuntimeError('179xxx exact replay mismatch')
 rows=[]; histories={}
 for sv in C.SOURCES:
  source=int(sv); cfg=C.standing_config(); entity,body,donors,_mates=C.physical_founder_identities(); n=int(C.DONORS_PER_SOURCE)
  parent=np.arange(n,dtype=np.int32); child=np.arange(n,2*n,dtype=np.int32); eid=np.zeros(2*n,np.uint64); sid=np.zeros(2*n,np.uint64)
  eid[parent]=entity[donors]; sid[parent]=body[donors]
  rt=C.SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=parent,entity_ids=eid,subject_ids=sid); C.prime_role_free_mixing_standing_variation(rt,parent,seed=source)
  hs=[[] for _ in range(n)]; digest=[]
  for g in range(1,4):
   ce,cs=C.child_identities(source,g,n); eid[child]=ce; sid[child]=cs; rt.inherit_births(parent,child,eid,sid); st=rt.storage; assert st is not None
   edges=np.count_nonzero(np.asarray(st.edge_expressed[child],bool),axis=1)
   for ordinal,row in enumerate(child.tolist()):
    rec=C.classifier(st,row); b=_bits(rec); structural=C.structural_hash(st,row)
    digest.append((g,ordinal,int(ce[ordinal]),int(cs[ordinal]),structural,b['query'],b['downstream'],b['joint']))
    item={'source':source,'ordinal':ordinal,'generation':g,'axes':b,'axis_key':_key(b),'edge_count':int(edges[ordinal]),'structural_sha256':structural,'query_writers':[int(x) for x in rec['structurally_driven_query_writer_node_indices']],'reader_nodes':[int(x) for x in rec['match_reader_node_indices']],'node_loci':[int(x) for x in rec['relation_conditionable_node_loci']],'edge_loci':[int(x) for x in rec['relation_conditionable_edge_loci']],'future_node_loci':[int(x) for x in rec['future_policy_reachable_node_loci']],'future_edge_loci':[int(x) for x in rec['future_policy_reachable_edge_loci']]}
    if g==3 and sum(b[k] for k in ('reader','locus','fact','future'))>=3:
     fb=np.ones(subject_vm_feedback_event_width(st.cfg.feedback_ingress),np.float32); causal=_fact_causal_modulation_nodes(st,row=row,feedback_row=fb); mod=np.asarray(st.node_modulation_gate[row])!=0.0
     item['fact_causal_nodes']=[int(x) for x in np.flatnonzero(causal)]; item['modulation_nodes']=[int(x) for x in np.flatnonzero(mod)]; item['fact_modulation_intersection']=[int(x) for x in np.flatnonzero(causal&mod)]
     if not np.any(causal): reason='NO_FACT_CAUSAL_ROOT'
     elif not np.any(mod): reason='NO_MODULATION_GATE'
     elif not np.any(causal&mod): reason='SEPARATED_WITHOUT_CURRENT_TICK_CAUSAL_PATH'
     else: reason='FACT_MODULATION_PRESENT'
     item['fact_failure_class']=reason
    hs[ordinal].append(item); rows.append(item)
   rt.release_deaths(parent,eid,sid); eid[parent]=0; sid[parent]=0; parent,child=child,parent
  if C.canonical_sha256(digest)!=formal[source]: raise RuntimeError(f'digest drift {source}')
  histories[source]=hs
 generations={}
 for g in (1,2,3):
  rr=[x for x in rows if x['generation']==g]; qr=[x for x in rr if x['axes']['query']]
  generations[str(g)]={'query':sum(x['axes']['query'] for x in rr),'reader':sum(x['axes']['reader'] for x in rr),'locus':sum(x['axes']['locus'] for x in rr),'fact':sum(x['axes']['fact'] for x in rr),'future':sum(x['axes']['future'] for x in rr),'downstream':sum(x['axes']['downstream'] for x in rr),'joint':sum(x['axes']['joint'] for x in rr),'axis_combinations':dict(sorted(Counter(x['axis_key'] for x in rr).items())),'query_axis_combinations':dict(sorted(Counter(x['axis_key'] for x in qr).items()))}
 final=[x for x in rows if x['generation']==3]; q=[x for x in final if x['axes']['query']]
 near=[]
 for x in final:
  score=sum(x['axes'][k] for k in ('reader','locus','fact','future'))
  if score>=2:
   near.append({'score':score,'source':x['source'],'ordinal':x['ordinal'],'query':x['axes']['query'],'axis_key':x['axis_key'],'edge_count':x['edge_count'],'fact_failure_class':x.get('fact_failure_class'),'fact_causal_nodes':x.get('fact_causal_nodes',[]),'modulation_nodes':x.get('modulation_nodes',[]),'history':[{'generation':y['generation'],'query':y['axes']['query'],'axis_key':y['axis_key'],'edge_count':y['edge_count']} for y in histories[x['source']][x['ordinal']]]})
 near.sort(key=lambda z:(-z['score'],-int(z['query']),z['source'],z['ordinal']))
 marg={k:sum(x['axes'][k] for x in final) for k in ('query','reader','locus','fact','future','downstream','joint')}
 # locus==future in this frozen panel; the four RL-U rows are the downstream-without-fact base.
 rlu=sum(x['axes']['reader'] and x['axes']['locus'] and x['axes']['future'] for x in final)
 fact=marg['fact']; query=marg['query']; n=len(final)
 return {'schema':'se-subject-vm-exact-f1v16-matched-entry-zero-downstream-attribution-v1','simulation_runs':0,'simulation_step_calls':0,'fresh_supply_runs':0,'formal_digest_exact':exact,'generations':generations,'final':{'population':n,'marginals':marg,'query_axis_marginals':{k:sum(x['axes'][k] for x in q) for k in ('reader','locus','fact','future','downstream','joint')},'query_axis_score_distribution':dict(sorted(Counter(str(sum(x['axes'][k] for k in ('reader','locus','fact','future'))) for x in q).items())),'all_axis_score_distribution':dict(sorted(Counter(str(sum(x['axes'][k] for k in ('reader','locus','fact','future'))) for x in final).items())),'near_misses':near,'rlu_or_full_count':rlu,'fixed_marginal_rlu_fact':{'expected_overlap':float(rlu*fact/n),'observed_overlap':sum(x['axes']['reader'] and x['axes']['locus'] and x['axes']['future'] and x['axes']['fact'] for x in final),'p_zero_overlap':_p0(n,fact,rlu)},'fixed_marginal_rlu_query':{'expected_overlap':float(rlu*query/n),'observed_overlap':sum(x['axes']['reader'] and x['axes']['locus'] and x['axes']['future'] and x['axes']['query'] for x in final),'p_zero_overlap':_p0(n,query,rlu)},'descriptive_full_joint_product_expectation':float(n*(rlu/n)*(fact/n)*(query/n))}}

if __name__=='__main__':
 payload=build(); OUT.write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+'\n'); print(json.dumps({'exact':all(v['exact'] for v in payload['formal_digest_exact'].values()),'final':payload['final']},ensure_ascii=False))
