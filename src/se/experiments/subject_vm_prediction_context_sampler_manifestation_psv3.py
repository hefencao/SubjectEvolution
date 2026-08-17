"""PRED-SV3 study-only sampler manifestation of frozen PRED-SV2 Action potentials.

No prediction/value/policy mechanism is added.  The experiment consumes the
tracked frozen PRED-SV2 raw records, then sends their already-qualified
SubjectVM Action potentials through the ordinary ParametricPolicy categorical
sampler using fresh paired counter-based draws.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action, ParametricPolicy
from . import subject_vm_prediction_relation_action_routing_par0 as par0
from . import subject_vm_prediction_context_generalized_value_action_psv2 as psv2
from .subject_vm_unified_graph_delayed_learning_g0 import _empty_information
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-SV3"
TARGET_SCHEMA = "se-subject-vm-pred-sv3-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-sv3-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-sv3-development-report-v1"
DEVELOPMENT_SEEDS = (69201, 69202, 69203, 69204, 69205, 69206, 69207, 69208)
UPSTREAM_SEEDS = psv2.DEVELOPMENT_SEEDS
UPSTREAM_ROOT = Path("studies/d1z_subject_vm_prediction_context_generalized_value_action_psv2_v1/frozen/raw")
UPSTREAM_TARGET = Path("studies/d1z_subject_vm_prediction_context_generalized_value_action_psv2_v1/target.json")
ACTION_A = int(Action.REST)
ACTION_B = int(Action.MOVE_RESOURCE)
REC0 = "a0_basis"
REC1 = "a1_basis"


@dataclass(frozen=True)
class Parameters:
    draws_per_carrier: int = 4
    sampled_pair_margin_min: float = 0.10
    supported_source_min: int = 8

    def validate(self) -> None:
        if self.draws_per_carrier != 4:
            raise ValueError("PRED-SV3 frozen draw budget changed")
        if self.sampled_pair_margin_min != 0.10:
            raise ValueError("PRED-SV3 frozen sampled margin changed")
        if self.supported_source_min != 8:
            raise ValueError("PRED-SV3 frozen support gate changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def _upstream_paths(project: Path) -> list[Path]:
    return [project / UPSTREAM_ROOT / f"seed_{seed}.json" for seed in UPSTREAM_SEEDS]


def _load_upstream(project: Path, source_index: int) -> dict[str, Any]:
    path = _upstream_paths(project)[source_index]
    rec = json.loads(path.read_text(encoding="utf-8"))
    digest = str(rec.get("record_sha256", ""))
    body = dict(rec); body.pop("record_sha256", None)
    if psv2._record_sha(body) != digest:
        raise ValueError(f"PRED-SV3 upstream record SHA mismatch: {path}")
    if int(rec["source_index"]) != int(source_index) or int(rec["seed"]) != int(UPSTREAM_SEEDS[source_index]):
        raise ValueError("PRED-SV3 upstream source identity mismatch")
    if not bool(rec.get("supported")):
        raise ValueError("PRED-SV3 requires supported frozen PRED-SV2 source")
    return rec


def target_payload(*, project: Path | None = None) -> dict[str, Any]:
    p = Parameters(); p.validate()
    upstream_manifest = None
    upstream_target_sha = None
    if project is not None:
        upstream_manifest = [
            {"source_index": i, "seed": int(seed), "path": str(path.relative_to(project)), "sha256": _sha256_file(path)}
            for i, (seed, path) in enumerate(zip(UPSTREAM_SEEDS, _upstream_paths(project)))
        ]
        upstream_doc = json.loads((project / UPSTREAM_TARGET).read_text(encoding="utf-8"))
        upstream_target_sha = upstream_doc["canonical_sha256"]
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "upstream_sv2_target": str(UPSTREAM_TARGET),
        "upstream_sv2_target_identity": upstream_target_sha,
        "upstream_sv2_raw_manifest": upstream_manifest,
        "parameters": asdict(p),
        "actions": {"candidate_a": ACTION_A, "candidate_b": ACTION_B},
        "protocol": {
            "upstream": "tracked frozen PRED-SV2 raw Action potentials only; no retraining/reinterpretation",
            "sampler": "existing ParametricPolicy ordinary eight-Action categorical kernel",
            "paired_randomness": "same formal run_seed, original carrier entity_id and draw tick across all causal arms",
            "draw_budget": "exactly 4 fresh categorical draws per frozen carrier",
            "arms": ["a0_basis intact", "a1_basis intact", "both mirror-context arms", "both action-feature-edge-cut arms", "both output-cut arms", "zero-potential reference"],
            "primary_manifestation": "source-level A0_count-A1_count sign and normalized count margin",
            "cuts": "action-feature-edge-cut and output-cut sampled actions must equal zero-potential reference action-by-action under paired random keys",
            "selection": "all upstream frozen carriers retained; no carrier/sample selection",
            "physical_outcome": "not evaluated in PRED-SV3",
        },
        "stop_conditions": [
            "Stop if any shared SubjectVM/runtime/config/storage/checkpoint/policy mechanism must change.",
            "Stop if frozen PRED-SV2 Action potentials must be altered/retrained or the ordinary eight-Action mask narrowed.",
            "Stop if paired arms do not preserve exact random keys and uniform draws.",
            "Stop if reciprocal or mirror-context sampled source count direction fails to follow the frozen PRED-SV2 probability direction.",
            "Stop if action-feature-edge-cut/output-cut sampled actions differ from zero-potential reference under paired keys.",
            "Stop if any frozen carrier is selected/dropped by sign, magnitude, fitness, lineage or sampled result.",
            "Even if positive, do not infer physical outcome correctness, general value, optimal control, planning, nonlinear generalization or TOPO-T0.",
        ],
        "support_conditions": [
            "All 8 frozen PRED-SV2 raw records are byte-identity bound and all 165 carriers retained.",
            "Exactly 4 fresh paired categorical draws per carrier use the ordinary eight-Action policy mask.",
            "Under a0_basis, sampled A0-A1 source count sign follows heldout base sign with normalized absolute margin >=0.10; a1_basis reverses it.",
            "Mirror-context sampled source count sign reverses each intact recoding with normalized absolute margin >=0.10.",
            "All comparison arms have exact-equal random keys/uniform draws.",
            "Action-feature-edge-cut and output-cut sampled actions equal zero-potential reference exactly under paired keys.",
            "All 8/8 sources satisfy the gates.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure_insufficient": "upstream PRED-SV2 potentials are frozen; only fresh categorical draws are added",
            "B_owner_missing": "existing ParametricPolicy categorical sampler already consumes SubjectVM residual",
            "C_value_system_absent": "only bounded frozen SG-57 resource0 semantics already embedded upstream are used",
            "D_selection_pressure_insufficient": "no new selection; every frozen carrier retained",
            "E_task_not_identifiable": "paired random keys, reciprocal recoding, mirror context and exact zero-potential cut references isolate sampler manifestation",
        },
        "claim_boundary": "bounded frozen PRED-SV2 learned-context/value Action potentials -> existing ordinary categorical sampled-Action manifestation only; no physical outcome correctness, general value, optimal control, planning, nonlinear/open-ended generalization or topology",
        "formal_evidence": False,
    }


SOURCE_IDENTITY_PATHS = (
    "src/se/policy.py",
    "src/se/random_api.py",
    "src/se/experiments/subject_vm_prediction_relation_action_routing_par0.py",
    "src/se/experiments/subject_vm_prediction_context_generalized_value_action_psv2.py",
    "src/se/experiments/subject_vm_prediction_context_sampler_manifestation_psv3.py",
    "tests/test_subject_vm_prediction_context_sampler_manifestation_experiment.py",
    "studies/d1z_subject_vm_prediction_context_sampler_manifestation_psv3_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_context_sampler_manifestation_psv3_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_context_sampler_manifestation_psv3_v1/owner_audit.json",
    "studies/d1z_subject_vm_prediction_context_sampler_manifestation_psv3_v1/LOCAL_RUN_COMMANDS.md",
    "docs/迭代/v0.193_PRED_SV3_非零上下文学习价值链到采样Action显化.md",
)


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload(project=project)
    payload["source_identity"] = [{"path": p, "sha256": _sha256_file(project / p)} for p in SOURCE_IDENTITY_PATHS]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(doc.get("canonical_sha256", ""))
    body = {k: v for k, v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-SV3 canonical SHA mismatch")
    expected = target_payload(project=project)
    for key, value in expected.items():
        if doc.get(key) != value:
            raise ValueError(f"PRED-SV3 frozen target field changed: {key}")
    ids = doc.get("source_identity", [])
    if [x.get("path") for x in ids] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-SV3 source identity path set changed")
    for item in ids:
        if _sha256_file(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-SV3 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(ids)}


def _policy_batch(potentials: np.ndarray, *, seed: int, tick: int, stable_ids: np.ndarray) -> dict[str, Any]:
    pots = np.asarray(potentials, dtype=np.float32)
    stable_ids = np.asarray(stable_ids, dtype=np.uint64)
    n = stable_ids.size
    if pots.shape != (n, len(Action)):
        raise ValueError("PRED-SV3 potentials must align with ordinary Action width")
    cfg = par0._policy_cfg(); policy = ParametricPolicy(cfg)
    active = np.arange(n, dtype=np.int32)
    info = replace(
        _empty_information(n),
        partner_energy=np.full((n, 1), 100.0, dtype=np.float32),
        partner_group_match=np.zeros((n, 1), dtype=bool),
        partner_mask=np.ones((n, 1), dtype=bool),
    )
    decision = policy.decide(
        active=active, stable_ids=stable_ids,
        energy=np.full(n, 100.0, dtype=np.float32), integrity=np.ones(n, dtype=np.float32), fertility=np.ones(n, dtype=np.float32),
        genotype=np.zeros((n, ParametricPolicy.genome_size_for_config(cfg)), dtype=np.float32), memory=np.zeros((n, 4), dtype=np.float32),
        local_resources=np.zeros((n, 4), dtype=np.float32), resource_gradient=(np.zeros(n, dtype=np.float32), np.zeros(n, dtype=np.float32)),
        danger_gradient=(np.zeros(n, dtype=np.float32), np.zeros(n, dtype=np.float32)), group_direction=(np.zeros(n, dtype=np.float32), np.zeros(n, dtype=np.float32)),
        partners=np.zeros((n, 1), dtype=np.int32), info=info, run_seed=int(seed), tick=int(tick), knowledge_plan=None,
        position_x=np.zeros(n, dtype=np.float32), position_y=np.zeros(n, dtype=np.float32), subject_vm_potentials=pots,
        capture_categorical_sampling_trace=True,
    )
    tr = decision.categorical_sampling_trace
    if tr is None:
        raise RuntimeError("PRED-SV3 requires categorical trace")
    return {
        "actions": [int(x) for x in np.asarray(decision.action).tolist()],
        "random_keys": [int(x) for x in np.asarray(tr.random_key).tolist()],
        "uniform_draws": [float(x) for x in np.asarray(tr.uniform_draw).tolist()],
        "action_mask": [[bool(y) for y in row] for row in np.asarray(decision.action_mask).tolist()],
        "genetic_logits_zero": bool(np.count_nonzero(np.asarray(decision.genetic_logits)) == 0),
        "knowledge_logits_zero": bool(np.count_nonzero(np.asarray(decision.knowledge_logits)) == 0),
    }


def _arm_potentials(upstream: dict[str, Any], recoding: str, arm: str) -> np.ndarray:
    carriers = upstream["recodings"][recoding]["carriers"]
    key = {
        "intact": "intact",
        "mirror_context": "mirror_context",
        "action_feature_edge_cut": "action_feature_edge_cut",
        "output_cut": "output_cut",
    }[arm]
    return np.asarray([c[key]["action_potentials"] for c in carriers], dtype=np.float32)


def _count_summary(actions: list[int]) -> dict[str, Any]:
    a = np.asarray(actions, dtype=np.int16)
    counts = np.bincount(a, minlength=len(Action))
    return {
        "counts": [int(x) for x in counts.tolist()],
        "a0_count": int(counts[ACTION_A]),
        "a1_count": int(counts[ACTION_B]),
        "a0_minus_a1": int(counts[ACTION_A] - counts[ACTION_B]),
        "total": int(a.size),
        "normalized_pair_margin": float((counts[ACTION_A] - counts[ACTION_B]) / max(a.size, 1)),
    }


def _build_record(*, project: Path, source_index: int, seed: int, target_sha256: str = "SMOKE") -> dict[str, Any]:
    p = Parameters(); p.validate()
    upstream = _load_upstream(project, source_index)
    carrier_ids = np.asarray([int(c["entity_id"]) for c in upstream["recodings"][REC0]["carriers"]], dtype=np.uint64)
    armspecs = [
        (REC0, "intact"), (REC1, "intact"),
        (REC0, "mirror_context"), (REC1, "mirror_context"),
        (REC0, "action_feature_edge_cut"), (REC1, "action_feature_edge_cut"),
        (REC0, "output_cut"), (REC1, "output_cut"),
    ]
    zero = np.zeros((carrier_ids.size, len(Action)), dtype=np.float32)
    arm_actions: dict[str, list[int]] = {f"{r}:{a}": [] for r, a in armspecs}
    zero_actions: list[int] = []
    draw_audit: list[dict[str, Any]] = []
    base_tick = 5_000_000 + int(source_index) * 100
    for draw_index in range(p.draws_per_carrier):
        tick = base_tick + draw_index
        reference = _policy_batch(zero, seed=seed, tick=tick, stable_ids=carrier_ids)
        zero_actions.extend(reference["actions"])
        paired_ok = True; mask_ok = all(all(row) for row in reference["action_mask"])
        owner_ok = reference["genetic_logits_zero"] and reference["knowledge_logits_zero"]
        for recoding, arm in armspecs:
            out = _policy_batch(_arm_potentials(upstream, recoding, arm), seed=seed, tick=tick, stable_ids=carrier_ids)
            arm_actions[f"{recoding}:{arm}"].extend(out["actions"])
            paired_ok &= out["random_keys"] == reference["random_keys"] and out["uniform_draws"] == reference["uniform_draws"]
            mask_ok &= all(all(row) for row in out["action_mask"])
            owner_ok &= out["genetic_logits_zero"] and out["knowledge_logits_zero"]
        draw_audit.append({
            "draw_index": draw_index, "tick": tick,
            "reference_random_keys": reference["random_keys"],
            "reference_uniform_draws": reference["uniform_draws"],
            "paired_randomness_exact": bool(paired_ok),
            "ordinary_eight_action_mask": bool(mask_ok),
            "genetic_knowledge_zero": bool(owner_ok),
        })
    arms = {k: {"actions": v, "summary": _count_summary(v)} for k, v in arm_actions.items()}
    zero_ref = {"actions": zero_actions, "summary": _count_summary(zero_actions)}
    record = {
        "schema": RECORD_SCHEMA, "stage": STAGE, "target_sha256": target_sha256,
        "seed": int(seed), "source_index": int(source_index), "upstream_seed": int(upstream["seed"]),
        "upstream_record_sha256": str(upstream["record_sha256"]), "heldout_context": upstream["heldout_context"],
        "heldout_base_value": float(upstream["heldout_base_value"]), "population_count": int(upstream["population_count"]),
        "draws_per_carrier": p.draws_per_carrier, "carrier_entity_ids": [int(x) for x in carrier_ids.tolist()],
        "draw_audit": draw_audit, "arms": arms, "zero_reference": zero_ref,
    }
    record["gates"] = _gates_from_record(record, p)
    record["supported"] = all(record["gates"].values())
    record["record_sha256"] = _record_sha(record)
    return record


def _gates_from_record(record: dict[str, Any], p: Parameters) -> dict[str, bool]:
    base = float(record["heldout_base_value"])
    expected = 1 if base > 0 else -1
    arms = record["arms"]
    def margin(key: str) -> float: return float(arms[key]["summary"]["normalized_pair_margin"])
    manifestation = (
        np.sign(margin(f"{REC0}:intact")) == expected
        and np.sign(margin(f"{REC1}:intact")) == -expected
        and abs(margin(f"{REC0}:intact")) >= p.sampled_pair_margin_min
        and abs(margin(f"{REC1}:intact")) >= p.sampled_pair_margin_min
    )
    mirror = (
        np.sign(margin(f"{REC0}:mirror_context")) == -expected
        and np.sign(margin(f"{REC1}:mirror_context")) == expected
        and abs(margin(f"{REC0}:mirror_context")) >= p.sampled_pair_margin_min
        and abs(margin(f"{REC1}:mirror_context")) >= p.sampled_pair_margin_min
    )
    zero_actions = record["zero_reference"]["actions"]
    cuts_exact = all(
        arms[f"{r}:{a}"]["actions"] == zero_actions
        for r in (REC0, REC1) for a in ("action_feature_edge_cut", "output_cut")
    )
    paired = all(bool(x["paired_randomness_exact"]) for x in record["draw_audit"])
    mask = all(bool(x["ordinary_eight_action_mask"]) for x in record["draw_audit"])
    owners = all(bool(x["genetic_knowledge_zero"]) for x in record["draw_audit"])
    upstream = len(record["carrier_entity_ids"]) == int(record["population_count"])
    return {k: bool(v) for k, v in {
        "upstream_population_exact": upstream,
        "fresh_draw_budget_exact": int(record["draws_per_carrier"]) == p.draws_per_carrier,
        "paired_randomness_exact": paired,
        "ordinary_eight_action_mask": mask,
        "policy_optional_owners_zero": owners,
        "context_reciprocal_sample_manifestation": manifestation,
        "mirror_context_sample_reversal": mirror,
        "zero_potential_cuts_exact_sample": cuts_exact,
    }.items()}


def run_record(*, project: Path, seed: int, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in DEVELOPMENT_SEEDS:
        raise ValueError("PRED-SV3 seed is not frozen")
    idx = DEVELOPMENT_SEEDS.index(int(seed))
    return _build_record(project=project, source_index=idx, seed=int(seed), target_sha256=target["canonical_sha256"])


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8")); p = Parameters(**doc["parameters"]); p.validate(); records = []
    for idx, seed in enumerate(doc["development_seeds"]):
        rec = json.loads((input_root / f"seed_{seed}.json").read_text(encoding="utf-8")); digest = rec.pop("record_sha256")
        if _record_sha(rec) != digest: raise ValueError(f"PRED-SV3 record SHA mismatch for seed {seed}")
        rec["record_sha256"] = digest
        if rec["target_sha256"] != doc["canonical_sha256"] or int(rec["source_index"]) != idx: raise ValueError("PRED-SV3 record identity mismatch")
        if _gates_from_record(rec, p) != rec["gates"]: raise ValueError("PRED-SV3 gate recomputation mismatch")
        records.append(rec)
    report = {
        "schema": REPORT_SCHEMA, "target_sha256": doc["canonical_sha256"], "record_count": len(records),
        "supported_sources": sum(bool(r["supported"]) for r in records), "required_sources": p.supported_source_min,
        "all_supported": all(bool(r["supported"]) for r in records),
        "sources": [{"seed": r["seed"], "source_index": r["source_index"], "heldout_context": r["heldout_context"], "heldout_base_value": r["heldout_base_value"], "population_count": r["population_count"], "supported": r["supported"], "record_sha256": r["record_sha256"]} for r in records],
    }
    report["report_sha256"] = _record_sha(report); _write_json(output, report); return report


def main() -> None:
    import argparse
    pa = argparse.ArgumentParser(); sub = pa.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write-target"); w.add_argument("--project", default="."); w.add_argument("--output", required=True)
    v = sub.add_parser("verify-target"); v.add_argument("--project", default="."); v.add_argument("--target", required=True)
    a = pa.parse_args(); result = write_target(project=Path(a.project).resolve(), output=Path(a.output).resolve()) if a.command == "write-target" else verify_target(project=Path(a.project).resolve(), target=Path(a.target).resolve()); print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__": main()
