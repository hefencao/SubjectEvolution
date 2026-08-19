from __future__ import annotations
import argparse,json,hashlib
from pathlib import Path

def canon(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
p=argparse.ArgumentParser(); p.add_argument('--target',type=Path,required=True); p.add_argument('--raw-root',type=Path,required=True); p.add_argument('--output',type=Path,required=True); a=p.parse_args(); t=json.loads(a.target.read_text()); target=t['canonical_sha256']; seeds=t['development_seeds']; worlds=t['protocol']['worlds']; recs=t['protocol']['recodings']; arms=t['protocol']['arms']; sources=[]
for seed in seeds:
 rows=[]
 for path in sorted(a.raw_root.glob(f'{seed}__*.json')):
  d=json.loads(path.read_text()); h=d.pop('record_sha256'); assert canon(d)==h; d['record_sha256']=h; assert d['target_sha256']==target; rows.append(d)
 by={(r['world'],r['recoding'],r['arm']):r for r in rows}; gates={}
 for rec in recs:
  for world in worlds:
   intact=by[(world,rec,'intact')]; cut=by[(world,rec,'causal-recall-cut')]
   vals={
    'intact_combined_floor':float(intact['causal_combined_alignment'])>=0.25,
    'intact_paired_effect_positive':float(intact['paired']['effect'])>0,
    'cut_learned_alignment_exact_zero':abs(float(cut['causal_combined_alignment']))<=1e-12,
    'cut_paired_effect_exact_zero':abs(float(cut['paired']['effect']))<=1e-12,
    'cut_action_pairs_exact':float(cut['paired']['action_equal_fraction'])==1.0,
    'cut_contained_pairs_exact':float(cut['paired']['contained_equal_fraction'])==1.0,
    'microstep_exact':bool(intact['training']['microstep_exact'] and cut['training']['microstep_exact']),
    'pre_delayed_write_exact':bool(intact['training']['pre_delayed_write_exact'] and cut['training']['pre_delayed_write_exact']),
   }
   for k,v in vals.items(): gates[f'{rec}|{world}|{k}']=bool(v)
 sources.append({'seed':seed,'supported':all(gates.values()),'gates':gates})
out={'schema':'se-subject-vm-attr-ci0-independent-assessment-v1','target_sha256':target,'source_count':len(sources),'supported_source_count':sum(int(s['supported']) for s in sources),'all_gates':all(s['supported'] for s in sources),'sources':sources}; a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n'); print(out)
