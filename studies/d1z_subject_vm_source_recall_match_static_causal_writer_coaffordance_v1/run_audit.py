from __future__ import annotations
import argparse,json
from pathlib import Path
from contract import FRESH_SEEDS, PROJECT, RESULT_ROOT, RESULT_SCHEMA, STUDY_ID, candidate_supply, canonical_sha256, verify_target

def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument('--target',type=Path,default=Path(__file__).resolve().parent/'target.json'); ap.add_argument('--output-root',type=Path,default=Path(RESULT_ROOT)); args=ap.parse_args()
    verify_target(project=PROJECT,target=args.target)
    if args.output_root.exists(): raise FileExistsError(f"single-use result root already exists: {args.output_root}")
    result={"schema":RESULT_SCHEMA,"study_id":STUDY_ID,"simulation_runs":0,"simulation_step_calls":0,"panels":{k:candidate_supply(v) for k,v in FRESH_SEEDS.items()},"selection_qualification":False,"V7_authorized":False}
    result["both_panels_have_primary_supply"]=all(result["panels"][k]["static_causal_writer_coaffordance_count"]>0 for k in FRESH_SEEDS)
    result["both_panels_have_policy_sidecar_supply"]=all(result["panels"][k]["static_causal_policy_writer_coaffordance_count"]>0 for k in FRESH_SEEDS)
    result["canonical_sha256"]=canonical_sha256(result)
    args.output_root.mkdir(parents=True,exist_ok=False); (args.output_root/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({"result":str(args.output_root/'result.json'),"canonical_sha256":result["canonical_sha256"]},ensure_ascii=False))
    return 0
if __name__=='__main__': raise SystemExit(main())
