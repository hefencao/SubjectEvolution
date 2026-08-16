"""Run SG-57 whole-population evolved resource0 physical integration formal."""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

MODULE='se.experiments.subject_vm_resource0_population_integration_formal_sg57'
STUDY=Path('studies/d1z_subject_vm_resource0_population_integration_formal_sg57_v1')
SELECTION_SCHEMA='se-sg57-population-resource0-selection-record-v1'; PHYSICAL_SCHEMA='se-sg57-population-resource0-physical-record-v1'
SEEDS=(1402708038,1295433292,483316320,1895041237,768908770,86853763,1235022386,575428160)
ARMS=('intact','write-cut'); WORLDS=('exposure-causal','defense-causal'); RECODINGS=('rest-contained','signal-contained')
PRIMARY='evolved-intact'; CUTS=('evolved-causal-recall-cut','evolved-noncausal-recall-cut','evolved-plasticity-write-cut'); CONTROLS=('zero-value','controlled-intact')
EPS=1e-7

def _env(project:Path):
    e=os.environ.copy(); e['PYTHONPATH']=str(project/'src')+(os.pathsep+e['PYTHONPATH'] if e.get('PYTHONPATH') else ''); return e

def _target(project:Path): return project/STUDY/'target.json'
def _selection(root:Path,seed:int,arm:str): return root/'selection_records'/f'{seed}__{arm}.json'
def _physical(root:Path,key:str): return root/'physical_records'/f'{key}.json'
def _pop_key(seed,idx,world,recoding,arm): return f'{seed}__p{idx:04d}__{world}__{recoding}__{arm}'
def _ctl_key(seed,world,recoding,arm): return f'{seed}__control__{world}__{recoding}__{arm}'
def _complete(path:Path,schema:str,sha:str):
    if not path.is_file(): return False
    try:r=json.loads(path.read_text())
    except Exception:return False
    return r.get('schema')==schema and r.get('target_sha256')==sha

def _verify(project:Path):
    out=subprocess.check_output([sys.executable,'-m',MODULE,'verify-target','--project',str(project),'--target',str(_target(project))],cwd=project,env=_env(project)); return json.loads(out)

def _sel_job(project_s,root_s,seed,arm):
    project=Path(project_s); root=Path(root_s); out=_selection(root,seed,arm); out.parent.mkdir(parents=True,exist_ok=True); runtime=root/'runtime'/'selection'/f'{seed}__{arm}'; runtime.mkdir(parents=True,exist_ok=True); logs=root/'logs';logs.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,'-m',MODULE,'selection-record','--project',str(project),'--target',str(_target(project)),'--seed',str(seed),'--arm',arm,'--runtime-dir',str(runtime),'--output',str(out)]
    with (logs/f'selection__{seed}__{arm}.stdout.log').open('ab') as so,(logs/f'selection__{seed}__{arm}.stderr.log').open('ab') as se: rc=subprocess.run(cmd,cwd=project,env=_env(project),stdout=so,stderr=se,check=False).returncode
    return ('selection',seed,arm,int(rc))

def _pop_job(project_s,root_s,seed,idx,world,recoding,arm):
    project=Path(project_s);root=Path(root_s);key=_pop_key(seed,idx,world,recoding,arm);out=_physical(root,key);out.parent.mkdir(parents=True,exist_ok=True);runtime=root/'runtime'/'physical'/key;runtime.mkdir(parents=True,exist_ok=True);logs=root/'logs';logs.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,'-m',MODULE,'population-physical-record','--project',str(project),'--target',str(_target(project)),'--selection-record',str(_selection(root,seed,'intact')),'--population-index',str(idx),'--world',world,'--recoding',recoding,'--arm',arm,'--runtime-dir',str(runtime),'--output',str(out)]
    with (logs/f'physical__{key}.stdout.log').open('ab') as so,(logs/f'physical__{key}.stderr.log').open('ab') as se:rc=subprocess.run(cmd,cwd=project,env=_env(project),stdout=so,stderr=se,check=False).returncode
    return ('population',key,int(rc))

def _ctl_job(project_s,root_s,seed,world,recoding,arm):
    project=Path(project_s);root=Path(root_s);key=_ctl_key(seed,world,recoding,arm);out=_physical(root,key);out.parent.mkdir(parents=True,exist_ok=True);runtime=root/'runtime'/'physical'/key;runtime.mkdir(parents=True,exist_ok=True);logs=root/'logs';logs.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,'-m',MODULE,'control-physical-record','--project',str(project),'--target',str(_target(project)),'--selection-seed',str(seed),'--world',world,'--recoding',recoding,'--arm',arm,'--runtime-dir',str(runtime),'--output',str(out)]
    with (logs/f'physical__{key}.stdout.log').open('ab') as so,(logs/f'physical__{key}.stderr.log').open('ab') as se:rc=subprocess.run(cmd,cwd=project,env=_env(project),stdout=so,stderr=se,check=False).returncode
    return ('control',key,int(rc))

def _physical_specs(root:Path):
    specs=[]
    for seed in SEEDS:
        sp=_selection(root,seed,'intact')
        if not sp.is_file(): continue
        rec=json.loads(sp.read_text())
        for d in rec['final_population']:
            idx=int(d['population_index']); gate=float(d['resource0_hereditary_modulation_gate']); arms=(PRIMARY,*CUTS) if gate>EPS else (PRIMARY,)
            for w in WORLDS:
                for r in RECODINGS:
                    for a in arms:specs.append(('population',(seed,idx,w,r,a),_pop_key(seed,idx,w,r,a)))
        for w in WORLDS:
            for r in RECODINGS:
                for a in CONTROLS:specs.append(('control',(seed,w,r,a),_ctl_key(seed,w,r,a)))
    return specs

def _status(project:Path,root:Path):
    sha=_verify(project)['target_sha256']; sels=[{'seed':s,'arm':a,'record_complete':_complete(_selection(root,s,a),SELECTION_SCHEMA,sha)} for s in SEEDS for a in ARMS]
    specs=_physical_specs(root); phys=[{'key':k,'record_complete':_complete(_physical(root,k),PHYSICAL_SCHEMA,sha)} for _,_,k in specs]
    return {'schema':'se-sg57-formal-local-run-status-v1','target_sha256':sha,'complete_selection_records':sum(int(x['record_complete']) for x in sels),'expected_selection_records':len(SEEDS)*len(ARMS),'selection_records':sels,'complete_physical_records':sum(int(x['record_complete']) for x in phys),'expected_physical_records':len(phys) if len(sels) and all(x['record_complete'] for x in sels) else None,'physical_record_count_is_selection_derived':True,'physical_records':phys}

def _assemble(project:Path,root:Path):
    st=_status(project,root)
    if st['complete_selection_records']!=st['expected_selection_records'] or st['expected_physical_records'] is None or st['complete_physical_records']!=st['expected_physical_records']: raise SystemExit('SG-57 assembly requires complete selection-derived panel')
    subprocess.run([sys.executable,'-m',MODULE,'assemble-formal','--project',str(project),'--target',str(_target(project)),'--selection-dir',str(root/'selection_records'),'--physical-dir',str(root/'physical_records'),'--output-root',str(root)],cwd=project,env=_env(project),check=True)
    (root/'local_run_status.json').write_text(json.dumps(_status(project,root),indent=2)+'\n')

def _run(project:Path,root:Path,sw:int,pw:int):
    if sw<1 or pw<1:raise SystemExit('worker counts must be positive')
    sha=_verify(project)['target_sha256'];root.mkdir(parents=True,exist_ok=True);shutil.copy2(_target(project),root/'target.json')
    jobs=[(s,a) for s in SEEDS for a in ARMS if not _complete(_selection(root,s,a),SELECTION_SCHEMA,sha)];fails=[]
    if jobs:
        with ProcessPoolExecutor(max_workers=min(sw,len(jobs))) as pool:
            fs=[pool.submit(_sel_job,str(project),str(root),*j) for j in jobs]
            for f in as_completed(fs):row=f.result();print(json.dumps(row),flush=True);fails.append(row) if row[-1] else None
    if fails:raise SystemExit(f'SG-57 selection failures: {fails}; rerun same command')
    if _status(project,root)['complete_selection_records']!=len(SEEDS)*len(ARMS):raise SystemExit('SG-57 selection incomplete')
    specs=[x for x in _physical_specs(root) if not _complete(_physical(root,x[2]),PHYSICAL_SCHEMA,sha)];fails=[]
    if specs:
        with ProcessPoolExecutor(max_workers=min(pw,len(specs))) as pool:
            fs=[]
            for kind,args,key in specs:fs.append(pool.submit(_pop_job if kind=='population' else _ctl_job,str(project),str(root),*args))
            for f in as_completed(fs):row=f.result();print(json.dumps(row),flush=True);fails.append(row) if row[-1] else None
    (root/'local_run_status.json').write_text(json.dumps(_status(project,root),indent=2)+'\n')
    if fails:raise SystemExit(f'SG-57 physical failures: {fails}; completed records retained')
    _assemble(project,root)

def _pack(project:Path,root:Path,output:Path|None):
    _assemble(project,root);output=output or root.parent/f'{root.name}_final.zip'; include=[root/'target.json',root/'formal_report.json',root/'formal_assessment.json',root/'execution.json',root/'local_run_status.json']+sorted((root/'selection_records').glob('*.json'))+sorted((root/'physical_records').glob('*.json'))+sorted((root/'logs').glob('*.log'))
    with ZipFile(output,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for p in include:
            if p.is_file():z.write(p,arcname=f'{root.name}/{p.relative_to(root).as_posix()}')
    return output

def main():
    ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='command',required=True)
    for name in ('run','status','assemble','pack-final'):
        p=sub.add_parser(name);p.add_argument('--project',type=Path,default=Path('.'));p.add_argument('--output-root',type=Path,required=True)
        if name=='run':p.add_argument('--selection-max-workers',type=int,default=4);p.add_argument('--physical-max-workers',type=int,default=24)
        if name=='pack-final':p.add_argument('--output',type=Path)
    a=ap.parse_args();project=a.project.resolve();root=a.output_root.resolve()
    if a.command=='status':print(json.dumps(_status(project,root),indent=2));return
    if a.command=='assemble':_assemble(project,root);return
    if a.command=='pack-final':print(_pack(project,root,a.output));return
    _run(project,root,a.selection_max_workers,a.physical_max_workers)
if __name__=='__main__':main()
