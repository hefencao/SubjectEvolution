from __future__ import annotations
import argparse, importlib.util, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("pred_goal_pc1_contract", HERE / "contract.py")
if SPEC is None or SPEC.loader is None: raise RuntimeError("cannot load PRED-GOAL-PC1 contract")
contract = importlib.util.module_from_spec(SPEC); sys.modules[SPEC.name] = contract; SPEC.loader.exec_module(contract)
from se.experiments.subject_vm_short_paired_study import _write_json


def main() -> None:
    ap=argparse.ArgumentParser(); ap.add_argument('--project',default='.'); ap.add_argument('--target',required=True); ap.add_argument('--output-root',required=True); ap.add_argument('--max-workers',type=int,required=True); a=ap.parse_args()
    project=Path(a.project).resolve(); target=Path(a.target); target=target if target.is_absolute() else project/target; out=Path(a.output_root); out=out if out.is_absolute() else project/out
    if out.exists(): raise FileExistsError(f'PRED-GOAL-PC1 requires fresh empty output root: {out}')
    out.mkdir(parents=True,exist_ok=False); raw=out/'raw'; raw.mkdir(); verified=contract.verify_target(project=project,target=target); target_sha=verified['target_sha256']
    def one(seed:int):
        r=contract.run_record(seed=seed,target_sha256=target_sha); _write_json(raw/f'seed_{seed}.json',r); return seed,r['assessment']['status']
    with ThreadPoolExecutor(max_workers=max(1,int(a.max_workers))) as ex: results=list(ex.map(one,contract.DEVELOPMENT_SEEDS))
    report=contract.assemble(project=project,target=target,raw_root=raw,output=out/'development_report.json')
    print(json.dumps({'target':verified,'results':results,'all_supported':report['all_supported'],'report':str(out/'development_report.json')},ensure_ascii=False))
if __name__=='__main__': main()
