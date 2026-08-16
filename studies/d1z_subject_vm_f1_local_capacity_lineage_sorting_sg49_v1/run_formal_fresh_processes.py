from __future__ import annotations
import argparse,json,os,shutil,subprocess,sys,tempfile,time
from pathlib import Path


def main()->None:
    ap=argparse.ArgumentParser(description="SG-49 fresh-process formal operator")
    ap.add_argument("--project",type=Path,default=Path("."));ap.add_argument("--target",type=Path,required=True);ap.add_argument("--output-root",type=Path,required=True);ap.add_argument("--max-workers",type=int,required=True)
    args=ap.parse_args();project=args.project.resolve();target=args.target.resolve();out=args.output_root.resolve()
    if args.max_workers<=0:raise ValueError("--max-workers must be positive")
    if out.exists() and any(out.iterdir()):raise RuntimeError("SG-49 formal output-root must be empty; run the full 80-record panel fresh")
    (out/"records").mkdir(parents=True,exist_ok=True);(out/"logs").mkdir(parents=True,exist_ok=True)
    env=dict(os.environ);env["PYTHONPATH"]=str(project/"src")+(os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    module="se.experiments.subject_vm_f1_local_capacity_lineage_sorting_formal_sg49"
    subprocess.run([sys.executable,"-m",module,"verify-target","--project",str(project),"--target",str(target)],cwd=project,env=env,check=True)
    payload=json.loads(target.read_text(encoding="utf-8"));tasks=[]
    for source in payload["sources"]:
        sid=int(source["source_seed"]);trait=int(source["trait_seed"]);eco=int(source["ecology_seed"])
        for variant in range(4):
            for mode in ("identity","zero-content-control"):
                key=f"{sid}__trait__v{variant}__{mode}"
                cmd=[sys.executable,"-m",module,"run-trait","--source-seed",str(sid),"--trait-seed",str(trait),"--variant",str(variant),"--thought-mode",mode]
                tasks.append((key,cmd,"trait"))
        for mode in ("identity","zero-content-control"):
            key=f"{sid}__ecology__{mode}"
            cmd=[sys.executable,"-m",module,"run-ecology","--project",str(project),"--source-seed",str(sid),"--ecology-seed",str(eco),"--thought-mode",mode]
            tasks.append((key,cmd,"ecology"))
    active=[];cursor=0
    while cursor<len(tasks) or active:
        while cursor<len(tasks) and len(active)<args.max_workers:
            key,base,kind=tasks[cursor];cursor+=1
            scratch=Path(tempfile.mkdtemp(prefix=f"sg49_{key[:20]}_"));log_path=out/"logs"/f"{key}.stderr.log";log=log_path.open("w",encoding="utf-8")
            cmd=base+["--runtime-root",str(scratch),"--output",str(out/"records"/f"{key}.json")]
            proc=subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=log,text=True)
            active.append((key,proc,log,scratch,log_path))
        remaining=[]
        for key,proc,log,scratch,log_path in active:
            rc=proc.poll()
            if rc is None:remaining.append((key,proc,log,scratch,log_path));continue
            log.close();shutil.rmtree(scratch,ignore_errors=True)
            if rc!=0:raise RuntimeError(f"SG-49 formal worker failed {key}: {log_path.read_text(encoding='utf-8',errors='replace')[-4000:]}")
        active=remaining
        if active:time.sleep(0.05)
    records=list((out/"records").glob("*.json"))
    if len(records)!=80:raise RuntimeError(f"SG-49 formal expected 80 records, found {len(records)}")
    subprocess.run([sys.executable,"-m",module,"assemble","--project",str(project),"--target",str(target),"--record-dir",str(out/"records"),"--output-root",str(out)],cwd=project,env=env,check=True)

if __name__=="__main__":main()
