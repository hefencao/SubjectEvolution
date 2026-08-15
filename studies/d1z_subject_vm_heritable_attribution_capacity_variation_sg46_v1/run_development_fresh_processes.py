from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np


def _env(project: Path) -> dict[str, str]:
    env = dict(os.environ)
    src = str(project / "src")
    env["PYTHONPATH"] = src + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    return env


def _worker(project: Path, output_root: Path, seed: int, variant_index: int) -> None:
    sys.path.insert(0, str(project / "src"))
    from se.experiments.subject_vm_heritable_attribution_capacity_variation_sg46 import (
        Parameters,
        _evaluate_variant,
        _generate_variants,
    )

    p = Parameters()
    with tempfile.TemporaryDirectory(prefix=f"sg46_{seed}_v{variant_index}_") as tmp:
        tmp_path = Path(tmp)
        generated = _generate_variants(seed, tmp_path / "generation", p)
        variant = generated["variants"][variant_index]
        result = _evaluate_variant(
            source_seed=seed,
            variant=variant,
            runtime_root=tmp_path / "evaluation",
            p=p,
        )
    path = output_root / "variant_records" / f"{seed}__v{variant_index}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = path.with_suffix(".json.tmp")
    tmp_out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp_out.replace(path)


def _source_report(project: Path, output_root: Path, seed: int) -> dict:
    sys.path.insert(0, str(project / "src"))
    from se.experiments.subject_vm_heritable_attribution_capacity_variation_sg46 import (
        Parameters,
        RECORD_SCHEMA,
        _generate_variants,
    )

    p = Parameters()
    with tempfile.TemporaryDirectory(prefix=f"sg46_assemble_{seed}_") as tmp:
        generated = _generate_variants(seed, Path(tmp) / "generation", p)
    variants = []
    for expected in generated["variants"]:
        path = output_root / "variant_records" / f"{seed}__v{expected['variant']}.json"
        row = json.loads(path.read_text(encoding="utf-8"))
        if int(row["variant"]) != int(expected["variant"]):
            raise RuntimeError(f"SG-46 variant identity mismatch: {seed}/v{expected['variant']}")
        if row["structure_sha256"] != expected["structure_sha256"]:
            raise RuntimeError(f"SG-46 variant structure mismatch: {seed}/v{expected['variant']}")
        variants.append(row)

    means = [row["mean_causal_edge"] for row in variants]
    minima = [row["min_causal_edge"] for row in variants]
    reweights = [row["mean_distributed_reweight"] for row in variants]
    rest = [row["recoding_mean_causal_edge"]["rest-contained"] for row in variants]
    signal = [row["recoding_mean_causal_edge"]["signal-contained"] for row in variants]
    corr = float(np.corrcoef(np.asarray(rest), np.asarray(signal))[0, 1]) if np.std(rest) > 0 and np.std(signal) > 0 else 0.0
    report = {
        "schema": RECORD_SCHEMA,
        "stage": "SG-46",
        "seed": int(seed),
        "parameters": p.__dict__,
        "generation": {key: value for key, value in generated.items() if key != "variants"},
        "variants": variants,
        "source_health": {
            "unique_structure_count": int(generated["unique_structure_count"]),
            "mutated_from_base_count": int(generated["mutated_from_base_count"]),
            "inheritance_replica_exact_count": int(generated["inheritance_replica_exact_count"]),
            "dynamic_zero_variant_count": int(sum(bool(row["dynamic_zero"]) for row in generated["variants"])),
            "thought_history_zero_variant_count": int(sum(bool(row["thought_history_zero"]) for row in generated["variants"])),
            "mean_causal_edge_range": float(max(means) - min(means)),
            "min_causal_edge_range": float(max(minima) - min(minima)),
            "mean_distributed_reweight_range": float(max(reweights) - min(reweights)),
            "recoding_capacity_correlation": corr,
        },
        "claim_boundary": "outcome-free generic heritable plasticity-structure variation source health only; no ecological selection, no outcome-conditioned variant choice, no acquired-content inheritance, no prediction/generalization/topology layer",
    }
    path = output_root / "sources" / str(seed) / "source_report.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def _assemble(project: Path, output_root: Path) -> None:
    sys.path.insert(0, str(project / "src"))
    from se.experiments.subject_vm_heritable_attribution_capacity_variation_sg46 import Parameters, assemble
    p = Parameters()
    for seed in p.seeds:
        _source_report(project, output_root, int(seed))
    assemble(source_root=output_root / "sources", output=output_root / "development_report.json", p=p)
    execution = {
        "schema": "se-subject-vm-heritable-attribution-capacity-variation-sg46-execution-v1",
        "status": "COMPLETE",
        "expected_variant_records": len(p.seeds) * p.variant_count,
        "completed_variant_records": len(list((output_root / "variant_records").glob("*.json"))),
        "record_keys": sorted(path.stem for path in (output_root / "variant_records").glob("*.json")),
    }
    (output_root / "execution.json").write_text(json.dumps(execution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="SG-46 fresh-process development operator")
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, required=True)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--seed", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--variant", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    project = args.project.resolve()
    output = args.output_root.resolve()
    if args.worker:
        if args.seed is None or args.variant is None:
            raise ValueError("worker requires --seed and --variant")
        _worker(project, output, int(args.seed), int(args.variant))
        return
    if args.max_workers <= 0:
        raise ValueError("--max-workers must be positive")

    sys.path.insert(0, str(project / "src"))
    from se.experiments.subject_vm_heritable_attribution_capacity_variation_sg46 import Parameters
    p = Parameters(); p.validate()
    output.mkdir(parents=True, exist_ok=True)
    log_root = output / "logs"; log_root.mkdir(parents=True, exist_ok=True)
    tasks = [(int(seed), variant) for seed in p.seeds for variant in range(p.variant_count)]
    active: list[tuple[int, int, subprocess.Popen, object]] = []
    cursor = 0
    env = _env(project)
    while cursor < len(tasks) or active:
        while cursor < len(tasks) and len(active) < args.max_workers:
            seed, variant = tasks[cursor]; cursor += 1
            log = (log_root / f"{seed}__v{variant}.stderr.log").open("w", encoding="utf-8")
            cmd = [
                sys.executable, str(Path(__file__).resolve()),
                "--project", str(project), "--output-root", str(output), "--max-workers", "1",
                "--worker", "--seed", str(seed), "--variant", str(variant),
            ]
            proc = subprocess.Popen(cmd, cwd=project, env=env, stdout=subprocess.DEVNULL, stderr=log, text=True)
            active.append((seed, variant, proc, log))
        remaining = []
        for seed, variant, proc, log in active:
            rc = proc.poll()
            if rc is None:
                remaining.append((seed, variant, proc, log)); continue
            log.close()
            if rc != 0:
                tail = (log_root / f"{seed}__v{variant}.stderr.log").read_text(encoding="utf-8")[-4000:]
                raise RuntimeError(f"SG-46 variant worker failed {seed}/v{variant}: {tail}")
        active = remaining
        if active:
            time.sleep(0.05)
    _assemble(project, output)


if __name__ == "__main__":
    main()
