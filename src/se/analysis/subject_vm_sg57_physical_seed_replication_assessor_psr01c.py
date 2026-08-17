"""JSON-only independent assessor for PSR-01C sign-class replication."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from typing import Any
SCHEMA='se-sg57-psr01c-data-only-independent-assessment-v1'; EPS=1e-12

def _load(p:Path)->dict[str,Any]: return json.loads(p.read_text(encoding='utf-8'))
def _pair(exposure,defense):
    return {
      'edge':(float(exposure['causal_edge_alignment'])-float(exposure['noncausal_edge_alignment']))-(float(defense['noncausal_edge_alignment'])-float(defense['causal_edge_alignment'])),
      'physical':(float(exposure['causal_contained_gain'])-float(exposure['noncausal_contained_gain']))-(float(defense['noncausal_contained_gain'])-float(defense['causal_contained_gain']))}
def _name(seed,rep,sign,world,rec): return f'{seed}__r{rep}__{sign}__{world}__{rec}.json'

def assess(*,target_path:Path,record_dir:Path,output:Path)->dict[str,Any]:
    t=_load(target_path); tsha=t['canonical_sha256']; sources=[]; total=healthy=negative_healthy=0
    for src in t['sources']:
      seed=int(src['selection_seed']); reps=[]; class_count={x['sign_class']:int(x['count']) for x in src['sign_classes']}; pop=int(src['population_size'])
      for rep,physical_seed in enumerate(src['fresh_physical_seeds']):
        recs={}
        for rec in t['recodings']:
          total+=1; metrics={}; injections=True
          for cls in class_count:
            pair={}
            for world in t['worlds']:
              row=_load(record_dir/_name(seed,rep,cls,world,rec))
              if row.get('target_sha256')!=tsha or int(row.get('physical_seed'))!=int(physical_seed) or row.get('sign_class')!=cls: raise ValueError('PSR-01C record identity mismatch')
              inj=row['injection_audit']; injections &= bool(inj['mapping_exact'] and inj['feedback_port_matches_fixed_physical_loss'] and float(inj['fresh_acquired_node_l1'])==0 and float(inj['fresh_acquired_edge_l1'])==0)
              pair[world]=row['sg38_record']
            metrics[cls]=_pair(pair['exposure-causal'],pair['defense-causal'])
          pos_rows=[_load(record_dir/_name(seed,rep,'positive',w,rec))['sg38_record'] for w in t['worlds']]
          positive_floor=all(float(x['causal_contained_gain'])>=.20 and float(x['causal_edge_alignment'])>=.25 for x in pos_rows)
          positive_direction=metrics['positive']['edge']>0 and metrics['positive']['physical']>0
          zero_null=abs(metrics['zero']['edge'])<=EPS and abs(metrics['zero']['physical'])<=EPS
          negative_direction=True
          if 'negative' in metrics: negative_direction=metrics['negative']['edge']<0 and metrics['negative']['physical']<0
          weighted_edge=sum(class_count[c]*metrics[c]['edge'] for c in metrics)/pop; weighted_phys=sum(class_count[c]*metrics[c]['physical'] for c in metrics)/pop
          cell_healthy=bool(positive_floor and positive_direction and zero_null and negative_direction and injections)
          agg_pos=bool(weighted_edge>0 and weighted_phys>0)
          healthy+=int(cell_healthy); negative_healthy+=int(cell_healthy and not agg_pos)
          recs[rec]={'fixture_healthy':cell_healthy,'positive_floor':positive_floor,'positive_direction':positive_direction,'zero_null':zero_null,'negative_direction':negative_direction,'injection_healthy':injections,'class_counts':class_count,'class_metrics':metrics,'whole_population_mean_edge_reweight':weighted_edge,'whole_population_mean_physical_reweight':weighted_phys,'aggregate_positive':agg_pos}
        reps.append({'replicate':rep,'physical_seed':int(physical_seed),'recodings':recs,'healthy':all(x['fixture_healthy'] for x in recs.values()),'aggregate_positive':all(x['aggregate_positive'] for x in recs.values())})
      hr=sum(x['healthy'] for x in reps); hn=sum(x['healthy'] and not x['aggregate_positive'] for x in reps)
      sources.append({'selection_seed':seed,'population_size':pop,'healthy_replicate_count':hr,'healthy_negative_replicate_count':hn,'support':bool(hr>=1 and hn==0),'replicates':reps})
    supported=sum(x['support'] for x in sources)
    out={'schema':SCHEMA,'status':'COMPLETE-DATA-ONLY-INDEPENDENT-ASSESSMENT','target_sha256':tsha,'source_count':len(sources),'total_recoding_cells':total,'healthy_recoding_cells':healthy,'negative_healthy_recoding_cells':negative_healthy,'supported_source_count':supported,'all_sources_supported':supported==len(sources),'closure_support':bool(supported==len(sources) and negative_healthy==0),'sources':sources,'assessor_independence':{'imports_experiment_modules':False,'reads_json_only':True},'compression_contract':'weighted sign-class result is exact-equivalent to every-entity aggregate under frozen single-active-value-node normalized readout','claim_boundary':'post-formal stage audit only; does not replace SG-57 formal'}
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True)+'\n'); return out

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--target',type=Path,required=True);ap.add_argument('--record-dir',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();print(json.dumps(assess(target_path=a.target,record_dir=a.record_dir,output=a.output),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
