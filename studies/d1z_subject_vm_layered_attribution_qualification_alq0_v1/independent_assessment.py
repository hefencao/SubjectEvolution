from pathlib import Path
import argparse, json
from se.experiments.subject_vm_short_paired_study import _write_json
p=argparse.ArgumentParser(); p.add_argument('--target',required=True); p.add_argument('--raw-root',required=True); p.add_argument('--output',required=True); a=p.parse_args()
t=json.loads(Path(a.target).read_text()); raw=Path(a.raw_root); seeds=t['development_seeds']; required=t['required_supported_sources']; worlds=t['protocol']['worlds']; recs=t['protocol']['recodings']; arms=t['protocol']['arms']; floor=t['parameters']['causal_combined_alignment_floor']; pair_floor=t['parameters']['pair_action_fraction_floor']
def ass(rows):
 by={(x['world'],x['recoding'],x['arm']):x for x in rows}; gates={}
 for rec in recs:
  intact={w:by[(w,rec,'intact')] for w in worlds}
  for w in worlds:
   r=intact[w]; c=r['causal_stage']; cut=by[(w,rec,'causal-recall-cut')]; other=by[(w,rec,'noncausal-recall-cut')]; iv=by[(w,rec,'internal-eligibility-cut')]; zv=by[(w,rec,'zero-value')]; wc=by[(w,rec,'plasticity-write-cut')]
   vals={
    'microstep_exact':bool(r['training']['microstep_exact']), 'pre_delayed_write_exact':bool(r['training']['pre_delayed_write_exact']), 'pair_action_exposure':float(r['training']['pair_action_fraction'])>=pair_floor,
    'causal_combined_floor':float(r['causal_combined_alignment'])>=floor, 'causal_paired_effect_positive':float(r['paired'][c]['effect'])>0,
    'causal_recall_cut_learned_zero':abs(float(cut['causal_combined_alignment']))<=1e-12,
    'causal_recall_cut_paired_zero':abs(float(cut['paired'][c]['effect']))<=1e-12 and float(cut['paired'][c]['action_equal_fraction'])==1.0 and float(cut['paired'][c]['contained_equal_fraction'])==1.0,
    'other_stage_cut_preserves':float(other['causal_combined_alignment'])>=floor and float(other['paired'][c]['effect'])>0,
    'zero_value_collapses':abs(float(zv['causal_combined_alignment']))<=1e-12 and abs(float(zv['paired'][c]['effect']))<=1e-12,
    'write_cut_collapses':abs(float(wc['causal_combined_alignment']))<=1e-12 and abs(float(wc['paired'][c]['effect']))<=1e-12,
    'internal_cut_isolates_internal':abs(float(iv['causal_internal_alignment']))<=1e-12 and abs(float(iv['causal_ordinary_alignment']))>0}
   for k,v in vals.items(): gates[f'{rec}|{w}|{k}']=bool(v)
  ex=intact['exposure-causal']; de=intact['defense-causal']; ea='stage-a'; la='stage-b'
  gates[f'{rec}|combined_reweight_positive']=float(ex['combined_alignment'][ea]-de['combined_alignment'][ea]+de['combined_alignment'][la]-ex['combined_alignment'][la])>0
  gates[f'{rec}|paired_physical_reweight_positive']=float(ex['paired'][ea]['effect']-de['paired'][ea]['effect']+de['paired'][la]['effect']-ex['paired'][la]['effect'])>0
 return gates,all(gates.values())
sources=[]
for seed in seeds:
 rows=[json.loads(p.read_text()) for p in sorted(raw.glob(f'{seed}__*.json'))]; g,s=ass(rows); sources.append({'seed':seed,'supported':s,'gates':g})
n=sum(int(x['supported']) for x in sources); out={'schema':'se-subject-vm-attr-lq0-independent-v1','target_sha256':t['canonical_sha256'],'source_count':len(sources),'required_supported_sources':required,'supported_source_count':n,'supported':n>=required,'sources':sources}; _write_json(Path(a.output),out); print(json.dumps({'supported':out['supported'],'supported_source_count':n}))
