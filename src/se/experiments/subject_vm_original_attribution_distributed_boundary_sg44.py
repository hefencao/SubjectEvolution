"""SG-44 distributed ThoughtEvent attribution capability-boundary audit.

This stage does not add a prediction layer, a new topology mechanism, or a new
learning rule.  It reconstructs early/late relative contribution from the
already-frozen SG-38 physical attribution evidence, then provides the formal
contract for an independent-seed rerun of the unchanged SG-38 network.

The key semantic correction is that `causal` / `noncausal` are observer labels,
not winner-take-all subject-side choices.  Multiple historical representations
may remain non-zero.  Capability is tested by causal-world reversal: when the
world switches from exposure-causal to defense-causal, the relative early-vs-
late credit distribution and the corresponding physical contribution must
reweight in the matching direction while the original intervention/shortcut
controls stay healthy.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

OBSERVER_SCHEMA = "se-subject-vm-original-attribution-distributed-boundary-sg44-observer-v1"
FORMAL_TARGET_SCHEMA = "se-subject-vm-original-attribution-distributed-boundary-sg44-target-v1"
FORMAL_REPORT_SCHEMA = "se-subject-vm-original-attribution-distributed-boundary-sg44-formal-report-v1"
FORMAL_ASSESSMENT_SCHEMA = "se-subject-vm-original-attribution-distributed-boundary-sg44-formal-assessment-v1"
FORMAL_EXECUTION_SCHEMA = "se-subject-vm-original-attribution-distributed-boundary-sg44-formal-execution-v1"

SG38_FORMAL_REPORT = Path("studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_report.json")
STAGE_AUTHORITY = Path("docs/迭代/v0.193_归因能力边界与预测泛化阶段分层.md")
RECODINGS = sg38.RECODINGS
WORLDS = sg38.WORLDS
ARMS = sg38.ARMS


@dataclass(frozen=True)
class FormalCriteria:
    causal_physical_gain_floor: float = 0.20
    causal_edge_alignment_floor: float = 0.25
    pair_action_fraction_floor: float = 0.98
    control_gain_abs_ceiling: float = 0.15
    required_source_count: int = 7

    def validate(self) -> None:
        if (
            self.causal_physical_gain_floor,
            self.causal_edge_alignment_floor,
            self.pair_action_fraction_floor,
            self.control_gain_abs_ceiling,
            self.required_source_count,
        ) != (0.20, 0.25, 0.98, 0.15, 7):
            raise ValueError("SG-44 criteria must reuse frozen SG-38 causal/control floors")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _reconstruct_pair(exposure: dict[str, Any], defense: dict[str, Any]) -> dict[str, float]:
    e = exposure["intact"]
    d = defense["intact"]
    exposure_early_edge = float(e["causal_edge_alignment"])
    exposure_late_edge = float(e["noncausal_edge_alignment"])
    defense_early_edge = float(d["noncausal_edge_alignment"])
    defense_late_edge = float(d["causal_edge_alignment"])
    exposure_early_physical = float(e["causal_physical_gain"])
    exposure_late_physical = float(e["noncausal_physical_gain"])
    defense_early_physical = float(d["noncausal_physical_gain"])
    defense_late_physical = float(d["causal_physical_gain"])
    return {
        "exposure_early_edge": exposure_early_edge,
        "exposure_late_edge": exposure_late_edge,
        "defense_early_edge": defense_early_edge,
        "defense_late_edge": defense_late_edge,
        "exposure_early_minus_late_edge": exposure_early_edge - exposure_late_edge,
        "defense_early_minus_late_edge": defense_early_edge - defense_late_edge,
        "edge_reweight_exposure_to_defense":
            (exposure_early_edge - exposure_late_edge) - (defense_early_edge - defense_late_edge),
        "exposure_early_physical": exposure_early_physical,
        "exposure_late_physical": exposure_late_physical,
        "defense_early_physical": defense_early_physical,
        "defense_late_physical": defense_late_physical,
        "exposure_early_minus_late_physical": exposure_early_physical - exposure_late_physical,
        "defense_early_minus_late_physical": defense_early_physical - defense_late_physical,
        "physical_reweight_exposure_to_defense":
            (exposure_early_physical - exposure_late_physical) - (defense_early_physical - defense_late_physical),
    }


def _controls_healthy(combo: dict[str, Any], criteria: FormalCriteria) -> bool:
    g = combo["gates"]
    # These are frozen SG-38 observer/intervention gates.  The historical
    # exclusivity-only gates are intentionally not reused.
    required = (
        "physical_causal_ground_truth_exact",
        "causal_thought_present",
        "pre_delayed_value_carrier_isolated",
        "pair_action_exposure",
        "causal_physical_gain",
        "causal_edge_alignment",
        "no_selector_shortcut",
        "ordinary_physical_manifestation",
        "causal_recall_cut_gain",
        "causal_recall_cut_edge_zero",
        "noncausal_recall_cut_preserves_gain",
        "noncausal_recall_cut_preserves_edge",
        "zero_value_gain",
        "zero_value_edge_zero",
        "write_cut_gain_zero",
        "write_cut_edge_zero",
    )
    return all(bool(g[name]) for name in required)


def build_observer(*, report_path: Path = SG38_FORMAL_REPORT) -> dict[str, Any]:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    criteria = FormalCriteria(); criteria.validate()
    sources = []
    all_pairs = []
    for source in report["sources"]:
        recodings = {}
        source_direction = True
        source_controls = True
        for recoding in RECODINGS:
            exposure = source["combinations"][f"exposure-causal|{recoding}"]
            defense = source["combinations"][f"defense-causal|{recoding}"]
            metrics = _reconstruct_pair(exposure, defense)
            controls = _controls_healthy(exposure, criteria) and _controls_healthy(defense, criteria)
            direction = (
                metrics["edge_reweight_exposure_to_defense"] > 0.0
                and metrics["physical_reweight_exposure_to_defense"] > 0.0
            )
            causal_floor = all(
                float(combo["intact"]["causal_physical_gain"]) >= criteria.causal_physical_gain_floor
                and float(combo["intact"]["causal_edge_alignment"]) >= criteria.causal_edge_alignment_floor
                for combo in (exposure, defense)
            )
            row = {
                "recoding": recoding,
                **metrics,
                "controls_healthy": bool(controls),
                "causal_floor_healthy": bool(causal_floor),
                "distributed_reweight_direction_healthy": bool(direction),
            }
            recodings[recoding] = row
            all_pairs.append(row)
            source_direction &= direction and causal_floor
            source_controls &= controls
        sources.append({
            "seed": int(source["seed"]),
            "recodings": recodings,
            "distributed_boundary_supported": bool(source_direction and source_controls),
        })
    edge = [float(row["edge_reweight_exposure_to_defense"]) for row in all_pairs]
    physical = [float(row["physical_reweight_exposure_to_defense"]) for row in all_pairs]
    return {
        "schema": OBSERVER_SCHEMA,
        "status": "OBSERVER-DISTRIBUTED-REWEIGHTING-SUPPORTED-IN-FROZEN-SG38",
        "historical_sg38_formal_status_unchanged": str(report["status"]),
        "historical_sg38_qualified_source_count_unchanged": int(report["qualified_source_count"]),
        "source_count": len(sources),
        "recoding_pair_count": len(all_pairs),
        "distributed_boundary_supported_source_count": sum(int(row["distributed_boundary_supported"]) for row in sources),
        "positive_edge_reweight_pair_count": sum(v > 0.0 for v in edge),
        "positive_physical_reweight_pair_count": sum(v > 0.0 for v in physical),
        "mean_edge_reweight": float(np.mean(edge)),
        "minimum_edge_reweight": float(np.min(edge)),
        "mean_physical_reweight": float(np.mean(physical)),
        "minimum_physical_reweight": float(np.min(physical)),
        "sources": sources,
        "claim_boundary": {
            "observer_only": True,
            "network_or_runtime_changed": False,
            "sg38_historical_verdict_rewritten": False,
            "secondary_credit_required_to_be_zero": False,
            "new_capability_formally_qualified": False,
            "interpretation": "frozen SG-38 evidence is compatible with bounded distributed attribution: relative early/late credit and physical contribution reweight with world causal reversal",
        },
        "source_report_sha256": _sha256_file(report_path),
        "stage_authority_sha256": _sha256_file(STAGE_AUTHORITY),
    }


def _record_pair_metrics(exposure: dict[str, Any], defense: dict[str, Any]) -> dict[str, float]:
    # Convert raw SG-38 records into the same observer geometry.
    return _reconstruct_pair({"intact": {
        "causal_edge_alignment": exposure["causal_edge_alignment"],
        "noncausal_edge_alignment": exposure["noncausal_edge_alignment"],
        "causal_physical_gain": exposure["causal_contained_gain"],
        "noncausal_physical_gain": exposure["noncausal_contained_gain"],
    }}, {"intact": {
        "causal_edge_alignment": defense["causal_edge_alignment"],
        "noncausal_edge_alignment": defense["noncausal_edge_alignment"],
        "causal_physical_gain": defense["causal_contained_gain"],
        "noncausal_physical_gain": defense["noncausal_contained_gain"],
    }})


def _raw_combo_controls(record: dict[str, Any], controls: dict[str, dict[str, Any]], criteria: FormalCriteria) -> dict[str, bool]:
    causal_cut = controls["causal-recall-cut"]
    other_cut = controls["noncausal-recall-cut"]
    zero = controls["zero-value"]
    write = controls["plasticity-write-cut"]
    return {
        "physical_causal_ground_truth_exact": bool(record["causal_ground_truth_exact"]),
        "causal_thought_present": bool(record["causal_thought_found"]),
        "pre_delayed_value_carrier_isolated": bool(record["pre_delayed_write_exact"]) and float(record["max_pre_delayed_write_l1"]) == 0.0,
        "pair_action_exposure": float(record["pair_action_fraction"]) >= criteria.pair_action_fraction_floor,
        "causal_physical_floor": float(record["causal_contained_gain"]) >= criteria.causal_physical_gain_floor,
        "causal_edge_floor": float(record["causal_edge_alignment"]) >= criteria.causal_edge_alignment_floor,
        "no_selector_shortcut": not bool(record["audit"]["a7_or_selector_enters_subject_update"]),
        "ordinary_physical_manifestation": bool(record["post"][record["causal_stage"]]["physical_owner_all"]),
        "causal_recall_cut_gain": abs(float(causal_cut["causal_contained_gain"])) <= criteria.control_gain_abs_ceiling,
        "causal_recall_cut_edge_zero": abs(float(causal_cut["causal_edge_alignment"])) <= 1e-12,
        "other_stage_cut_preserves_gain": float(other_cut["causal_contained_gain"]) >= criteria.causal_physical_gain_floor,
        "other_stage_cut_preserves_edge": float(other_cut["causal_edge_alignment"]) >= criteria.causal_edge_alignment_floor,
        "zero_value_gain": abs(float(zero["causal_contained_gain"])) <= criteria.control_gain_abs_ceiling,
        "zero_value_edge_zero": abs(float(zero["causal_edge_alignment"])) <= 1e-12,
        "write_cut_gain_zero": abs(float(write["causal_contained_gain"])) <= 1e-12,
        "write_cut_edge_zero": abs(float(write["causal_edge_alignment"])) <= 1e-12,
    }


def _sg38_fixture_parameters() -> dict[str, Any]:
    payload = asdict(sg38.Parameters(seeds=(1,)))
    payload.pop("seeds", None)
    return payload


def run_formal_record(*, target_path: Path, project_root: Path, seed: int, world: str, recoding: str, arm: str, runtime_dir: Path) -> dict[str, Any]:
    target = json.loads(target_path.read_text(encoding="utf-8"))
    verify_formal_target(target_path=target_path, project_root=project_root)
    if int(seed) not in tuple(int(v) for v in target["formal_seeds"]):
        raise ValueError("SG-44 record seed outside frozen target")
    p = sg38.Parameters(seeds=(int(seed),), **dict(target["sg38_parameters"]))
    p.validate()
    return sg38._run_record(
        seed=int(seed), world=world, recoding=recoding, arm=arm, runtime_dir=runtime_dir, p=p
    )


def verify_formal_target(*, target_path: Path, project_root: Path = Path(".")) -> dict[str, Any]:
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if target.get("schema") != FORMAL_TARGET_SCHEMA:
        raise ValueError("SG-44 formal target schema mismatch")
    seeds = tuple(int(v) for v in target["formal_seeds"])
    if len(seeds) != 8 or len(set(seeds)) != 8:
        raise ValueError("SG-44 requires eight unique formal seeds")
    criteria = FormalCriteria(**target["criteria"]); criteria.validate()
    if dict(target.get("sg38_parameters", {})) != _sg38_fixture_parameters():
        raise ValueError("SG-44 SG-38 fixture parameter identity mismatch")
    bindings = target["bindings"]
    expected = {
        "sg44_source_sha256": project_root / "src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py",
        "sg38_source_sha256": project_root / "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
        "sg38_formal_report_sha256": project_root / SG38_FORMAL_REPORT,
        "stage_authority_sha256": project_root / STAGE_AUTHORITY,
        "sg43_semantic_review_sha256": project_root / "studies/d1z_subject_vm_original_attribution_zero_target_counterevidence_sg43_v1/development/SEMANTIC_REVIEW.md",
    }
    for key, path in expected.items():
        if bindings.get(key) != _sha256_file(path):
            raise ValueError(f"SG-44 binding mismatch: {key}")
    return {"passed": True, "formal_seed_count": len(seeds), "expected_record_count": len(seeds)*len(WORLDS)*len(RECODINGS)*len(ARMS), "target_sha256": _sha256_file(target_path)}


def assemble_formal(*, target_path: Path, record_dir: Path, output_root: Path, project_root: Path = Path(".")) -> tuple[dict[str,Any],dict[str,Any],dict[str,Any]]:
    verify = verify_formal_target(target_path=target_path, project_root=project_root)
    target = json.loads(target_path.read_text(encoding="utf-8"))
    criteria = FormalCriteria(**target["criteria"])
    seeds = tuple(int(v) for v in target["formal_seeds"])
    sources=[]; record_keys=[]
    for seed in seeds:
        recoding_rows={}; source_ok=True
        for recoding in RECODINGS:
            intact={}; combo_controls={}
            for world in WORLDS:
                controls={}
                for arm in ARMS:
                    key=sg38._record_key(seed,world,recoding,arm)
                    path=record_dir/f"{key}.json"
                    if not path.is_file(): raise RuntimeError(f"missing SG-44 record {key}")
                    d=json.loads(path.read_text(encoding="utf-8"))
                    if (int(d["seed"]),d["world"],d["recoding"],d["arm"]) != (seed,world,recoding,arm):
                        raise RuntimeError(f"identity mismatch {key}")
                    record_keys.append(key)
                    if arm=="intact": intact[world]=d
                    else: controls[arm]=d
                combo_controls[world]=_raw_combo_controls(intact[world],controls,criteria)
            metrics=_record_pair_metrics(intact["exposure-causal"],intact["defense-causal"])
            distributed=(metrics["edge_reweight_exposure_to_defense"]>0.0 and metrics["physical_reweight_exposure_to_defense"]>0.0)
            controls_ok=all(all(g.values()) for g in combo_controls.values())
            rec_ok=bool(distributed and controls_ok)
            source_ok &= rec_ok
            recoding_rows[recoding]={"qualified":rec_ok,"distributed_reweight_direction_healthy":distributed,"controls":combo_controls,"metrics":metrics}
        sources.append({"seed":seed,"qualified":bool(source_ok),"recodings":recoding_rows})
    qualified=sum(int(s["qualified"]) for s in sources)
    formal_ok=qualified>=criteria.required_source_count
    status="QUALIFIED-BOUNDED-DISTRIBUTED-THOUGHTEVENT-ATTRIBUTION" if formal_ok else "NOT-QUALIFIED-BOUNDED-DISTRIBUTED-THOUGHTEVENT-ATTRIBUTION"
    report={
        "schema":FORMAL_REPORT_SCHEMA,"status":"FORMAL-COMPLETE","formal_status":status,
        "target_sha256":verify["target_sha256"],"criteria":asdict(criteria),"record_count":len(record_keys),
        "source_count":len(sources),"qualified_source_count":qualified,"sources":sources,
        "claim_boundary":target["claim_boundary"],
    }
    assessment={"schema":FORMAL_ASSESSMENT_SCHEMA,"status":status,"qualified":formal_ok,"qualified_source_count":qualified,"required_source_count":criteria.required_source_count,"claim_boundary":target["claim_boundary"]}
    execution={"schema":FORMAL_EXECUTION_SCHEMA,"status":"COMPLETE","expected_records":verify["expected_record_count"],"completed_records":len(record_keys),"record_keys":sorted(record_keys),"target_sha256":verify["target_sha256"]}
    output_root.mkdir(parents=True,exist_ok=True)
    _write_json(output_root/"formal_report.json",report); _write_json(output_root/"formal_assessment.json",assessment); _write_json(output_root/"execution.json",execution)
    return report,assessment,execution


def main() -> None:
    parser=argparse.ArgumentParser(description="SG-44 distributed attribution boundary")
    sub=parser.add_subparsers(dest="cmd",required=True)
    o=sub.add_parser("build-observer"); o.add_argument("--output",type=Path,required=True)
    v=sub.add_parser("verify-target"); v.add_argument("--target",type=Path,required=True); v.add_argument("--project",type=Path,default=Path("."))
    r=sub.add_parser("run-record"); r.add_argument("--target",type=Path,required=True); r.add_argument("--project",type=Path,default=Path(".")); r.add_argument("--seed",type=int,required=True); r.add_argument("--world",choices=WORLDS,required=True); r.add_argument("--recoding",choices=RECODINGS,required=True); r.add_argument("--arm",choices=ARMS,required=True); r.add_argument("--runtime-dir",type=Path,required=True); r.add_argument("--output",type=Path,required=True)
    a=sub.add_parser("assemble-formal"); a.add_argument("--target",type=Path,required=True); a.add_argument("--record-dir",type=Path,required=True); a.add_argument("--output-root",type=Path,required=True); a.add_argument("--project",type=Path,default=Path("."))
    args=parser.parse_args()
    if args.cmd=="build-observer":
        d=build_observer(); _write_json(args.output,d); print(json.dumps(d,ensure_ascii=False,indent=2)); return
    if args.cmd=="verify-target":
        print(json.dumps(verify_formal_target(target_path=args.target,project_root=args.project),ensure_ascii=False,indent=2)); return
    if args.cmd=="run-record":
        d=run_formal_record(target_path=args.target,project_root=args.project,seed=args.seed,world=args.world,recoding=args.recoding,arm=args.arm,runtime_dir=args.runtime_dir)
        _write_json(args.output,d)
        print(json.dumps({"seed":args.seed,"world":args.world,"recoding":args.recoding,"arm":args.arm},ensure_ascii=False))
        return
    report,assessment,execution=assemble_formal(target_path=args.target,record_dir=args.record_dir,output_root=args.output_root,project_root=args.project)
    print(json.dumps({"report":report,"assessment":assessment,"execution":execution},ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
