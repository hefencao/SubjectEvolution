from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

CHILD_WORLDS=("exposure-causal","defense-causal")
RECODINGS=("rest-contained","signal-contained")
ARMS=("intact","child-write-cut")


def main() -> None:
    ap=argparse.ArgumentParser(description="SG-45 formal fresh-process operator")
    ap.add_argument("--project",type=Path,default=Path(".")); ap.add_argument("--target",type=Path,required=True); ap.add_argument("--output-root",type=Path,required=True); ap.add_argument("--max-workers",type=int,required=True)
    args=ap.parse_args()
    if args.max_workers<=0: raise ValueError("--max-workers must be positive")
    project=args.project.resolve(); target=args.target.resolve(); out=args.output_root.resolve()
    if out.exists() and any(out.iterdir()): raise RuntimeError("SG-45 formal requires empty output-root; direct full rerun only")
    (out/"records").mkdir(parents=True,exist_ok=True); (out/"logs").mkdir(parents=True,exist_ok=True)
    env=dict(os.environ); env["PYTHONPATH"]=str(project/"src")+(os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    module="se.experiments.subject_vm_attribution_learning_inheritance_formal_sg45"
    subprocess.run([sys.executable,"-m",module,"verify-target","--project",str(project),"--target",str(target)],cwd=project,env=env,check=True)
    payload=json.loads(target.read_text(encoding="utf-8"))
    tasks=[(int(seed),world,recoding,arm) for seed in payload["formal_seeds"] for world in CHILD_WORLDS for recoding in RECODINGS for arm in ARMS]
    scratch=Path(tempfile.mkdtemp(prefix="sg45-formal-")); active=[]; cursor=0
    try:
        while cursor<len(tasks) or active:
            while cursor<len(tasks) and len(active)<args.max_workers:
                seed,world,recoding,arm=tasks[cursor]; cursor+=1
                key=f"{seed}__{world}__{recoding}__{arm}"; output=out/"records"/f"{key}.json"; log=out/"logs"/f"{key}.stderr.log"; runtime=scratch/key
                if runtime.exists(): shutil.rmtree(runtime)
                logh=log.open("w",encoding="utf-8")
                cmd=[sys.executable,"-m",module,"run-record","--project",str(project),"--target",str(target),"--seed",str(seed),"--child-world",world,"--recoding",recoding,"--arm",arm,"--runtime-dir",str(runtime),"--output",str(output)]
                proc=subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=logh,text=True)
                active.append((key,proc,logh,log))
            remain=[]
            for key,proc,logh,log in active:
                rc=proc.poll()
                if rc is None: remain.append((key,proc,logh,log)); continue
                logh.close()
                if rc!=0: raise RuntimeError(f"SG-45 formal record failed {key}: {log.read_text(encoding='utf-8')[-4000:]}")
            active=remain
            if active: time.sleep(0.05)
    finally:
        for _key,proc,logh,_log in active:
            if proc.poll() is None: proc.kill()
            logh.close()
        shutil.rmtree(scratch,ignore_errors=True)
    subprocess.run([sys.executable,"-m",module,"assemble-formal","--project",str(project),"--target",str(target),"--record-dir",str(out/"records"),"--output-root",str(out)],cwd=project,env=env,check=True)


if __name__=="__main__": main()
