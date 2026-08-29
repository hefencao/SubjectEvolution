"""Process-isolated execution orchestrator for the frozen temporal diagnostic."""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time
from pathlib import Path

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
from contract import CONDITIONS, PANEL_SEEDS, RESULT_SUBDIR, verify_target


def resolve_max_workers(requested: int) -> int:
    if requested not in (0, 16):
        raise ValueError("--max-workers must be exactly 0 (auto) or 16 (explicit cap)")
    if requested == 16:
        return min(16, len(PANEL_SEEDS))
    return max(1, min(16, int(os.cpu_count() or 1), len(PANEL_SEEDS)))


def run_panel(*, target: Path, output_root: Path, log_dir: Path, max_workers: int) -> dict[str, int | str]:
    verify_target(project=PROJECT, target=target)
    if output_root.name != RESULT_SUBDIR:
        raise ValueError(f"output root must end with {RESULT_SUBDIR}")
    if output_root.exists():
        raise FileExistsError("result root already exists; frozen panel is single-use and cannot resume/rerun")
    if log_dir.exists():
        raise FileExistsError("execution log dir already exists; choose a fresh operational log dir")
    log_dir.mkdir(parents=True)
    workers = resolve_max_workers(max_workers)
    pending = list(PANEL_SEEDS)
    active: dict[int, tuple[subprocess.Popen[str], object, object]] = {}
    completed: list[int] = []

    def start(seed: int) -> None:
        stdout = (log_dir / f"seed_{seed}.stdout.log").open("w", encoding="utf-8")
        stderr = (log_dir / f"seed_{seed}.stderr.log").open("w", encoding="utf-8")
        cmd = [sys.executable, str(STUDY / "run_probe.py"), "--target", str(target), "--output-root", str(output_root), "--seed", str(seed)]
        proc = subprocess.Popen(cmd, cwd=PROJECT, stdout=stdout, stderr=stderr, text=True)
        active[seed] = (proc, stdout, stderr)

    try:
        while pending or active:
            while pending and len(active) < workers:
                start(pending.pop(0))
            finished = []
            for seed, (proc, stdout, stderr) in list(active.items()):
                rc = proc.poll()
                if rc is None: continue
                stdout.close(); stderr.close(); finished.append(seed)
                if rc != 0:
                    for other_seed, (other, out, err) in active.items():
                        if other_seed == seed: continue
                        if other.poll() is None: other.terminate()
                    for other_seed, (other, out, err) in active.items():
                        if other_seed == seed: continue
                        try: other.wait(timeout=10)
                        except subprocess.TimeoutExpired: other.kill(); other.wait()
                        out.close(); err.close()
                    raise RuntimeError(f"seed {seed} failed with rc={rc}; active children terminated and partial artifacts preserved")
                completed.append(seed)
            for seed in finished: active.pop(seed, None)
            if not finished: time.sleep(0.2)
    finally:
        for seed, (proc, stdout, stderr) in list(active.items()):
            if proc.poll() is None: proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill(); proc.wait()
            if not stdout.closed: stdout.close()
            if not stderr.closed: stderr.close()

    partials = sorted(output_root.glob("_partial_seed_*"))
    finals = [output_root / f"seed_{seed}" for seed in PANEL_SEEDS]
    arm_reports = [p / condition / "observation_report.json" for p in finals for condition in CONDITIONS]
    if partials or not all(p.is_dir() for p in finals) or not all(p.is_file() for p in arm_reports):
        raise RuntimeError("post-run completeness gate failed; assessment forbidden")
    return {
        "status": "pairs_complete_assessment_not_run", "requested_max_workers": max_workers,
        "resolved_max_workers": workers, "completed_pairs": len(completed), "arm_reports": len(arm_reports), "partial_pairs": 0,
    }


def main() -> None:
    p=argparse.ArgumentParser(); p.add_argument("--target", required=True); p.add_argument("--output-root", required=True); p.add_argument("--log-dir", required=True); p.add_argument("--max-workers", required=True, type=int, choices=(0,16))
    a=p.parse_args(); print(json.dumps(run_panel(target=Path(a.target), output_root=Path(a.output_root), log_dir=Path(a.log_dir), max_workers=int(a.max_workers)), ensure_ascii=False))

if __name__ == "__main__": main()
