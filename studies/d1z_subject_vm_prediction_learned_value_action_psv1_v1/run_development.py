from __future__ import annotations
import argparse,json
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from se.experiments import subject_vm_prediction_learned_value_action_psv1 as exp

def main():
    p=argparse.ArgumentParser();p.add_argument('--project',default='.');p.add_argument('--target',required=True);p.add_argument('--output-root',required=True);p.add_argument('--max-workers',type=int,required=True);a=p.parse_args()
    project=Path(a.project).resolve(); target_path=Path(a.target).resolve(); out=Path(a.output_root).resolve(); raw=out/'raw'; raw.mkdir(parents=True,exist_ok=True)
    exp.verify_target(project=project,target=target_path); target=json.loads(target_path.read_text())
    def one(seed):
        rec=exp.run_record(project=project,seed=int(seed),target=target); path=raw/f'seed_{seed}.json'; path.write_text(json.dumps(rec,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'); return int(seed)
    with ThreadPoolExecutor(max_workers=a.max_workers) as pool:
        fut=[pool.submit(one,s) for s in target['development_seeds']]
        for f in as_completed(fut): print(json.dumps({'completed_seed':f.result()}),flush=True)
    report=exp.assemble(target=target_path,input_root=raw,output=out/'development_report.json');print(json.dumps({'all_supported':report['all_supported'],'supported_sources':report['supported_sources']}))
if __name__=='__main__':main()
