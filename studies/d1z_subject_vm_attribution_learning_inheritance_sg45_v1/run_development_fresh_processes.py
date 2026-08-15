from __future__ import annotations
import argparse, os, shutil, subprocess, sys, time
from pathlib import Path

SEEDS=(45001,45002)
WORLDS=("exposure-causal","defense-causal")
RECODINGS=("rest-contained","signal-contained")
ARMS=("intact","child-write-cut")

def main()->None:
    ap=argparse.ArgumentParser(description="SG-45 direct full development runner")
    ap.add_argument("--project",type=Path,default=Path(".")); ap.add_argument("--output-root",type=Path,required=True); ap.add_argument("--max-workers",type=int,required=True)
    args=ap.parse_args(); project=args.project.resolve(); out=args.output_root.resolve()
    if args.max_workers<=0: raise ValueError("--max-workers must be positive")
    recdir=out/"records"; logs=out/"logs"; scratch=Path(os.environ.get("TMPDIR","/tmp"))/"subject_evolution_sg45_runtime"
    recdir.mkdir(parents=True,exist_ok=True); logs.mkdir(parents=True,exist_ok=True); scratch.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ); env["PYTHONPATH"]=str(project/"src")+(os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    tasks=[(s,w,r,a) for s in SEEDS for w in WORLDS for r in RECODINGS for a in ARMS]
    active=[]; cursor=0
    while cursor<len(tasks) or active:
        while cursor<len(tasks) and len(active)<args.max_workers:
            seed,world,rec,arm=tasks[cursor]; cursor+=1; key=f"{seed}__{world}__{rec}__{arm}"; dest=recdir/f"{key}.json"; rt=scratch/key
            if dest.exists(): continue
            if rt.exists(): shutil.rmtree(rt)
            log=(logs/f"{key}.stderr.log").open("w",encoding="utf-8")
            cmd=[sys.executable,"-m","se.experiments.subject_vm_attribution_learning_inheritance_sg45","run-record","--seed",str(seed),"--child-world",world,"--recoding",rec,"--arm",arm,"--output",str(dest),"--runtime-dir",str(rt)]
            active.append((key,subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=log,text=True),log))
        pending=[]
        for key,proc,log in active:
            rc=proc.poll()
            if rc is None: pending.append((key,proc,log)); continue
            log.close()
            if rc!=0:
                tail=(logs/f"{key}.stderr.log").read_text(encoding="utf-8",errors="replace")[-4000:]
                raise RuntimeError(f"SG-45 record failed {key}: {tail}")
        active=pending
        if active: time.sleep(0.05)
    subprocess.run([sys.executable,"-m","se.experiments.subject_vm_attribution_learning_inheritance_sg45","assemble","--record-dir",str(recdir),"--output",str(out/"development_report.json")],cwd=project,env=env,check=True)

if __name__=="__main__": main()
