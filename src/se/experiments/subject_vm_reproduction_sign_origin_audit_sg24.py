"""SG-24 observer-only sign audit of frozen SG-19 second-locus origins."""
from __future__ import annotations
from pathlib import Path
from typing import Any
import argparse, json
import numpy as np

SCHEMA="se-subject-vm-reproduction-sign-origin-audit-sg24-v1"
STATUS="OBSERVER-ATTRIBUTION-INSUFFICIENT-REPRODUCTION-SIGN-RESOLUTION"
SG19_TARGET_SCHEMA="se-subject-vm-denovo-context-joint-value-formation-sg19-target-v1"
SG19_SOURCE_SCHEMA="se-subject-vm-denovo-context-joint-value-formation-sg19-source-v1"
SG19_ASSESSMENT_SCHEMA="se-subject-vm-denovo-context-joint-value-formation-sg19-assessment-v1"
EPS=1e-7

def _stats(records:list[dict[str,Any]])->dict[str,Any]:
    desc=np.asarray([int(r['final_alive_descendants']) for r in records],dtype=np.int64)
    ticks=np.asarray([int(r['tick']) for r in records],dtype=np.int64)
    gates=np.asarray([abs(float(r['gate'])) for r in records],dtype=np.float64)
    return {'origin_count':len(records),'origins_with_final_alive_descendants':int(np.count_nonzero(desc>0)) if desc.size else 0,'persistence_fraction':float(np.mean(desc>0)) if desc.size else 0.0,'total_final_alive_descendants':int(desc.sum()) if desc.size else 0,'mean_final_alive_descendants_per_origin':float(desc.mean()) if desc.size else 0.0,'mean_origin_tick':float(ticks.mean()) if ticks.size else None,'median_origin_tick':float(np.median(ticks)) if ticks.size else None,'mean_abs_gate':float(gates.mean()) if gates.size else None}

def audit(*,target_path:str|Path,formal_assessment_path:str|Path,source_dir:str|Path,output:str|Path)->dict[str,Any]:
    target=json.loads(Path(target_path).read_text(encoding='utf-8')); assessment=json.loads(Path(formal_assessment_path).read_text(encoding='utf-8'))
    if target.get('schema')!=SG19_TARGET_SCHEMA: raise ValueError('SG-24 expected frozen SG-19 target')
    if assessment.get('schema')!=SG19_ASSESSMENT_SCHEMA or not assessment.get('formal'): raise ValueError('SG-24 expected frozen SG-19 formal assessment')
    if not assessment.get('exposure_qualified'): raise ValueError('SG-24 requires the frozen SG-19 pooled exposure-qualified panel')
    seeds=[int(v) for v in target['formal_seeds']]; per_source=[]; pooled={'positive':[],'negative':[]}; source_count_any=source_count_mixed=0
    route_counts={'acquisition-positive-first':0,'reproduction-positive-first':0}; root=Path(source_dir)
    for seed in seeds:
        p=root/f'source_{seed}.json'; src=json.loads(p.read_text(encoding='utf-8'))
        if src.get('schema')!=SG19_SOURCE_SCHEMA or int(src.get('seed',-1))!=seed: raise ValueError(f'SG-24 SG-19 source identity mismatch: {p}')
        origins=src['arms']['de-novo-intact']['joint_origin_branch_selection']['origins']; rows=[]
        for origin in origins:
            route=str(origin['route']); route_counts[route]=route_counts.get(route,0)+1
            if route!='acquisition-positive-first': continue
            gate=float(origin['origin_gate_vector'][1]); sign='positive' if gate>EPS else 'negative' if gate<-EPS else 'zero'
            if sign=='zero': continue
            rec={'origin_entity_id':int(origin['origin_entity_id']),'tick':int(origin['tick']),'gate':gate,'sign':sign,'final_alive_descendants':int(origin['final_alive_descendants'])}
            rows.append(rec); pooled[sign].append(rec)
        pos=[r for r in rows if r['sign']=='positive']; neg=[r for r in rows if r['sign']=='negative']
        if rows: source_count_any+=1
        if pos and neg: source_count_mixed+=1
        per_source.append({'seed':seed,'reproduction_second_locus_origin_count':len(rows),'positive':_stats(pos),'negative':_stats(neg),'paired_sign_contrast_available':bool(pos and neg)})
    out={'schema':SCHEMA,'status':STATUS,'observer_only':True,'qualified_capability_claim':False,'sg19_formal_seed_count':len(seeds),'sg19_pooled_exposure_qualified':True,'reproduction_second_locus_sources_with_any_origin':source_count_any,'reproduction_second_locus_sources_with_both_signs':source_count_mixed,'pooled':{'positive':_stats(pooled['positive']),'negative':_stats(pooled['negative'])},'route_counts_all_joint_origins':route_counts,'per_source':per_source,'interpretation_boundary':'SG-19 pooled second-locus exposure is sufficient for its preregistered joint gate, but sign-resolved lineage attribution is cross-source sparse; pooled descendant summaries cannot privilege either sign because origin timing, magnitude, and source composition differ.','next_component_boundary':'If sign identifiability is tested causally, use controlled-value middleware with a mutation-like rare focal lineage against a neutral resident background; do not use equal-frequency sign groups or a write-cut that also removes acquisition learning.','shared_runtime_changed':False}
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8'); return out

def main()->None:
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True); ap.add_argument('--formal-assessment',required=True); ap.add_argument('--source-dir',required=True); ap.add_argument('--output',required=True); a=ap.parse_args()
    print(json.dumps(audit(target_path=a.target,formal_assessment_path=a.formal_assessment,source_dir=a.source_dir,output=a.output),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
