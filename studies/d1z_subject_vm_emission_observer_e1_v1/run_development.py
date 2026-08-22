from __future__ import annotations
import argparse, json
from pathlib import Path
from se.experiments import subject_vm_emission_observer_e1 as exp

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--project", default=".")
    p.add_argument("--target", required=True)
    p.add_argument("--output-root", required=True)
    a = p.parse_args()
    project = Path(a.project).resolve()
    target_path = Path(a.target).resolve()
    out = Path(a.output_root).resolve()
    exp.verify_target(project=project, target=target_path)
    target = json.loads(target_path.read_text(encoding="utf-8"))
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for seed in target["development_seeds"]:
        record = exp.run_record(project=project, seed=int(seed), target=target)
        (raw / f"seed_{int(seed)}.json").write_text(
            json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    report = exp.assemble(target=target_path, input_root=raw, output=out / "development_report.json")
    print(json.dumps({"supported_sources": report["supported_sources"], "all_supported": report["all_supported"]}, indent=2))

if __name__ == "__main__":
    main()
