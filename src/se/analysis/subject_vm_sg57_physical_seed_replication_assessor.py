"""Data-only independent assessor for PSR-01.

This module intentionally does not import any SubjectEvolution experiment or
assembler module.  It reads frozen target/manifest/raw JSON records and
recomputes the SG-44 early/late reversal geometry directly from record fields.
"""
from __future__ import annotations
import argparse, json, math
from pathlib import Path
from typing import Any

ASSESSOR_SCHEMA='se-sg57-independent-physical-seed-data-only-assessment-v1'
EPS=1e-12


def _load(path:Path)->dict[str,Any]: return json.loads(path.read_text(encoding='utf-8'))

def _pair(exposure:dict[str,Any],defense:dict[str,Any])->dict[str,float]:
    eee=float(exposure['causal_edge_alignment']); ele=float(exposure['noncausal_edge_alignment']); dee=float(defense['noncausal_edge_alignment']); dle=float(defense['causal_edge_alignment'])
    eep=float(exposure['causal_contained_gain']); elp=float(exposure['noncausal_contained_gain']); dep=float(defense['noncausal_contained_gain']); dlp=float(defense['causal_contained_gain'])
    return {'edge_reweight_exposure_to_defense':(eee-ele)-(dee-dle),'physical_reweight_exposure_to_defense':(eep-elp)-(dep-dlp)}

def _name(seed:int,rep:int,role:str,idx:int|None,world:str,recoding:str,arm:str)->str:
    middle='control' if role=='control' else f'p{int(idx):04d}'
    return f'{seed}__r{rep}__{middle}__{world}__{recoding}__{arm}.json'

def assess(*,target_path:Path,manifest_path:Path,record_dir:Path,output:Path)->dict[str,Any]:
    target=_load(target_path); manifest=_load(manifest_path); target_sha=target['canonical_sha256']
    by_seed={int(s['selection_seed']):s for s in manifest['sources']}; source_rows=[]; healthy_cells=0; negative_healthy_cells=0; total_cells=0
    for src in target['sources']:
        selection_seed=int(src['selection_seed']); population=by_seed[selection_seed]['final_population']; reps=[]
        for rep,physical_seed in enumerate(src['fresh_physical_seeds']):
            recs={}
            for recoding in target['recodings']:
                total_cells+=1
                ctrl={}
                for world in target['worlds']:
                    ctrl[world]={}
                    for arm in target['control_arms']:
                        row=_load(record_dir/_name(selection_seed,rep,'control',None,world,recoding,arm))
                        if row.get('target_sha256')!=target_sha or row.get('physical_seed')!=physical_seed: raise ValueError('PSR-01 control identity mismatch')
                        ctrl[world][arm]=row['sg38_record']
                cpair=_pair(ctrl['exposure-causal']['controlled-intact'],ctrl['defense-causal']['controlled-intact'])
                controlled_floor=all(float(ctrl[w]['controlled-intact']['causal_contained_gain'])>=0.20 and float(ctrl[w]['controlled-intact']['causal_edge_alignment'])>=0.25 for w in target['worlds'])
                controlled_direction=cpair['edge_reweight_exposure_to_defense']>0 and cpair['physical_reweight_exposure_to_defense']>0
                zpair=_pair(ctrl['exposure-causal']['zero-value'],ctrl['defense-causal']['zero-value'])
                zero_null=abs(zpair['edge_reweight_exposure_to_defense'])<=EPS and abs(zpair['physical_reweight_exposure_to_defense'])<=EPS
                edges=[]; physical=[]; injection_ok=True
                for donor in population:
                    idx=int(donor['population_index']); pair={}
                    for world in target['worlds']:
                        row=_load(record_dir/_name(selection_seed,rep,'population',idx,world,recoding,target['primary_arm']))
                        if row.get('target_sha256')!=target_sha or row.get('physical_seed')!=physical_seed: raise ValueError('PSR-01 population identity mismatch')
                        if int(row['population_index'])!=idx: raise ValueError('PSR-01 population index mismatch')
                        inj=row['injection_audit']; injection_ok &= bool(inj['mapping_exact'] and inj['feedback_port_matches_fixed_physical_loss'] and float(inj['fresh_acquired_node_l1'])==0.0 and float(inj['fresh_acquired_edge_l1'])==0.0)
                        pair[world]=row['sg38_record']
                    metrics=_pair(pair['exposure-causal'],pair['defense-causal']); edges.append(metrics['edge_reweight_exposure_to_defense']); physical.append(metrics['physical_reweight_exposure_to_defense'])
                edge_mean=sum(edges)/len(edges) if edges else 0.0; phys_mean=sum(physical)/len(physical) if physical else 0.0
                healthy=bool(controlled_floor and controlled_direction and zero_null and injection_ok); positive=bool(edge_mean>0 and phys_mean>0)
                healthy_cells+=int(healthy); negative_healthy_cells+=int(healthy and not positive)
                recs[recoding]={'fixture_healthy':healthy,'controlled_floor':bool(controlled_floor),'controlled_direction':bool(controlled_direction),'zero_null':bool(zero_null),'injection_healthy':bool(injection_ok),'population_size':len(population),'whole_population_mean_edge_reweight':edge_mean,'whole_population_mean_physical_reweight':phys_mean,'aggregate_positive':positive}
            reps.append({'replicate':rep,'physical_seed':physical_seed,'recodings':recs,'healthy':all(v['fixture_healthy'] for v in recs.values()),'aggregate_positive':all(v['aggregate_positive'] for v in recs.values())})
        healthy_rep_count=sum(int(r['healthy']) for r in reps); healthy_negative=sum(int(r['healthy'] and not r['aggregate_positive']) for r in reps)
        source_rows.append({'selection_seed':selection_seed,'population_size':len(population),'healthy_replicate_count':healthy_rep_count,'healthy_negative_replicate_count':healthy_negative,'support':bool(healthy_rep_count>=1 and healthy_negative==0),'replicates':reps})
    supported_sources=sum(int(s['support']) for s in source_rows)
    result={'schema':ASSESSOR_SCHEMA,'status':'COMPLETE-DATA-ONLY-INDEPENDENT-ASSESSMENT','target_sha256':target_sha,'source_count':len(source_rows),'total_recoding_cells':total_cells,'healthy_recoding_cells':healthy_cells,'negative_healthy_recoding_cells':negative_healthy_cells,'supported_source_count':supported_sources,'all_sources_supported':supported_sources==len(source_rows),'closure_support':bool(supported_sources==len(source_rows) and negative_healthy_cells==0),'sources':source_rows,'assessor_independence':{'imports_experiment_modules':False,'imports_sg57_or_sg44_assembler':False,'reads_json_only':True},'claim_boundary':'post-formal physical-seed robustness audit only; does not replace or upgrade SG-57 formal verdict'}
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8'); return result

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--target',type=Path,required=True); ap.add_argument('--manifest',type=Path,required=True); ap.add_argument('--record-dir',type=Path,required=True); ap.add_argument('--output',type=Path,required=True); a=ap.parse_args(); print(json.dumps(assess(target_path=a.target,manifest_path=a.manifest,record_dir=a.record_dir,output=a.output),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
