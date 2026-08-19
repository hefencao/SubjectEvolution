"""ATTR-LQ1: layered ThoughtEvent qualification through final Action mapping.

LQ1 is a new preregistered successor to frozen-negative ATTR-LQ0.  It preserves
LQ0's combined learned-credit, causal paired-behaviour, and exact control gates,
but does not reuse LQ0's cross-world difference-of-Bernoulli-effect gate.
Instead it directly verifies that the learned stage credit reaches the final
sampled-policy Action logits and that this learned final-logit contribution
reweights with the physical causal world.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from . import subject_vm_layered_attribution_identifiability as li0
from . import subject_vm_layered_attribution_qualification as lq0
from . import subject_vm_layered_attribution_action_mapping as bm0
from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "ATTR-LQ1"
TARGET_SCHEMA = "se-subject-vm-attr-lq1-target-v1"
RECORD_SCHEMA = "se-subject-vm-attr-lq1-record-v1"
REPORT_SCHEMA = "se-subject-vm-attr-lq1-development-report-v1"
DEVELOPMENT_SEEDS = (73701, 73702, 73703, 73704, 73705, 73706, 73707, 73708)
DIAGNOSTIC_SEEDS_EXCLUDED = (73501, 73502, 73601, 73602, 73603, 73604, 73605, 73606, 73607, 73608)
WORLDS = lq0.WORLDS
RECODINGS = lq0.RECODINGS
ARMS = lq0.ARMS
REQUIRED_SUPPORTED_SOURCES = 7
MAPPING_TOL = 1e-5


@dataclass(frozen=True)
class Parameters:
    training_episodes: int = 96
    paired_probe_draws: int = 24
    max_microsteps: int = 1
    causal_combined_alignment_floor: float = 0.25
    pair_action_fraction_floor: float = 0.98

    def validate(self) -> None:
        if (self.training_episodes, self.paired_probe_draws, self.max_microsteps) != (96, 24, 1):
            raise ValueError("ATTR-LQ1 inherited experience/probe/microstep contract changed")
        if (self.causal_combined_alignment_floor, self.pair_action_fraction_floor) != (0.25, 0.98):
            raise ValueError("ATTR-LQ1 inherited SG-44/LQ0 cell criteria changed")

    def as_lq0(self) -> lq0.Parameters:
        return lq0.Parameters(**asdict(self))


def run_record(
    *,
    seed: int,
    world: str,
    recoding: str,
    arm: str,
    runtime_dir: Path,
    p: Parameters = Parameters(),
    target_sha256: str = "diagnostic-only",
) -> dict[str, Any]:
    p.validate()
    if world not in WORLDS or recoding not in RECODINGS or arm not in ARMS:
        raise ValueError("ATTR-LQ1 record identity invalid")
    lp = p.as_lq0()
    sim, responder, requester, obj, training = lq0._train(
        seed=seed, world=world, recoding=recoding, arm=arm, runtime_dir=runtime_dir, p=lp
    )
    storage = sim.subject_vm.storage
    assert storage is not None
    learned = storage.edge_learned_forward_gate_delta[responder, :14].astype(np.float64)
    ordinary = {s: li0._alignment(learned, stage=s, recoding=recoding, group="ordinary") for s in li0.WORLDS_TO_STAGES}
    internal = {s: li0._alignment(learned, stage=s, recoding=recoding, group="internal") for s in li0.WORLDS_TO_STAGES}
    combined = {s: ordinary[s] + internal[s] for s in li0.WORLDS_TO_STAGES}
    paired = {
        stage: lq0._paired(
            sim,
            responder=responder,
            requester=requester,
            object_index=obj,
            stage=stage,
            recoding=recoding,
            namespace=f"ATTR-LQ1|{world}|{recoding}|{arm}|{stage}",
            runtime_dir=runtime_dir / "paired",
            p=lp,
            seed=seed,
        )
        for stage in li0.WORLDS_TO_STAGES
    }
    mapping = None
    if arm == "intact":
        mapping = {
            stage: bm0.decompose_stage_mapping(
                sim,
                responder=responder,
                requester=requester,
                object_index=obj,
                stage=stage,
                recoding=recoding,
                namespace=f"ATTR-LQ1|{world}|{recoding}|{stage}",
                runtime_dir=runtime_dir / "mapping" / stage,
                seed=seed,
                p=lp,
            )
            for stage in li0.WORLDS_TO_STAGES
        }
    causal = sg38.EARLY_STAGE if world == "exposure-causal" else sg38.LATE_STAGE
    other = sg38.LATE_STAGE if causal == sg38.EARLY_STAGE else sg38.EARLY_STAGE
    rec = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target_sha256),
        "seed": int(seed),
        "world": world,
        "recoding": recoding,
        "arm": arm,
        "parameters": asdict(p),
        "causal_stage": causal,
        "noncausal_stage": other,
        "ordinary_alignment": ordinary,
        "internal_alignment": internal,
        "combined_alignment": combined,
        "causal_ordinary_alignment": ordinary[causal],
        "causal_internal_alignment": internal[causal],
        "causal_combined_alignment": combined[causal],
        "paired": paired,
        "causal_paired_effect": float(paired[causal]["effect"]),
        "mapping": mapping,
        "training": training,
        "audit": {
            "study_only": True,
            "shared_runtime_modified": False,
            "lq0_negative_preserved": True,
            "paired_observer_role": "causal behaviour + exact control isolation only",
            "cross_world_mapping_observer": "same-trained-state final sampled-policy logit decomposition",
        },
    }
    rec["record_sha256"] = _canonical_sha256({k: v for k, v in rec.items() if k != "record_sha256"})
    return rec


def _mapping_world_gates(record: dict[str, Any], causal: str) -> dict[str, bool]:
    mapping = record.get("mapping")
    if not isinstance(mapping, dict):
        return {"mapping_present": False}
    stage = mapping[causal]
    all_stages = list(mapping.values())
    return {
        "mapping_present": True,
        "causal_final_margin_delta_positive": float(stage["total_learned_final_margin_delta"]) > 0.0,
        "causal_exact_policy_probability_delta_positive": float(stage["intact_minus_both_cut_full_probability"]) > 0.0,
        "mapping_additive": max(abs(float(x["learned_additivity_residual"])) for x in all_stages) <= MAPPING_TOL,
        "both_cut_pair_margin_zero": max(abs(float(x["both_cut_subject_vm_pair_margin"])) for x in all_stages) <= 1e-6,
        "policy_sum_identity": max(
            float(v["policy"]["policy_sum_identity_error"])
            for x in all_stages for v in x["variants"].values()
        ) <= 1e-6,
    }


def assess_source(records: list[dict[str, Any]], p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    by = {(r["world"], r["recoding"], r["arm"]): r for r in records}
    gates: dict[str, bool] = {}
    recodings: dict[str, Any] = {}
    for recoding in RECODINGS:
        intact = {w: by[(w, recoding, "intact")] for w in WORLDS}
        world_rows: dict[str, Any] = {}
        for world in WORLDS:
            r = intact[world]
            causal = r["causal_stage"]
            controls = {a: by[(world, recoding, a)] for a in ARMS if a != "intact"}
            cut = controls["causal-recall-cut"]
            other = controls["noncausal-recall-cut"]
            iv = controls["internal-eligibility-cut"]
            zv = controls["zero-value"]
            wc = controls["plasticity-write-cut"]
            wg = {
                "microstep_exact": bool(r["training"]["microstep_exact"]),
                "pre_delayed_write_exact": bool(r["training"]["pre_delayed_write_exact"]),
                "pair_action_exposure": float(r["training"]["pair_action_fraction"]) >= p.pair_action_fraction_floor,
                "causal_combined_floor": float(r["causal_combined_alignment"]) >= p.causal_combined_alignment_floor,
                "causal_paired_effect_positive": float(r["paired"][causal]["effect"]) > 0.0,
                "causal_recall_cut_learned_zero": abs(float(cut["causal_combined_alignment"])) <= 1e-12,
                "causal_recall_cut_paired_zero": abs(float(cut["paired"][causal]["effect"])) <= 1e-12
                    and float(cut["paired"][causal]["action_equal_fraction"]) == 1.0
                    and float(cut["paired"][causal]["contained_equal_fraction"]) == 1.0,
                "other_stage_cut_preserves": float(other["causal_combined_alignment"]) >= p.causal_combined_alignment_floor
                    and float(other["paired"][causal]["effect"]) > 0.0,
                "zero_value_collapses": abs(float(zv["causal_combined_alignment"])) <= 1e-12
                    and abs(float(zv["paired"][causal]["effect"])) <= 1e-12,
                "write_cut_collapses": abs(float(wc["causal_combined_alignment"])) <= 1e-12
                    and abs(float(wc["paired"][causal]["effect"])) <= 1e-12,
                "internal_cut_isolates_internal": abs(float(iv["causal_internal_alignment"])) <= 1e-12
                    and abs(float(iv["causal_ordinary_alignment"])) > 0.0,
            }
            wg.update(_mapping_world_gates(r, causal))
            world_rows[world] = wg
            for key, value in wg.items():
                gates[f"{recoding}|{world}|{key}"] = bool(value)

        ex = intact["exposure-causal"]
        de = intact["defense-causal"]
        a = sg38.EARLY_STAGE
        b = sg38.LATE_STAGE
        combined_reweight = float(ex["combined_alignment"][a] - de["combined_alignment"][a] + de["combined_alignment"][b] - ex["combined_alignment"][b])
        def md(row: dict[str, Any], stage: str) -> float:
            return float(row["mapping"][stage]["total_learned_final_margin_delta"])
        mapping_reweight = float(md(ex, a) - md(de, a) + md(de, b) - md(ex, b))
        def pd(row: dict[str, Any], stage: str) -> float:
            return float(row["mapping"][stage]["intact_minus_both_cut_full_probability"])
        probability_reweight = float(pd(ex, a) - pd(de, a) + pd(de, b) - pd(ex, b))
        paired_reweight_observer = float(ex["paired"][a]["effect"] - de["paired"][a]["effect"] + de["paired"][b]["effect"] - ex["paired"][b]["effect"])
        gates[f"{recoding}|combined_reweight_positive"] = combined_reweight > 0.0
        gates[f"{recoding}|final_policy_margin_reweight_positive"] = mapping_reweight > 0.0
        recodings[recoding] = {
            "world_gates": world_rows,
            "combined_reweight": combined_reweight,
            "final_policy_learned_margin_reweight": mapping_reweight,
            "exact_policy_probability_reweight_observer": probability_reweight,
            "paired_physical_reweight_observer_only": paired_reweight_observer,
            "ordinary_reweight": float(ex["ordinary_alignment"][a] - de["ordinary_alignment"][a] + de["ordinary_alignment"][b] - ex["ordinary_alignment"][b]),
            "internal_reweight": float(ex["internal_alignment"][a] - de["internal_alignment"][a] + de["internal_alignment"][b] - ex["internal_alignment"][b]),
        }
    return {"gates": gates, "supported": bool(all(gates.values())), "recodings": recodings}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/experiments/subject_vm_layered_attribution_qualification_lq1.py",
    "src/se/experiments/subject_vm_layered_attribution_action_mapping.py",
    "src/se/experiments/subject_vm_layered_attribution_qualification.py",
    "src/se/experiments/subject_vm_layered_attribution_identifiability.py",
    "src/se/experiments/subject_vm_layered_control_identifiability.py",
    "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
    "tests/test_subject_vm_thought_event_attr_lq1_action_mapping.py",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/run_record.py",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/run_development.py",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/independent_assessment.py",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/LOCAL_RUN_COMMANDS.md",
    "studies/d1z_subject_vm_layered_attribution_action_mapping_abm0_v1/frozen/action_mapping_audit.json",
    "docs/results/ATTR_BM0_LAYERED_ATTRIBUTION_ACTION_MAPPING_ROOT_CAUSE.md",
    "docs/迭代/v0.193_ATTR_LQ1_最终Action映射分层归因资格化.md",
)


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seeds_excluded": list(DIAGNOSTIC_SEEDS_EXCLUDED),
        "parameters": asdict(p),
        "required_supported_sources": REQUIRED_SUPPORTED_SOURCES,
        "stop_conditions": [
            "Stop if LQ1 requires any shared runtime, attribution owner, selector, value/Q/planner/memory/world/topology change.",
            "Stop if causal paired learned-path behaviour or exact recall/value/write controls regress; do not replace physical causality with logit-only evidence.",
            "Stop if the inherited 0.25 combined floor, 96 episodes, 24 paired draws, or 7/8 source aggregation must be changed after freeze.",
            "Stop if fewer than 7 of 8 fresh 73701..73708 sources qualify; no additional seeds/experience/probe draws may rescue the frozen panel.",
        ],
        "support_conditions": [
            "Within each qualified source, both recodings/worlds retain LQ0 cell gates: combined>=0.25, positive causal paired learned-path physical effect, exact paired recall/value/write controls, and internal-cut isolation.",
            "For each intact world/stage, same-trained-state final sampled-policy decomposition shows the learned path changes the causal contained-vs-exposed Action logit margin and exact contained Action probability in the learned direction; both-cut returns zero SubjectVM pair margin.",
            "For each recoding, combined early/late learned attribution reweight and learned contribution to final Action logit-margin reweight are positive in the causal-world direction.",
            "The 24-draw cross-world difference of paired physical effect magnitudes is observer-only, not a qualification gate; physical causality remains gated per causal world/stage.",
            "At least 7 of 8 fresh 73701..73708 sources qualify and an independent raw-only assessor reproduces the result.",
        ],
        "protocol": {
            "training_episodes": 96,
            "paired_probe_draws": 24,
            "max_microsteps": 1,
            "worlds": list(WORLDS),
            "recodings": list(RECODINGS),
            "arms": list(ARMS),
            "record_count_per_seed": 24,
            "fresh_source_count": 8,
            "source_aggregation": "require >=7/8 qualified fresh sources",
            "mapping_probe": "same trained model; same deterministic probe tick; intact/ordinary-cut/internal-cut/both-cut; final policy logits read from existing PolicyDecision diagnostics",
        },
        "interpretation": "new qualification only; LQ0 remains frozen 5/8 NOT_SUPPORTED. LQ1 asks the original layered ThoughtEvent capability with final Action mapping explicitly identified rather than requiring a non-necessary cross-world ranking of finite Bernoulli ablation magnitudes.",
        "claim_boundary": "controlled-value robbery early/late distributed ThoughtEvent attribution reaches ordinary sampled Action and physical custody behaviour; no per-subdepth same-sign claim, general value, selected-locus owner, arbitrary-depth correctness, Q/planner/memory/topology",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [{"path": path, "sha256": _sha(project / path)} for path in SOURCE_IDENTITY_PATHS]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text())
    canonical = str(payload["canonical_sha256"])
    body = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("ATTR-LQ1 canonical SHA mismatch")
    for key, value in target_payload().items():
        if payload.get(key) != value:
            raise ValueError(f"ATTR-LQ1 frozen target field changed: {key}")
    identities = payload["source_identity"]
    if [x["path"] for x in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("ATTR-LQ1 source identity path set changed")
    for item in identities:
        if _sha(project / item["path"]) != item["sha256"]:
            raise ValueError(f"ATTR-LQ1 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verified = verify_target(project=project, target=target)
    expected = {(w, r, a) for w in WORLDS for r in RECODINGS for a in ARMS}
    sources = []
    hashes = {}
    for seed in DEVELOPMENT_SEEDS:
        rows = []
        for path in sorted(raw_root.glob(f"{seed}__*.json")):
            rec = json.loads(path.read_text())
            digest = rec.pop("record_sha256")
            if _canonical_sha256(rec) != digest:
                raise ValueError(f"ATTR-LQ1 record SHA mismatch: {path.name}")
            rec["record_sha256"] = digest
            if rec.get("target_sha256") != verified["target_sha256"]:
                raise ValueError(f"ATTR-LQ1 target mismatch: {path.name}")
            rows.append(rec); hashes[path.name] = digest
        if {(r["world"], r["recoding"], r["arm"]) for r in rows} != expected or len(rows) != len(expected):
            raise ValueError(f"ATTR-LQ1 incomplete source {seed}: {len(rows)}")
        assessment = assess_source(rows, Parameters())
        sources.append({"seed": seed, "supported": bool(assessment["supported"]), "gates": assessment["gates"], "recodings": assessment["recodings"]})
    count = sum(int(x["supported"]) for x in sources)
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": verified["target_sha256"],
        "source_count": len(sources),
        "required_supported_sources": REQUIRED_SUPPORTED_SOURCES,
        "supported_source_count": count,
        "supported": bool(count >= REQUIRED_SUPPORTED_SOURCES),
        "sources": sources,
        "record_sha256": hashes,
        "claim_boundary": target_payload()["claim_boundary"],
    }
    _write_json(output, report)
    return report
