"""Process-isolated orchestrator for the frozen 48-arm Selection panel."""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time
from pathlib import Path

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
from contract import CONDITIONS, PANEL_SEEDS, RESULT_SUBDIR, verify_target


def resolve_max_workers(requested: int, job_count: int) -> int:
    if requested not in (0, 16):
        raise ValueError("--max-workers must be exactly 0 (auto) or 16 (explicit cap)")
    if requested == 16:
        return min(16, job_count)
    return max(1, min(16, int(os.cpu_count() or 1), job_count))


def run_panel(*, target: Path, output_root: Path, log_dir: Path, max_workers: int) -> dict[str, int | str]:
    verify_target(project=PROJECT, target=target)
    if output_root.name != RESULT_SUBDIR: raise ValueError(f"output root must end with {RESULT_SUBDIR}")
    if output_root.exists(): raise FileExistsError("result root already exists; frozen panel is single-use")
    if log_dir.exists(): raise FileExistsError("execution log dir already exists")
    output_root.mkdir(parents=True); log_dir.mkdir(parents=True)
    jobs=[(s,c) for s in PANEL_SEEDS for c in CONDITIONS]; workers=resolve_max_workers(max_workers,len(jobs))
    pending=list(jobs); active={}; completed=[]
    def start(job):
        s,c=job; out=(log_dir/f"seed_{s}__{c}.stdout.log").open('w'); err=(log_dir/f"seed_{s}__{c}.stderr.log").open('w')
        cmd=[sys.executable,str(STUDY/'run_probe.py'),'--target',str(target),'--output-root',str(output_root),'--seed',str(s),'--condition',c]
        active[job]=(subprocess.Popen(cmd,cwd=PROJECT,stdout=out,stderr=err,text=True),out,err)
    try:
        while pending or active:
            while pending and len(active)<workers: start(pending.pop(0))
            finished=[]
            for job,(proc,out,err) in list(active.items()):
                rc=proc.poll()
                if rc is None: continue
                out.close();err.close();finished.append(job)
                if rc:
                    for oj,(op,oo,oe) in active.items():
                        if oj!=job and op.poll() is None: op.terminate()
                    for oj,(op,oo,oe) in active.items():
                        if oj==job: continue
                        try: op.wait(timeout=10)
                        except subprocess.TimeoutExpired: op.kill();op.wait()
                        if not oo.closed: oo.close()
                        if not oe.closed: oe.close()
                    raise RuntimeError(f"arm {job} failed rc={rc}; active children terminated; partials preserved")
                completed.append(job)
            for j in finished: active.pop(j,None)
            if not finished: time.sleep(0.2)
    finally:
        for job,(proc,out,err) in list(active.items()):
            if proc.poll() is None: proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill();proc.wait()
            if not out.closed: out.close()
            if not err.closed: err.close()
    partials=list(output_root.glob('_partial_seed_*'))
    reports=[output_root/f"seed_{s}__{c}"/'observation_report.json' for s,c in jobs]
    if partials or not all(p.is_file() for p in reports): raise RuntimeError("post-run completeness gate failed; assessment forbidden")
    return {"status":"raw_arms_complete_assessment_not_run","requested_max_workers":max_workers,"resolved_max_workers":workers,"completed_arms":len(completed),"arm_reports":len(reports),"partial_arms":0}


def main():
    p=argparse.ArgumentParser();p.add_argument('--target',required=True,type=Path);p.add_argument('--output-root',required=True,type=Path);p.add_argument('--log-dir',required=True,type=Path);p.add_argument('--max-workers',required=True,type=int,choices=(0,16));a=p.parse_args()
    print(json.dumps(run_panel(target=a.target.resolve(),output_root=a.output_root.resolve(),log_dir=a.log_dir.resolve(),max_workers=int(a.max_workers)),ensure_ascii=False))
if __name__=='__main__':main()
