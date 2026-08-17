from __future__ import annotations
import argparse, json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from se.experiments.subject_vm_prediction_selection_value_action_psv0 import DEVELOPMENT_SEEDS, assemble, run_record, verify_target
from se.experiments.subject_vm_short_paired_study import _write_json


def _one(project: str, seed: int, target: dict, output_root: str):
    rec = run_record(project=Path(project), seed=seed, target=target)
    out = Path(output_root) / f"seed_{seed}.json"
    _write_json(out, rec)
    return seed


def main():
    p = argparse.ArgumentParser(); p.add_argument('--project', default='.'); p.add_argument('--target', required=True); p.add_argument('--output-root', required=True); p.add_argument('--max-workers', type=int, required=True); a = p.parse_args()
    if a.max_workers < 1: raise ValueError('--max-workers must be >=1')
    project = Path(a.project).resolve(); target_path = Path(a.target).resolve(); root = Path(a.output_root).resolve(); root.mkdir(parents=True, exist_ok=True)
    verify_target(project=project, target=target_path); target = json.loads(target_path.read_text(encoding='utf-8'))
    with ProcessPoolExecutor(max_workers=a.max_workers) as ex:
        futures = [ex.submit(_one, str(project), int(seed), target, str(root)) for seed in DEVELOPMENT_SEEDS]
        for future in as_completed(futures): future.result()
    report = assemble(target=target_path, input_root=root, output=root / 'development_report.json')
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__': main()
