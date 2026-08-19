#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,hashlib
from pathlib import Path
import numpy as np
SEEDS=(72601,72602,72603,72604)

def canonical(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def assess(r):
 a=r['intact'];c=r['internal_eligibility_cut'];p=r['parameters'];n=int(p['subjects'])
 ai=np.asarray(a['after_initial_eligibility'],np.float32);ci=np.asarray(c['after_initial_eligibility'],np.float32);ad=np.asarray(a['after_internal_eligibility'],np.float32);cd=np.asarray(c['after_internal_eligibility'],np.float32)
 al0=np.asarray(a['learned_after_initial'],np.float32);cl0=np.asarray(c['learned_after_initial'],np.float32);al1=np.asarray(a['learned_after_internal'],np.float32);cl1=np.asarray(c['learned_after_internal'],np.float32);alf=np.asarray(a['learned_after_feedback'],np.float32);clf=np.asarray(c['learned_after_feedback'],np.float32)
 g={
 'earlier_eligibility_present_and_paired':bool(np.all(ai[:,0]!=0)&np.all(ci[:,0]!=0)&np.array_equal(ai,ci)&np.all(ai[:,1]==0)),
 'deeper_internal_eligibility_intact_only':bool(np.all(ad[:,1]!=0)&np.all(cd[:,1]==0)),
 'earlier_carrier_preserved_by_cut':bool(np.array_equal(ad[:,0],cd[:,0])&np.all(ad[:,0]!=0)),
 'internal_feedback_plasticity_zero':bool(a['internal_feedback_plasticity_is_none'] and c['internal_feedback_plasticity_is_none']),
 'no_internal_learned_parameter_update':bool(np.all(al0==0)&np.all(cl0==0)&np.all(al1==0)&np.all(cl1==0)),
 'later_feedback_updates_earlier_target_both_arms':bool(np.all(alf[:,0]!=0)&np.array_equal(alf[:,0],clf[:,0])),
 'later_feedback_updates_deeper_target_intact_only':bool(np.all(alf[:,1]!=0)&np.all(clf[:,1]==0)),
 'delayed_update_counts_exact':bool(all(int(v)==2 for v in a['delayed_updated_edges']) and all(int(v)==1 for v in c['delayed_updated_edges'])),
 'internal_mark_counts_exact':bool(int(a['internal_edge_marks'])==n and int(c['internal_edge_marks'])==0),}
 return g

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--target',type=Path,required=True);ap.add_argument('--raw-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();t=json.loads(a.target.read_text());rows=[]
 for seed in SEEDS:
  r=json.loads((a.raw_root/f'seed_{seed}.json').read_text());dig=r.pop('record_sha256'); assert canonical(r)==dig; assert r['target_sha256']==t['canonical_sha256'];g=assess(r);rows.append({'seed':seed,'gates':g,'all_gates':all(g.values())})
 out={'schema':'se-subject-vm-attr-ie0-independent-assessment-v1','target_sha256':t['canonical_sha256'],'source_count':len(rows),'all_gates':all(x['all_gates'] for x in rows),'sources':rows};a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':main()
