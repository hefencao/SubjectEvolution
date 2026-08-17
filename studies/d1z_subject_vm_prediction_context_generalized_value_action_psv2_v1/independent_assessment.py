from __future__ import annotations
import argparse,json,hashlib
from pathlib import Path
from se.experiments import subject_vm_prediction_context_generalized_value_action_psv2 as exp

def sha(payload): return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--project',default='.');p.add_argument('--target',required=True);p.add_argument('--input-root',required=True);p.add_argument('--output',required=True);a=p.parse_args();project=Path(a.project).resolve();target_path=Path(a.target).resolve();root=Path(a.input_root).resolve();output=Path(a.output).resolve();exp.verify_target(project=project,target=target_path);target=json.loads(target_path.read_text());par=exp.Parameters(**target['parameters']);par.validate();fixture=exp._fixture(project);failed=[];rows=[];total=0
    for idx,seed in enumerate(target['development_seeds']):
        rec=json.loads((root/f'seed_{seed}.json').read_text());digest=rec.pop('record_sha256')
        sha_ok=exp._record_sha(rec)==digest;rec['record_sha256']=digest;gates=exp._gates_from_record(rec,par);expected_pop=fixture['sources'][idx]['final_population'];actual=rec['recodings']['a0_basis']['carriers'];total+=len(actual);fixture_exact=len(actual)==len(expected_pop) and all(int(x['population_index'])==int(y['population_index']) and int(x['entity_id'])==int(y['entity_id']) and float(x['carrier_gate'])==float(y['resource0_hereditary_modulation_gate']) for x,y in zip(actual,expected_pop));all_gate=bool(sha_ok and all(gates.values()) and fixture_exact and rec['target_sha256']==target['canonical_sha256'] and int(rec['source_index'])==idx and int(rec['heldout_fold'])==idx%4)
        if not all_gate: failed.append(str(seed))
        rows.append({'seed':int(seed),'source_index':idx,'heldout_fold':int(rec['heldout_fold']),'heldout_context':rec['heldout_context'],'heldout_base_value':float(rec['heldout_base_value']),'population_count':len(actual),'fixture_exact':bool(fixture_exact),'record_sha_ok':bool(sha_ok),'gates':gates,'all_gates':all_gate})
    result={'schema':'se-subject-vm-pred-sv2-independent-assessment-v1','target_sha256':target['canonical_sha256'],'source_count':len(rows),'carrier_count':total,'failed_sources':failed,'all_gates':not failed,'sources':rows};result['assessment_sha256']=sha(result);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'all_gates':result['all_gates'],'failed_sources':failed,'carrier_count':total}))
if __name__=='__main__':main()
