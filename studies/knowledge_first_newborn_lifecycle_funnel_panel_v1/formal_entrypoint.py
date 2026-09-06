from __future__ import annotations
import argparse,json
from studies.knowledge_first_newborn_lifecycle_funnel_panel_v1.contract import MAX_WORKERS,PANEL_SEEDS,RESULT_ROOT,TARGET_PATH,verify_preexec,verify_target
from studies.knowledge_first_newborn_lifecycle_funnel_panel_v1.run_panel import run_sources
def run_panel(*,max_workers:int):
 verification=verify_preexec(TARGET_PATH);target=json.loads(TARGET_PATH.read_text());jobs=[(int(seed),panel) for panel,seeds in PANEL_SEEDS.items() for seed in seeds];result=run_sources(jobs=jobs,result_root=RESULT_ROOT,max_workers=max_workers,target_sha256=target['canonical_sha256']);return {**result,'target_verification':verification}
def main():
 p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--validate-only',action='store_true');g.add_argument('--run-panel',action='store_true');p.add_argument('--max-workers',type=int,default=MAX_WORKERS);a=p.parse_args()
 if not 1<=a.max_workers<=MAX_WORKERS:raise SystemExit(f'--max-workers must be within1..{MAX_WORKERS}')
 if a.validate_only:print(json.dumps(verify_preexec(TARGET_PATH),sort_keys=True));return
 print(json.dumps(run_panel(max_workers=a.max_workers),sort_keys=True))
if __name__=='__main__':main()
