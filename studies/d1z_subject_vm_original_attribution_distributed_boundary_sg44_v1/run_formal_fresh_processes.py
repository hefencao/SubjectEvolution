from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

WORLDS=("exposure-causal","defense-causal")
RECODINGS=("rest-contained","signal-contained")
ARMS=("intact","causal-recall-cut","noncausal-recall-cut","zero-value","plasticity-write-cut")


def main() -> None:
    parser=argparse.ArgumentParser(description="SG-44 distributed attribution formal fresh-process operator")
    parser.add_argument("--project",type=Path,default=Path("."))
    parser.add_argument("--target",type=Path,required=True)
    parser.add_argument("--output-root",type=Path,required=True)
    parser.add_argument("--max-workers",type=int,required=True)
    args=parser.parse_args()
    if args.max_workers<=0: raise ValueError("--max-workers must be positive")
    project=args.project.resolve(); target=args.target.resolve(); out=args.output_root.resolve()
    if out.exists() and any(out.iterdir()): raise RuntimeError("SG-44 requires an empty output-root; direct full rerun only")
    (out/"records").mkdir(parents=True,exist_ok=True); (out/"logs").mkdir(parents=True,exist_ok=True)
    env=dict(os.environ); env["PYTHONPATH"]=str(project/"src")+(os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    subprocess.run([sys.executable,"-m","se.experiments.subject_vm_original_attribution_distributed_boundary_sg44","verify-target","--project",str(project),"--target",str(target)],cwd=project,env=env,check=True)
    payload=json.loads(target.read_text(encoding="utf-8"))
    tasks=[(int(seed),world,recoding,arm) for seed in payload["formal_seeds"] for world in WORLDS for recoding in RECODINGS for arm in ARMS]
    scratch=Path(tempfile.mkdtemp(prefix="sg44-formal-"))
    active=[]; cursor=0
    try:
        while cursor<len(tasks) or active:
            while cursor<len(tasks) and len(active)<args.max_workers:
                seed,world,recoding,arm=tasks[cursor]; cursor+=1
                key=f"{seed}__{world}__{recoding}__{arm}"; output=out/"records"/f"{key}.json"; log=out/"logs"/f"{key}.stderr.log"; runtime=scratch/key
                if runtime.exists(): shutil.rmtree(runtime)
                logh=log.open("w",encoding="utf-8")
                cmd=[sys.executable,"-m","se.experiments.subject_vm_original_attribution_distributed_boundary_sg44","run-record","--project",str(project),"--target",str(target),"--seed",str(seed),"--world",world,"--recoding",recoding,"--arm",arm,"--runtime-dir",str(runtime),"--output",str(output)]
                proc=subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=logh,text=True)
                active.append((key,proc,logh,log))
            remain=[]
            for key,proc,logh,log in active:
                rc=proc.poll()
                if rc is None: remain.append((key,proc,logh,log)); continue
                logh.close()
                if rc!=0: raise RuntimeError(f"SG-44 formal record failed {key}: {log.read_text(encoding='utf-8')[-4000:]}")
            active=remain
            if active: time.sleep(0.05)
    finally:
        for _key,proc,logh,_log in active:
            if proc.poll() is None: proc.kill()
            logh.close()
        shutil.rmtree(scratch,ignore_errors=True)
    subprocess.run([sys.executable,"-m","se.experiments.subject_vm_original_attribution_distributed_boundary_sg44","assemble-formal","--project",str(project),"--target",str(target),"--record-dir",str(out/"records"),"--output-root",str(out)],cwd=project,env=env,check=True)

if __name__=="__main__": main()
