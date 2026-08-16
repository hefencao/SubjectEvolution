#!/usr/bin/env python3
"""Run/resume SG-53 selection donors, then original physical attribution integration."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile

MODULE = "se.experiments.subject_vm_evolved_value_physical_attribution_integration_sg53"
STUDY = "studies/d1z_evolved_value_physical_attribution_integration_sg53_v1"
SELECTION_SEEDS = (53001, 53002)
SELECTION_RECODINGS = ("rest-contained", "signal-contained")
PHYSICAL_SEED_MAP = {(53001,"rest-contained"):53101,(53001,"signal-contained"):53102,(53002,"rest-contained"):53103,(53002,"signal-contained"):53104}
WORLDS = ("exposure-causal", "defense-causal")
PHYSICAL_RECODINGS = ("rest-contained", "signal-contained")
ARMS = ("evolved-intact","evolved-causal-recall-cut","evolved-noncausal-recall-cut","evolved-plasticity-write-cut","zero-value","controlled-intact")


def _env(project: Path) -> dict[str,str]:
    env=dict(os.environ); env["PYTHONPATH"]=str(project/"src"); env.setdefault("OMP_NUM_THREADS","1"); env.setdefault("MKL_NUM_THREADS","1"); return env

def _target(project: Path)->Path: return project/STUDY/"target.json"
def _selection(root:Path,seed:int,recoding:str)->Path: return root/"selection_records"/f"{seed}__{recoding}.json"
def _progress(root:Path,seed:int,recoding:str)->Path: return root/"progress"/f"{seed}__{recoding}"/"progress.json"
def _physical_key(seed:int,srec:str,world:str,prec:str,arm:str)->str: return f"{seed}__{srec}__{world}__{prec}__{arm}"
def _physical(root:Path,*args)->Path: return root/"physical_records"/f"{_physical_key(*args)}.json"

def _verify(project:Path)->dict:
    r=subprocess.run([sys.executable,"-m",MODULE,"verify-target","--project",str(project),"--target",str(_target(project))],cwd=project,env=_env(project),check=True,text=True,stdout=subprocess.PIPE); return json.loads(r.stdout)

def _json_complete(path:Path,schema:str,target_sha:str)->bool:
    if not path.is_file(): return False
    try: row=json.loads(path.read_text(encoding="utf-8"))
    except Exception: return False
    return row.get("schema")==schema and row.get("target_sha256")==target_sha

def _selection_job(project_s:str,root_s:str,seed:int,recoding:str):
    project=Path(project_s); root=Path(root_s); out=_selection(root,seed,recoding); progress=_progress(root,seed,recoding)
    out.parent.mkdir(parents=True,exist_ok=True); progress.parent.mkdir(parents=True,exist_ok=True); runtime=root/"runtime"/"selection"/f"{seed}__{recoding}"; runtime.mkdir(parents=True,exist_ok=True); logs=root/"logs"; logs.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,"-m",MODULE,"selection-record","--project",str(project),"--target",str(_target(project)),"--seed",str(seed),"--recoding",recoding,"--output-root",str(runtime),"--progress",str(progress),"--output",str(out)]
    with (logs/f"selection__{seed}__{recoding}.stdout.log").open("ab") as so,(logs/f"selection__{seed}__{recoding}.stderr.log").open("ab") as se: rc=subprocess.run(cmd,cwd=project,env=_env(project),stdout=so,stderr=se,check=False).returncode
    return ("selection",seed,recoding,int(rc))

def _physical_job(project_s:str,root_s:str,seed:int,srec:str,world:str,prec:str,arm:str):
    project=Path(project_s); root=Path(root_s); out=_physical(root,seed,srec,world,prec,arm); out.parent.mkdir(parents=True,exist_ok=True); runtime=root/"runtime"/"physical"/_physical_key(seed,srec,world,prec,arm); runtime.mkdir(parents=True,exist_ok=True); logs=root/"logs"; logs.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,"-m",MODULE,"physical-record","--project",str(project),"--target",str(_target(project)),"--donor-record",str(_selection(root,seed,srec)),"--physical-seed",str(PHYSICAL_SEED_MAP[(seed,srec)]),"--world",world,"--recoding",prec,"--arm",arm,"--runtime-dir",str(runtime),"--output",str(out)]
    with (logs/f"physical__{_physical_key(seed,srec,world,prec,arm)}.stdout.log").open("ab") as so,(logs/f"physical__{_physical_key(seed,srec,world,prec,arm)}.stderr.log").open("ab") as se: rc=subprocess.run(cmd,cwd=project,env=_env(project),stdout=so,stderr=se,check=False).returncode
    return ("physical",seed,srec,world,prec,arm,int(rc))

def _status(project:Path,root:Path)->dict:
    v=_verify(project); sha=v["target_sha256"]; selections=[]
    for seed in SELECTION_SEEDS:
        for rec in SELECTION_RECODINGS:
            complete=_json_complete(_selection(root,seed,rec),"se-sg53-evolved-value-selection-donor-record-v1",sha); cycles=1024 if complete else 0; valid=False; prog=_progress(root,seed,rec)
            if not complete and prog.is_file():
                try:
                    d=json.loads(prog.read_text(encoding="utf-8")); ident=d.get("progress_identity",{}); valid=d.get("schema")=="se-catalytic-feedback-network-incubation-f1-within-world-selection-progress-v1" and ident.get("target_sha256")==sha and int(ident.get("seed",-1))==seed and ident.get("recoding")==rec; cycles=int(d.get("completed_cycles",0)) if valid else 0
                except Exception: valid=False
            selections.append({"seed":seed,"recoding":rec,"record_complete":complete,"progress_valid":valid,"completed_cycles":cycles})
    physical=[]
    for seed in SELECTION_SEEDS:
        for srec in SELECTION_RECODINGS:
            for world in WORLDS:
                for prec in PHYSICAL_RECODINGS:
                    for arm in ARMS:
                        physical.append({"key":_physical_key(seed,srec,world,prec,arm),"record_complete":_json_complete(_physical(root,seed,srec,world,prec,arm),"se-sg53-evolved-value-physical-attribution-record-v1",sha)})
    return {"schema":"se-sg53-local-run-status-v1","target_sha256":sha,"complete_selection_records":sum(x["record_complete"] for x in selections),"expected_selection_records":len(selections),"complete_physical_records":sum(x["record_complete"] for x in physical),"expected_physical_records":len(physical),"selection_records":selections,"physical_records":physical}

def _assemble(project:Path,root:Path):
    status=_status(project,root)
    if status["complete_selection_records"]!=status["expected_selection_records"] or status["complete_physical_records"]!=status["expected_physical_records"]: raise SystemExit("SG-53 assemble requires the complete frozen selection+physical panel")
    subprocess.run([sys.executable,"-m",MODULE,"assemble-development","--project",str(project),"--target",str(_target(project)),"--selection-dir",str(root/"selection_records"),"--physical-dir",str(root/"physical_records"),"--output-root",str(root)],cwd=project,env=_env(project),check=True)
    (root/"local_run_status.json").write_text(json.dumps(_status(project,root),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def _run(project:Path,root:Path,selection_workers:int,physical_workers:int):
    if selection_workers<1 or physical_workers<1: raise SystemExit("worker counts must be positive")
    v=_verify(project); sha=v["target_sha256"]; root.mkdir(parents=True,exist_ok=True); shutil.copy2(_target(project),root/"target.json")
    sj=[(seed,rec) for seed in SELECTION_SEEDS for rec in SELECTION_RECODINGS if not _json_complete(_selection(root,seed,rec),"se-sg53-evolved-value-selection-donor-record-v1",sha)]
    failures=[]
    if sj:
        with ProcessPoolExecutor(max_workers=min(selection_workers,len(sj))) as pool:
            futures=[pool.submit(_selection_job,str(project),str(root),*job) for job in sj]
            for f in as_completed(futures):
                row=f.result(); print(json.dumps(row),flush=True); failures.append(row) if row[-1] else None
    if failures:
        (root/"local_run_status.json").write_text(json.dumps(_status(project,root),ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); raise SystemExit(f"SG-53 selection interruption/failure: {failures}; rerun same command to resume")
    status=_status(project,root)
    if status["complete_selection_records"]!=status["expected_selection_records"]: raise SystemExit("SG-53 selection panel incomplete")
    pj=[(seed,srec,world,prec,arm) for seed in SELECTION_SEEDS for srec in SELECTION_RECODINGS for world in WORLDS for prec in PHYSICAL_RECODINGS for arm in ARMS if not _json_complete(_physical(root,seed,srec,world,prec,arm),"se-sg53-evolved-value-physical-attribution-record-v1",sha)]
    failures=[]
    if pj:
        with ProcessPoolExecutor(max_workers=min(physical_workers,len(pj))) as pool:
            futures=[pool.submit(_physical_job,str(project),str(root),*job) for job in pj]
            for f in as_completed(futures):
                row=f.result(); print(json.dumps(row),flush=True); failures.append(row) if row[-1] else None
    (root/"local_run_status.json").write_text(json.dumps(_status(project,root),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if failures: raise SystemExit(f"SG-53 physical record failures: {failures}; completed records are retained and rerun skips them")
    _assemble(project,root)

def _pack(project:Path,root:Path,output:Path|None)->Path:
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
