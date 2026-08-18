from __future__ import annotations
import argparse, json
from pathlib import Path
from se.experiments import subject_vm_prediction_ordinary_experience_poe0 as exp
from se.experiments.subject_vm_short_paired_study import _write_json

def assess(target:Path,raw_root:Path):
    td=json.loads(target.read_text(encoding="utf-8")); rows=[]
    for seed in td["development_seeds"]:
        r=json.loads((raw_root/f"seed_{seed}.json").read_text(encoding="utf-8")); digest=r.pop("record_sha256"); sha_ok=exp._record_sha(r)==digest; r["record_sha256"]=digest
        independent=exp.assess_record(r); rows.append({"seed":seed,"record_sha_ok":sha_ok,"target_sha_ok":r["target_sha256"]==td["canonical_sha256"],"assessment":independent,"supported":bool(sha_ok and r["target_sha256"]==td["canonical_sha256"] and independent["supported"])})
    return {"schema":"se-subject-vm-pred-oe0-independent-assessment-v1","stage":exp.STAGE,"target_sha256":td["canonical_sha256"],"source_count":len(rows),"supported_source_count":sum(x["supported"] for x in rows),"all_gates":all(x["supported"] for x in rows),"rows":rows,"claim_boundary":exp.target_payload()["claim_boundary"]}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--target",type=Path,required=True); ap.add_argument("--raw-root",type=Path,required=True); ap.add_argument("--output",type=Path,required=True); a=ap.parse_args(); result=assess(a.target.resolve(),a.raw_root.resolve()); _write_json(a.output.resolve(),result); print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
