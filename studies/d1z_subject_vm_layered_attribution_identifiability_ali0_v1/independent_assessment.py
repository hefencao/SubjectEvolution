#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
SEEDS=(73201,73202,73203,73204)
WORLDS=('exposure-causal','defense-causal')
RECODINGS=('rest-contained','signal-contained')
ARMS=('intact','causal-recall-cut','noncausal-recall-cut','internal-eligibility-cut','zero-value','plasticity-write-cut')
STAGES=('stage-a','stage-b')

def canonical(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def assess(records,target):
    p=target['parameters']; by={(r['world'],r['recoding'],r['arm']):r for r in records}; gates={}; recoding_rows={}
    for recoding in RECODINGS:
        intact={w:by[(w,recoding,'intact')] for w in WORLDS}
        controls={w:{a:by[(w,recoding,a)] for a in ARMS if a!='intact'} for w in WORLDS}
        world_gates={}
        for world in WORLDS:
            r=intact[world]; c=controls[world]
            wg={
              'microstep_exact':bool(r['microstep_exact']),
              'pre_delayed_write_exact':bool(r['pre_delayed_write_exact'] and float(r['max_pre_delayed_write_l1'])==0.0),
              'pair_action_exposure':float(r['pair_action_fraction'])>=float(p['pair_action_fraction_floor']),
              'causal_physical_floor':float(r['causal_contained_gain'])>=float(p['causal_physical_gain_floor']),
              'causal_combined_floor':float(r['causal_combined_alignment'])>=float(p['causal_combined_alignment_floor']),
              'internal_depth_participates':abs(float(r['causal_internal_alignment']))>1e-12,
              'causal_recall_cut_collapses':abs(float(c['causal-recall-cut']['causal_contained_gain']))<=float(p['control_gain_abs_ceiling']) and abs(float(c['causal-recall-cut']['causal_combined_alignment']))<=1e-12,
              'other_stage_cut_preserves':float(c['noncausal-recall-cut']['causal_contained_gain'])>=float(p['causal_physical_gain_floor']) and float(c['noncausal-recall-cut']['causal_combined_alignment'])>=float(p['causal_combined_alignment_floor']),
              'zero_value_collapses':abs(float(c['zero-value']['causal_combined_alignment']))<=1e-12,
              'write_cut_collapses':abs(float(c['plasticity-write-cut']['causal_combined_alignment']))<=1e-12,
              'internal_cut_isolates_internal':abs(float(c['internal-eligibility-cut']['causal_internal_alignment']))<=1e-12 and abs(float(c['internal-eligibility-cut']['causal_ordinary_alignment']))>0.0,
              'depth_ablation_observer_present':bool(r['ablations'] and all(np.isfinite(r['ablations'][stage][ab]['effect']) for stage in STAGES for ab in ('ordinary','internal','both'))),
              'depth_ablation_microstep_exact':bool(all(r['ablations'][stage][ab]['microstep_exact'] for stage in STAGES for ab in ('ordinary','internal','both'))),
            }
            world_gates[world]=wg
            for k,v in wg.items(): gates[f'{recoding}|{world}|{k}']=bool(v)
        exposure=intact['exposure-causal']; defense=intact['defense-causal']
        ordinary=float(exposure['ordinary_alignment']['stage-a']-defense['ordinary_alignment']['stage-a'] + defense['ordinary_alignment']['stage-b']-exposure['ordinary_alignment']['stage-b'])
        internal=float(exposure['internal_alignment']['stage-a']-defense['internal_alignment']['stage-a'] + defense['internal_alignment']['stage-b']-exposure['internal_alignment']['stage-b'])
        combined=float(exposure['combined_alignment']['stage-a']-defense['combined_alignment']['stage-a'] + defense['combined_alignment']['stage-b']-exposure['combined_alignment']['stage-b'])
        physical=float(exposure['contained_gain']['stage-a']-defense['contained_gain']['stage-a'] + defense['contained_gain']['stage-b']-exposure['contained_gain']['stage-b'])
        gates[f'{recoding}|combined_reweight_positive']=combined>0.0
        gates[f'{recoding}|physical_reweight_positive']=physical>0.0
        recoding_rows[recoding]={'world_gates':world_gates,'ordinary_reweight':ordinary,'internal_reweight':internal,'combined_reweight':combined,'physical_reweight':physical,'depth_ablation_effects':{w:intact[w]['ablations'] for w in WORLDS}}
    return {'gates':gates,'supported':all(gates.values()),'recodings':recoding_rows}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--target',type=Path,required=True); ap.add_argument('--raw-root',type=Path,required=True); ap.add_argument('--output',type=Path,required=True); a=ap.parse_args()
    target=json.loads(a.target.read_text()); rows=[]
    for seed in SEEDS:
        records=[]
        for p in sorted(a.raw_root.glob(f'{seed}__*.json')):
            r=json.loads(p.read_text()); d=r.pop('record_sha256'); assert canonical(r)==d; r['record_sha256']=d; assert r['target_sha256']==target['canonical_sha256']; records.append(r)
        assert len(records)==24
        x=assess(records,target); rows.append({'seed':seed,'supported':bool(x['supported']),'gates':x['gates'],'recodings':x['recodings']})
    out={'schema':'se-subject-vm-attr-li0-independent-assessment-v1','target_sha256':target['canonical_sha256'],'source_count':4,'supported_source_count':sum(int(x['supported']) for x in rows),'all_gates':all(x['supported'] for x in rows),'sources':rows}
    a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n'); print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__': main()
