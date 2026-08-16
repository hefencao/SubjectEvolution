"""Run SG-54 fresh SG-14 selection plus direct physical integration.

Completed records are target-SHA bound and skipped on rerun. Partial panels are
execution state only and cannot be assembled or interpreted scientifically.
"""
from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor, as_completed
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

MODULE="se.experiments.subject_vm_sg14_evolved_value_physical_integration_sg54"
STUDY=Path("studies/d1z_sg14_evolved_value_physical_attribution_integration_sg54_v1")
SEEDS=(54001,54002); PANEL=8
WORLDS=("exposure-causal","defense-causal"); RECODINGS=("rest-contained","signal-contained")
EVOLVED=("evolved-intact","evolved-causal-recall-cut","evolved-noncausal-recall-cut","evolved-plasticity-write-cut")
CONTROLS=("zero-value","controlled-intact")


def _env(project:Path):
    env=dict(os.environ); env["PYTHONPATH"]=str(project/"src"); env.setdefault("OMP_NUM_THREADS","1"); env.setdefault("MKL_NUM_THREADS","1"); return env

def _target(project:Path): return project/STUDY/"target.json"
def _selection(root:Path,seed:int): return root/"selection_records"/f"{seed}.json"
def _donor_key(seed:int,rank:int,world:str,rec:str,arm:str): return f"{seed}__d{rank:02d}__{world}__{rec}__{arm}"
def _control_key(seed:int,world:str,rec:str,arm:str): return f"{seed}__control__{world}__{rec}__{arm}"
def _physical(root:Path,key:str): return root/"physical_records"/f"{key}.json"
def _verify(project:Path):
    r=subprocess.run([sys.executable,"-m",MODULE,"verify-target","--project",str(project),"--target",str(_target(project))],cwd=project,env=_env(project),check=True,text=True,stdout=subprocess.PIPE); return json.loads(r.stdout)
def _complete(path:Path,schema:str,sha:str):
    if not path.is_file(): return False
    try: row=json.loads(path.read_text(encoding="utf-8"))
    except Exception: return False
    return row.get("schema")==schema and row.get("target_sha256")==sha

def _selection_job(project_s,root_s,seed):
    project=Path(project_s); root=Path(root_s); out=_selection(root,seed); out.parent.mkdir(parents=True,exist_ok=True); runtime=root/"runtime"/"selection"/str(seed); runtime.mkdir(parents=True,exist_ok=True); logs=root/"logs"; logs.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,"-m",MODULE,"selection-record","--project",str(project),"--target",str(_target(project)),"--seed",str(seed),"--runtime-dir",str(runtime),"--output",str(out)]
    with (logs/f"selection__{seed}.stdout.log").open("ab") as so,(logs/f"selection__{seed}.stderr.log").open("ab") as se: rc=subprocess.run(cmd,cwd=project,env=_env(project),stdout=so,stderr=se,check=False).returncode
    return ("selection",seed,int(rc))

def _donor_job(project_s,root_s,seed,rank,world,rec,arm):
    project=Path(project_s); root=Path(root_s); key=_donor_key(seed,rank,world,rec,arm); out=_physical(root,key); out.parent.mkdir(parents=True,exist_ok=True); runtime=root/"runtime"/"physical"/key; runtime.mkdir(parents=True,exist_ok=True); logs=root/"logs"; logs.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,"-m",MODULE,"donor-physical-record","--project",str(project),"--target",str(_target(project)),"--selection-record",str(_selection(root,seed)),"--donor-rank",str(rank),"--world",world,"--recoding",rec,"--arm",arm,"--runtime-dir",str(runtime),"--output",str(out)]
    with (logs/f"physical__{key}.stdout.log").open("ab") as so,(logs/f"physical__{key}.stderr.log").open("ab") as se: rc=subprocess.run(cmd,cwd=project,env=_env(project),stdout=so,stderr=se,check=False).returncode
    return ("donor",key,int(rc))

def _control_job(project_s,root_s,seed,world,rec,arm):
    project=Path(project_s); root=Path(root_s); key=_control_key(seed,world,rec,arm); out=_physical(root,key); out.parent.mkdir(parents=True,exist_ok=True); runtime=root/"runtime"/"physical"/key; runtime.mkdir(parents=True,exist_ok=True); logs=root/"logs"; logs.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,"-m",MODULE,"control-physical-record","--project",str(project),"--target",str(_target(project)),"--selection-seed",str(seed),"--world",world,"--recoding",rec,"--arm",arm,"--runtime-dir",str(runtime),"--output",str(out)]
    with (logs/f"physical__{key}.stdout.log").open("ab") as so,(logs/f"physical__{key}.stderr.log").open("ab") as se: rc=subprocess.run(cmd,cwd=project,env=_env(project),stdout=so,stderr=se,check=False).returncode
    return ("control",key,int(rc))

def _status(project:Path,root:Path):
    sha=_verify(project)["target_sha256"]
    sel=[{"seed":s,"record_complete":_complete(_selection(root,s),"se-sg54-sg14-resource0-selection-panel-record-v1",sha)} for s in SEEDS]
    phys=[]
    for s in SEEDS:
        for r in range(PANEL):
            for w in WORLDS:
                for c in RECODINGS:
                    for a in EVOLVED:
                        k=_donor_key(s,r,w,c,a); phys.append({"key":k,"record_complete":_complete(_physical(root,k),"se-sg54-sg14-resource0-physical-record-v1",sha)})
        for w in WORLDS:
            for c in RECODINGS:
                for a in CONTROLS:
                    k=_control_key(s,w,c,a); phys.append({"key":k,"record_complete":_complete(_physical(root,k),"se-sg54-sg14-resource0-physical-record-v1",sha)})
    return {"schema":"se-sg54-local-run-status-v1","target_sha256":sha,"complete_selection_records":sum(x["record_complete"] for x in sel),"expected_selection_records":len(sel),"complete_physical_records":sum(x["record_complete"] for x in phys),"expected_physical_records":len(phys),"selection_records":sel,"physical_records":phys}

def _assemble(project:Path,root:Path):
    st=_status(project,root)
    if st["complete_selection_records"]!=st["expected_selection_records"] or st["complete_physical_records"]!=st["expected_physical_records"]: raise SystemExit("SG-54 assemble requires complete frozen panel")
    subprocess.run([sys.executable,"-m",MODULE,"assemble-development","--project",str(project),"--target",str(_target(project)),"--selection-dir",str(root/"selection_records"),"--physical-dir",str(root/"physical_records"),"--output-root",str(root)],cwd=project,env=_env(project),check=True)
    (root/"local_run_status.json").write_text(json.dumps(_status(project,root),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def _run(project:Path,root:Path,selection_workers:int,physical_workers:int):
    if selection_workers<1 or physical_workers<1: raise SystemExit("worker counts must be positive")
    sha=_verify(project)["target_sha256"]; root.mkdir(parents=True,exist_ok=True); shutil.copy2(_target(project),root/"target.json")
    jobs=[s for s in SEEDS if not _complete(_selection(root,s),"se-sg54-sg14-resource0-selection-panel-record-v1",sha)]
    failures=[]
    if jobs:
        with ProcessPoolExecutor(max_workers=min(selection_workers,len(jobs))) as pool:
            fs=[pool.submit(_selection_job,str(project),str(root),s) for s in jobs]
            for f in as_completed(fs): row=f.result(); print(json.dumps(row),flush=True); failures.append(row) if row[-1] else None
    if failures: raise SystemExit(f"SG-54 selection failures: {failures}; rerun same command")
    if _status(project,root)["complete_selection_records"]!=len(SEEDS): raise SystemExit("SG-54 selection incomplete")
    donor_jobs=[]; control_jobs=[]
    for s in SEEDS:
        for r in range(PANEL):
            for w in WORLDS:
                for c in RECODINGS:
                    for a in EVOLVED:
                        k=_donor_key(s,r,w,c,a)
                        if not _complete(_physical(root,k),"se-sg54-sg14-resource0-physical-record-v1",sha): donor_jobs.append((s,r,w,c,a))
        for w in WORLDS:
            for c in RECODINGS:
                for a in CONTROLS:
                    k=_control_key(s,w,c,a)
                    if not _complete(_physical(root,k),"se-sg54-sg14-resource0-physical-record-v1",sha): control_jobs.append((s,w,c,a))
    failures=[]
    jobspec=[("d",j) for j in donor_jobs]+[("c",j) for j in control_jobs]
    if jobspec:
        with ProcessPoolExecutor(max_workers=min(physical_workers,len(jobspec))) as pool:
            fs=[]
            for typ,j in jobspec:
                fs.append(pool.submit(_donor_job if typ=="d" else _control_job,str(project),str(root),*j))
            for f in as_completed(fs): row=f.result(); print(json.dumps(row),flush=True); failures.append(row) if row[-1] else None
    (root/"local_run_status.json").write_text(json.dumps(_status(project,root),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if failures: raise SystemExit(f"SG-54 physical failures: {failures}; completed records retained")
    _assemble(project,root)

def _pack(project:Path,root:Path,output:Path|None):
    _assemble(project,root)
    if output is None: output=root.parent/f"{root.name}_final.zip"
    include=[root/"target.json",root/"development_report.json",root/"execution.json",root/"local_run_status.json"]+sorted((root/"selection_records").glob("*.json"))+sorted((root/"physical_records").glob("*.json"))+sorted((root/"logs").glob("*.log"))
    with ZipFile(output,"w",compression=ZIP_DEFLATED,compresslevel=9) as z:
        for p in include:
            if p.is_file(): z.write(p,arcname=f"{root.name}/{p.relative_to(root).as_posix()}")
    return output

def main():
    ap=argparse.ArgumentParser(description=__doc__); sub=ap.add_subparsers(dest="cmd",required=True)
    for name in ("run","status","assemble","pack-final"):
        p=sub.add_parser(name); p.add_argument("--project",type=Path,default=Path(".")); p.add_argument("--output-root",type=Path,required=True)
        if name=="run": p.add_argument("--selection-max-workers",type=int,default=2); p.add_argument("--physical-max-workers",type=int,default=24)
        if name=="pack-final": p.add_argument("--output",type=Path)
    a=ap.parse_args(); project=a.project.resolve(); root=a.output_root.resolve()
    if a.cmd=="status": print(json.dumps(_status(project,root),ensure_ascii=False,indent=2)); return
    if a.cmd=="assemble": _assemble(project,root); return
    if a.cmd=="pack-final": print(_pack(project,root,a.output)); return
    _run(project,root,a.selection_max_workers,a.physical_max_workers)
if __name__=="__main__": main()
