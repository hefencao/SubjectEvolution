from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha(payload): return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--target',required=True);p.add_argument('--input-root',required=True);p.add_argument('--output',required=True);a=p.parse_args();t=json.loads(Path(a.target).read_text());par=t['parameters'];A=int(t['actions']['route_a']);B=int(t['actions']['route_b']);failed=[];records=[];manifest=0
 for seed in t['development_seeds']:
  r=json.loads((Path(a.input_root)/f'seed_{seed}.json').read_text()); digest=r.pop('record_sha256');
  if sha(r)!=digest: raise ValueError(f'raw record SHA mismatch {seed}')
  r['record_sha256']=digest; arms=r['arms']; i=arms['intact'];rf=arms['relation_sign_flip'];gf=arms['output_gate_sign_flip'];gc=arms['output_gate_cut'];pd=arms['output_port_disabled'];ps=arms['output_port_swapped'];ri=float(i['route']['relation']); rr=float(rf['route']['relation']);
  pi=np.asarray(i['route']['action_potentials'],float);pr=np.asarray(rf['route']['action_potentials'],float);pg=np.asarray(gf['route']['action_potentials'],float);pc=np.asarray(gc['route']['action_potentials'],float);pdis=np.asarray(pd['route']['action_potentials'],float);psw=np.asarray(ps['route']['action_potentials'],float)
  policies=[x['policy'] for x in arms.values()]; genetic=[np.asarray(x['genetic_logits'],float) for x in policies];knowledge=[np.asarray(x['knowledge_logits'],float) for x in policies]; keys=[x['random_key'] for x in policies];draw=[x['uniform_draw'] for x in policies]
  gates={
   'relation_sign_flip':abs(rr+ri)<=par['relation_abs_error_max'],
   'residual_matches':abs(pi[A]-ri*par['output_gate'])<=par['residual_abs_error_max'] and np.count_nonzero(np.abs(pi)>par['cut_abs_error_max'])==1,
   'relation_flip_reverses':np.max(np.abs(pr+pi))<=par['residual_abs_error_max'],
   'gate_flip_reverses':np.max(np.abs(pg+pi))<=par['residual_abs_error_max'],
   'gate_cut_null':np.max(np.abs(pc))<=par['cut_abs_error_max'],
   'port_disabled_null':np.max(np.abs(pdis))<=par['cut_abs_error_max'],
   'port_swap':abs(psw[B]-pi[A])<=par['residual_abs_error_max'] and abs(psw[A])<=par['cut_abs_error_max'],
   'subject_vm_logits':all(np.max(np.abs(np.asarray(pol['subject_vm_logits'],float)-np.asarray(arm['route']['action_potentials'],float)))<=par['logit_abs_error_max'] for pol,arm in zip(policies,arms.values())),
   'genetic_exact':all(np.array_equal(genetic[0],x) for x in genetic[1:]),
   'knowledge_exact_zero':all(np.array_equal(knowledge[0],x) for x in knowledge[1:]) and all(np.count_nonzero(x)==0 for x in knowledge),
   'random_exact':len(set(keys))==1 and max(draw)-min(draw)==0.0,
   'source_exact':r['source_before']==r['source_after'] and all(x['route']['live_before']==x['route']['live_after'] for x in arms.values()),
   'heldout_zero':int(r['heldout_direct_outcome_samples'])==0,
  }
  gates={name:bool(value) for name,value in gates.items()}
  m=int(i['policy']['action'])!=int(rf['policy']['action']);manifest+=int(m);ok=all(gates.values());
  if not ok: failed.append(int(seed));records.append({'seed':int(seed),'gates':gates,'mechanism_supported':ok,'sample_manifestation':m})
  else: records.append({'seed':int(seed),'gates':gates,'mechanism_supported':ok,'sample_manifestation':m})
 out={'schema':'se-subject-vm-pred-ar0-independent-assessment-v1','target_sha256':t['canonical_sha256'],'record_count':len(records),'failed_seeds':failed,'manifestation_seeds':manifest,'manifestation_required':par['manifestation_min_seeds'],'all_gates':not failed and manifest>=par['manifestation_min_seeds'],'records':records};out['assessment_sha256']=sha(out);Path(a.output).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':main()
