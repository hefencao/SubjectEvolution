from __future__ import annotations
import argparse, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

SEEDS=(43101,43102)
WORLDS=("exposure-causal","defense-causal")
RECODINGS=("rest-contained","signal-contained")
SCHEMES=("fixed-step","inverse-sqrt-feedback-count","zero-target-eligibility-counterevidence")


def main() -> None:
    parser=argparse.ArgumentParser(description="SG-43 direct fresh-process development runner")
    parser.add_argument("--project",type=Path,default=Path("."))
    parser.add_argument("--output-root",type=Path,required=True)
    parser.add_argument("--max-workers",type=int,required=True)
    args=parser.parse_args()
    if args.max_workers <= 0: raise ValueError("--max-workers must be positive")
    project=args.project.resolve(); out=args.output_root.resolve()
    if out.exists() and any(out.iterdir()):
        raise RuntimeError("SG-43 runner requires an empty output-root; rm -rf it for a direct full rerun")
    (out/"records").mkdir(parents=True,exist_ok=True); (out/"logs").mkdir(parents=True,exist_ok=True)
    env=dict(os.environ); env["PYTHONPATH"]=str(project/"src")+(os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    scratch_root=Path(tempfile.mkdtemp(prefix="subject_evolution_sg43_"))
    tasks=[(seed,world,rec,scheme) for seed in SEEDS for world in WORLDS for rec in RECODINGS for scheme in SCHEMES]
    active=[]; cursor=0
    try:
        while cursor < len(tasks) or active:
            while cursor < len(tasks) and len(active) < args.max_workers:
                seed,world,rec,scheme=tasks[cursor]; cursor+=1
                key=f"{seed}__{world}__{rec}__{scheme}"
                record=out/"records"/f"{key}.json"
                runtime=scratch_root/key
                log_path=out/"logs"/f"{key}.stderr.log"
                log_handle=log_path.open("w",encoding="utf-8")
                cmd=[sys.executable,"-m","se.experiments.subject_vm_original_attribution_zero_target_counterevidence_sg43",
                     "run-record","--seed",str(seed),"--world",world,"--recoding",rec,"--scheme",scheme,
                     "--output",str(record),"--runtime-dir",str(runtime)]
                proc=subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=log_handle,text=True)
                active.append((key,proc,log_handle,log_path,runtime))
            remaining=[]
            for key,proc,log_handle,log_path,runtime in active:
                rc=proc.poll()
                if rc is None:
                    remaining.append((key,proc,log_handle,log_path,runtime)); continue
                log_handle.close(); shutil.rmtree(runtime,ignore_errors=True)
                if rc != 0:
                    tail=log_path.read_text(encoding="utf-8",errors="replace")[-5000:]
                    raise RuntimeError(f"SG-43 record failed {key}: {tail}")
            active=remaining
            if active: time.sleep(0.05)
        assemble=[sys.executable,"-m","se.experiments.subject_vm_original_attribution_zero_target_counterevidence_sg43",
                  "assemble-development","--record-dir",str(out/"records"),"--output",str(out/"development_report.json")]
        subprocess.run(assemble,cwd=project,env=env,check=True)
    finally:
        for _key,proc,log_handle,_log_path,runtime in active:
            if proc.poll() is None: proc.terminate()
            log_handle.close(); shutil.rmtree(runtime,ignore_errors=True)
        shutil.rmtree(scratch_root,ignore_errors=True)

if __name__ == "__main__": main()
