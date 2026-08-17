from __future__ import annotations
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from se.experiments import subject_vm_prediction_learned_value_action_psv1 as exp

def sha(payload): return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--project',default='.');p.add_argument('--target',required=True);p.add_argument('--input-root',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    project=Path(a.project).resolve();target_path=Path(a.target).resolve();root=Path(a.input_root).resolve();output=Path(a.output).resolve();exp.verify_target(project=project,target=target_path);target=json.loads(target_path.read_text());par=exp.Parameters(**target['parameters']);par.validate();fixture=exp._fixture(project)
    failed=[];rows=[];total=0
    for idx,seed in enumerate(target['development_seeds']):
        rec=json.loads((root/f'seed_{seed}.json').read_text());digest=rec.pop('record_sha256')
        if exp._record_sha(rec)!=digest: failed.append(f'{seed}:record-sha')
        rec['record_sha256']=digest
        gates=exp._gates_from_record(rec,par)
        expected_pop=fixture['sources'][idx]['final_population']; actual=rec['recodings']['a0_plus']['carriers']; total+=len(actual)
        fixture_exact=len(actual)==len(expected_pop) and all(int(a['population_index'])==int(b['population_index']) and int(a['entity_id'])==int(b['entity_id']) and abs(float(a['carrier_gate'])-float(b['resource0_hereditary_modulation_gate']))<=0 for a,b in zip(actual,expected_pop))
        all_gate=bool(all(gates.values()) and fixture_exact and rec['target_sha256']==target['canonical_sha256'] and int(rec['source_index'])==idx)
        if not all_gate: failed.append(str(seed))
        rows.append({'seed':int(seed),'source_index':idx,'population_count':len(actual),'fixture_exact':bool(fixture_exact),'gates':gates,'all_gates':all_gate})
    result={'schema':'se-subject-vm-pred-sv1-independent-assessment-v1','target_sha256':target['canonical_sha256'],'source_count':len(rows),'carrier_count':total,'failed_sources':failed,'all_gates':not failed,'sources':rows};result['assessment_sha256']=sha(result);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'all_gates':result['all_gates'],'failed_sources':failed,'carrier_count':total}))
if __name__=='__main__':main()
