from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def main() -> None:
    parser=argparse.ArgumentParser(description="SG-50 fresh-process functional-supply development operator")
    parser.add_argument("--project",type=Path,default=Path("."))
    parser.add_argument("--output-root",type=Path,required=True)
    parser.add_argument("--max-workers",type=int,required=True)
    args=parser.parse_args()
    project=args.project.resolve();output=args.output_root.resolve()
    if args.max_workers<=0: raise ValueError("--max-workers must be positive")
    if output.exists() and any(output.iterdir()):
        raise RuntimeError("SG-50 output-root must be empty; remove it and run the full 36-record panel fresh")
    (output/"records").mkdir(parents=True,exist_ok=True);(output/"logs").mkdir(parents=True,exist_ok=True)
    tasks=[]
    for source,trait,ecology in ((50001,50101,50201),(50002,50102,50202)):
        for variant in range(8):
            for mode in ("identity","zero-content-control"):
                tasks.append((f"{source}__trait__v{variant}__{mode}",[
                    "run-trait","--source-seed",str(source),"--trait-seed",str(trait),"--variant",str(variant),"--thought-mode",mode,
                ]))
        for mode in ("identity","zero-content-control"):
            tasks.append((f"{source}__ecology__{mode}",[
                "run-ecology","--source-seed",str(source),"--ecology-seed",str(ecology),"--thought-mode",mode,
            ]))
    env=dict(os.environ);env["PYTHONPATH"]=str(project/"src")+(os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    active=[];cursor=0
    while cursor<len(tasks) or active:
        while cursor<len(tasks) and len(active)<args.max_workers:
            key,tail=tasks[cursor];cursor+=1
            scratch=Path(tempfile.mkdtemp(prefix=f"sg50_{key[:24]}_"))
            log=(output/"logs"/f"{key}.stderr.log").open("w",encoding="utf-8")
            cmd=[sys.executable,"-m","se.experiments.subject_vm_f1_local_functional_mechanism_supply_sg50",*tail,"--runtime-root",str(scratch),"--output",str(output/"records"/f"{key}.json")]
            proc=subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=log,text=True)
            active.append((key,proc,log,scratch))
        remaining=[]
        for key,proc,log,scratch in active:
            rc=proc.poll()
            if rc is None:
                remaining.append((key,proc,log,scratch));continue
            log.close();shutil.rmtree(scratch,ignore_errors=True)
            if rc!=0:
                tail=(output/"logs"/f"{key}.stderr.log").read_text(encoding="utf-8",errors="replace")[-4000:]
                raise RuntimeError(f"SG-50 worker failed {key}: {tail}")
        active=remaining
        if active: time.sleep(0.05)
    completed=list((output/"records").glob("*.json"))
    if len(completed)!=36: raise RuntimeError(f"SG-50 expected 36 completed records, found {len(completed)}")
    cmd=[sys.executable,"-m","se.experiments.subject_vm_f1_local_functional_mechanism_supply_sg50","assemble","--record-dir",str(output/"records"),"--output-root",str(output)]
    subprocess.run(cmd,cwd=project,env=env,check=True,stdout=subprocess.DEVNULL)


if __name__=="__main__": main()
