"""SG-45 formal: non-Lamarckian inheritance of attribution-learning capacity.

This wrapper adds no network mechanism.  It reuses the frozen SG-45 development
record path on independent formal seeds, and asks whether ordinary SubjectVM
birth inheritance preserves learning *capacity* while resetting acquired causal
content.  Children learn in the causal world opposite to their parent.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from . import subject_vm_attribution_learning_inheritance_sg45 as sg45

TARGET_SCHEMA = "se-subject-vm-attribution-learning-inheritance-sg45-target-v1"
REPORT_SCHEMA = "se-subject-vm-attribution-learning-inheritance-sg45-formal-report-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-attribution-learning-inheritance-sg45-formal-assessment-v1"
EXECUTION_SCHEMA = "se-subject-vm-attribution-learning-inheritance-sg45-formal-execution-v1"

DEVELOPMENT_REPORT = Path("studies/d1z_subject_vm_attribution_learning_inheritance_sg45_v1/development_v2/development_report.json")
ROUTE_AUDIT = Path("studies/d1z_subject_vm_attribution_learning_inheritance_sg45_v1/audit/sg45_route_audit.json")
SG44_FORMAL_ASSESSMENT = Path("studies/d1z_subject_vm_original_attribution_distributed_boundary_sg44_v1/formal/formal_assessment.json")
SG44_FORMAL_TARGET = Path("protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json")


@dataclass(frozen=True)
class FormalCriteria:
    child_causal_edge_floor: float = 0.25
    child_causal_behavior_floor: float = 0.20
    required_source_count: int = 7

    def validate(self) -> None:
        if (self.child_causal_edge_floor, self.child_causal_behavior_floor, self.required_source_count) != (0.25, 0.20, 7):
            raise ValueError("SG-45 formal criteria must reuse SG-44 causal floors and 7/8 source requirement")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def verify_target(*, target_path: Path, project_root: Path = Path(".")) -> dict[str, Any]:
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-45 formal target schema mismatch")
    seeds = tuple(int(v) for v in target.get("formal_seeds", ()))
    if len(seeds) != 8 or len(set(seeds)) != 8:
        raise ValueError("SG-45 formal requires eight unique source seeds")
    sg44_target = json.loads((project_root / SG44_FORMAL_TARGET).read_text(encoding="utf-8"))
    excluded = set(int(v) for v in sg45.DEVELOPMENT_SEEDS) | set(int(v) for v in sg44_target["formal_seeds"])
    if set(seeds) & excluded:
        raise ValueError("SG-45 formal seeds overlap development or SG-44 formal seeds")
    if dict(target.get("parameters", {})) != {"training_episodes": 48, "probe_draws": 24}:
        raise ValueError("SG-45 formal schedule changed")
    criteria = FormalCriteria(**dict(target.get("criteria", {}))); criteria.validate()
    if int(target.get("expected_record_count", -1)) != 64:
        raise ValueError("SG-45 formal expected record count must be 64")
    expected = {
        "formal_source_sha256": project_root / "src/se/experiments/subject_vm_attribution_learning_inheritance_formal_sg45.py",
        "development_source_sha256": project_root / "src/se/experiments/subject_vm_attribution_learning_inheritance_sg45.py",
        "development_v2_report_sha256": project_root / DEVELOPMENT_REPORT,
        "route_audit_sha256": project_root / ROUTE_AUDIT,
        "sg44_formal_assessment_sha256": project_root / SG44_FORMAL_ASSESSMENT,
        "sg44_formal_target_sha256": project_root / SG44_FORMAL_TARGET,
    }
    bindings = dict(target.get("bindings", {}))
    checked = {}
    for name, path in expected.items():
        actual = _sha256(path)
        if bindings.get(name) != actual:
            raise ValueError(f"SG-45 target binding mismatch: {name}")
        checked[name] = actual
    sg44_assessment = json.loads((project_root / SG44_FORMAL_ASSESSMENT).read_text(encoding="utf-8"))
    if sg44_assessment.get("status") != "QUALIFIED-BOUNDED-DISTRIBUTED-THOUGHTEVENT-ATTRIBUTION":
        raise ValueError("SG-45 formal requires frozen SG-44 attribution qualification")
    return {
        "passed": True,
        "target_sha256": _sha256(target_path),
        "formal_seed_count": len(seeds),
        "expected_record_count": 64,
        "bindings": checked,
    }


def run_formal_record(*, target_path: Path, project_root: Path, seed: int, child_world: str, recoding: str, arm: str, runtime_dir: Path) -> dict[str, Any]:
    verify_target(target_path=target_path, project_root=project_root)
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if int(seed) not in {int(v) for v in target["formal_seeds"]}:
        raise ValueError("SG-45 formal record seed outside frozen target")
    return sg45.run_record(
        seed=int(seed), child_world=child_world, recoding=recoding, arm=arm,
        output_dir=runtime_dir, p=sg45.Parameters(),
    )


def _combo_gates(intact: dict[str, Any], cut: dict[str, Any], criteria: FormalCriteria) -> dict[str, bool]:
    b = intact["birth_audit"]
    c = intact["child"]
    return {
        "parent_learned_before_birth": float(b["parent_learned_l1_before_birth"]) > 0.0,
        "structure_exact_inherited": bool(b["structure_exact"]),
        "learned_content_reset": bool(b["child_node_learned_zero"] and b["child_edge_learned_zero"]),
        "dynamic_eligibility_reset": bool(b["child_node_dynamic_eligibility_zero"] and b["child_edge_dynamic_eligibility_zero"]),
        "thought_history_reset": int(b["parent_thought_event_count_before_birth"]) > 0 and int(b["child_thought_event_count_after_birth"]) == 0,
        "child_physical_ground_truth": bool(c["causal_ground_truth_exact"] and c["causal_thought_found"] and c["pre_delayed_write_exact"]),
        "child_relearns_causal_edge": float(c["causal_edge_alignment"]) >= criteria.child_causal_edge_floor,
        "child_relearns_causal_behavior": float(c["causal_contained_gain"]) >= criteria.child_causal_behavior_floor,
        "write_cut_retained_edge_zero": abs(float(cut["child"]["causal_edge_alignment"])) <= 1.0e-12,
        "write_cut_behavior_zero": abs(float(cut["child"]["causal_contained_gain"])) <= 1.0e-12,
    }


def assemble_formal(*, target_path: Path, record_dir: Path, output_root: Path, project_root: Path = Path(".")) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    verified = verify_target(target_path=target_path, project_root=project_root)
    target = json.loads(target_path.read_text(encoding="utf-8"))
    criteria = FormalCriteria(**dict(target["criteria"])); criteria.validate()
    expected_keys = []
    sources = []
    for seed in (int(v) for v in target["formal_seeds"]):
        combos = []
        source_ok = True
        for child_world in sg45.CHILD_WORLDS:
            for recoding in sg45.RECODINGS:
                rows = {}
                for arm in sg45.ARMS:
                    key = f"{seed}__{child_world}__{recoding}__{arm}"
                    expected_keys.append(key)
                    path = record_dir / f"{key}.json"
                    if not path.is_file():
                        raise RuntimeError(f"SG-45 formal missing record: {key}")
                    d = json.loads(path.read_text(encoding="utf-8"))
                    if d.get("schema") != sg45.SCHEMA:
                        raise RuntimeError(f"SG-45 formal record schema mismatch: {key}")
                    if (int(d["seed"]), d["child_world"], d["recoding"], d["arm"]) != (seed, child_world, recoding, arm):
                        raise RuntimeError(f"SG-45 formal record identity mismatch: {key}")
                    if d["parent_world"] != sg45._opposite(child_world):
                        raise RuntimeError(f"SG-45 formal parent/child world reversal mismatch: {key}")
                    rows[arm] = d
                gates = _combo_gates(rows["intact"], rows["child-write-cut"], criteria)
                ok = bool(all(gates.values())); source_ok &= ok
                c = rows["intact"]["child"]
                combos.append({
                    "child_world": child_world,
                    "parent_world": sg45._opposite(child_world),
                    "recoding": recoding,
                    "qualified": ok,
                    "gates": gates,
                    "intact_child": {
                        "causal_edge_alignment": float(c["causal_edge_alignment"]),
                        "causal_contained_gain": float(c["causal_contained_gain"]),
                    },
                })
        sources.append({"seed": seed, "qualified": bool(source_ok), "combinations": combos})
    actual_keys = sorted(p.stem for p in record_dir.glob("*.json"))
    if actual_keys != sorted(expected_keys):
        extra = sorted(set(actual_keys) - set(expected_keys)); missing = sorted(set(expected_keys) - set(actual_keys))
        raise RuntimeError(f"SG-45 formal record set mismatch: missing={missing[:3]} extra={extra[:3]}")
    qualified_count = sum(int(s["qualified"]) for s in sources)
    qualified = qualified_count >= criteria.required_source_count
    status = "QUALIFIED-NONLAMARCKIAN-ATTRIBUTION-LEARNING-CAPACITY-INHERITANCE" if qualified else "NOT-QUALIFIED-NONLAMARCKIAN-ATTRIBUTION-LEARNING-CAPACITY-INHERITANCE"
    report = {
        "schema": REPORT_SCHEMA,
        "status": "FORMAL-COMPLETE",
        "formal_status": status,
        "target_sha256": verified["target_sha256"],
        "criteria": asdict(criteria),
        "record_count": len(expected_keys),
        "source_count": len(sources),
        "qualified_source_count": qualified_count,
        "sources": sources,
        "claim_boundary": target["claim_boundary"],
    }
    assessment = {
        "schema": ASSESSMENT_SCHEMA,
        "status": status,
        "qualified": bool(qualified),
        "qualified_source_count": qualified_count,
        "required_source_count": criteria.required_source_count,
        "target_sha256": verified["target_sha256"],
        "claim_boundary": target["claim_boundary"],
    }
    execution = {
        "schema": EXECUTION_SCHEMA,
        "status": "COMPLETE",
        "expected_records": 64,
        "completed_records": len(expected_keys),
        "record_keys": sorted(expected_keys),
        "target_sha256": verified["target_sha256"],
    }
    output_root.mkdir(parents=True, exist_ok=True)
    _write_json(output_root / "formal_report.json", report)
    _write_json(output_root / "formal_assessment.json", assessment)
    _write_json(output_root / "execution.json", execution)
    return report, assessment, execution


def main() -> None:
    ap = argparse.ArgumentParser(description="SG-45 non-Lamarckian attribution-learning inheritance formal")
    sp = ap.add_subparsers(dest="cmd", required=True)
    v = sp.add_parser("verify-target"); v.add_argument("--target", type=Path, required=True); v.add_argument("--project", type=Path, default=Path("."))
    r = sp.add_parser("run-record"); r.add_argument("--target", type=Path, required=True); r.add_argument("--project", type=Path, default=Path(".")); r.add_argument("--seed", type=int, required=True); r.add_argument("--child-world", choices=sg45.CHILD_WORLDS, required=True); r.add_argument("--recoding", choices=sg45.RECODINGS, required=True); r.add_argument("--arm", choices=sg45.ARMS, required=True); r.add_argument("--runtime-dir", type=Path, required=True); r.add_argument("--output", type=Path, required=True)
    a = sp.add_parser("assemble-formal"); a.add_argument("--target", type=Path, required=True); a.add_argument("--record-dir", type=Path, required=True); a.add_argument("--output-root", type=Path, required=True); a.add_argument("--project", type=Path, default=Path("."))
    args = ap.parse_args()
    if args.cmd == "verify-target":
        print(json.dumps(verify_target(target_path=args.target, project_root=args.project), ensure_ascii=False, indent=2)); return
    if args.cmd == "run-record":
        d = run_formal_record(target_path=args.target, project_root=args.project, seed=args.seed, child_world=args.child_world, recoding=args.recoding, arm=args.arm, runtime_dir=args.runtime_dir)
        _write_json(args.output, d); print(json.dumps({"seed":args.seed,"child_world":args.child_world,"recoding":args.recoding,"arm":args.arm},ensure_ascii=False)); return
    report, assessment, execution = assemble_formal(target_path=args.target, record_dir=args.record_dir, output_root=args.output_root, project_root=args.project)
    print(json.dumps({"report":report,"assessment":assessment,"execution":execution}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
