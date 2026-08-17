"""PRED-CR0 study-only read-only candidate relation probe.

This experiment deliberately adds no shared SubjectVM runtime mechanism.  It
feeds two already graph-interpreted PRED-CI0 candidate signals into ordinary
input ports on an isolated storage clone and observes a generic relation-node
state produced by existing signed graph edges/operators.  No Action output,
winner, utility scalar, sampler, or topology mutation is involved.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..subject_vm import ACTIVATION_PHASE_MASK, OP_LINEAR, SUBJECT_VM_FEEDBACK_ACTION_WIDTH
from ..subject_vm.activation import execute_activation
from . import subject_vm_prediction_candidate_interpretation_pci0 as pci0
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-CR0"
TARGET_SCHEMA = "se-subject-vm-pred-cr0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-cr0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-cr0-development-report-v1"
DEVELOPMENT_SEEDS = (68501, 68502, 68503, 68504, 68505, 68506, 68507, 68508)

LEFT_INPUT_PORT = 14
RIGHT_INPUT_PORT = 15
LEFT_NODE = 8
RIGHT_NODE = 9
RELATION_NODE = 10
LEFT_EDGE = 6
RIGHT_EDGE = 7


@dataclass(frozen=True)
class Parameters:
    common_shift: float = 0.375
    relation_abs_error_max: float = 1.0e-6
    antisymmetry_abs_error_max: float = 1.0e-6
    common_mode_abs_diff_max: float = 1.0e-6
    cut_abs_error_max: float = 1.0e-6
    upstream_interpretation_abs_error_max: float = 0.02

    def validate(self) -> None:
        if self.common_shift != 0.375:
            raise ValueError("PRED-CR0 frozen common shift changed")
        if any(
            value != expected
            for value, expected in (
                (self.relation_abs_error_max, 1.0e-6),
                (self.antisymmetry_abs_error_max, 1.0e-6),
                (self.common_mode_abs_diff_max, 1.0e-6),
                (self.cut_abs_error_max, 1.0e-6),
                (self.upstream_interpretation_abs_error_max, 0.02),
            )
        ):
            raise ValueError("PRED-CR0 frozen thresholds changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def _graph_sign(seed: int) -> float:
    return 1.0 if int(seed) % 2 else -1.0


def _expected_relation(*, seed: int, left: float, right: float) -> float:
    return _graph_sign(seed) * (float(left) - float(right))


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "upstream_component": "PRED-CI0 frozen mechanism reused; no shared SubjectVM runtime/config/storage/checkpoint delta for PRED-CR0",
        "upstream_target_fact_index": int(pci0.RESOURCE0_FACT),
        "parameters": asdict(p),
        "relation_scaffold": {
            "left_input_port": LEFT_INPUT_PORT,
            "right_input_port": RIGHT_INPUT_PORT,
            "left_node": LEFT_NODE,
            "right_node": RIGHT_NODE,
            "relation_node": RELATION_NODE,
            "left_edge": LEFT_EDGE,
            "right_edge": RIGHT_EDGE,
            "operator": "OP_LINEAR",
            "edge_gates": "(+graph_sign, -graph_sign), graph_sign odd seed:+1/even seed:-1",
            "readout": "raw relation-node state only; no output port",
        },
        "protocol": {
            "heldout_fold": "seed index modulo 4, identical low-dimensional upstream relation as PRED-CI0",
            "heldout_direct_outcome_samples": 0,
            "upstream_candidate_interpretation": "train PRED-CI0 style on three contexts, obtain A0/A1 heldout interpretations before any probe Action sampling/commit",
            "relation_execution": "for each probe create a fresh clone of the same live runtime, configure only ordinary input carriers and signed graph edges, execute ordinary activation with candidate interpretations in ports 14/15, read relation-node state, discard clone",
            "pair_order_control": "feed (right,left) through the same ordered-pair ports; relation must negate",
            "graph_sign_intervention": "holding the exact same left/right candidate interpretation values fixed, invert only the two CR0 relation-edge signs; relation must negate",
            "candidate_fact_swap_control": "reuse PRED-CI0 swapped-fact interpretations; relation must negate relative to intact",
            "common_mode_control": f"add +{p.common_shift} to both left/right signals; relation must remain unchanged",
            "causal_cuts": ["left edge=0", "right edge=0", "relation node unexpressed"],
            "graph_sign_control": "odd/even seed parameterization remains, but ownership is identified only by the within-record same-input relation-edge sign-flip intervention",
            "relation_node_slot_control": "swap physical left/right carrier node slots while preserving ordered-pair roles",
            "physical_action_slot_control": "reuse PRED-CI0 action-source-node permutation and compare Action-aligned interpretations/relation",
            "raw_live_state_audit": "store full live storage/prediction-owner arrays before/after every relation probe; relation execution only touches discarded clones",
        },
        "stop_conditions": [
            "Stop if a hard-coded subtraction/comparator/winner, Action output port, policy sampler/logit merge, utility/Q scalar, or topology mutation is required by the runtime path.",
            "Stop if relation polarity follows Action ID/fixture winner rather than candidate interpretation values plus ordinary graph edge parameters.",
            "Stop if pair-order or upstream candidate-fact swap fails antisymmetry, or common-mode shift changes the controlled difference relation beyond tolerance.",
            "Stop if left/right/readout cuts do not causally remove their frozen ordinary-graph contributions.",
            "Stop if physical Action-node or relation-carrier-node slot permutation changes the aligned relation beyond tolerance.",
            "Stop if live storage/prediction arrays change or any relation probe produces nonzero Action potentials.",
            "Even if all gates pass, do not infer ranking/winner/preference/Action routing/planning or open TOPO-T0.",
        ],
        "support_conditions": [
            "Upstream PRED-CI0 candidate interpretations stay within 0.02 of the frozen controlled interpretation relation with zero heldout direct outcome samples.",
            "Ordinary graph relation-node state matches graph_sign*(left-right) within 1e-6 for every seed without any shared runtime change.",
            "Pair-order and upstream candidate-fact swaps are antisymmetric within 1e-6; +0.375 common shift preserves relation within 1e-6.",
            "Left/right cuts match their one-sided ordinary graph contribution and relation-node cut is exact-zero within 1e-6.",
            "Physical Action-node and relation-carrier-node slot permutations preserve aligned relation within 1e-6.",
            "Live storage/prediction state is exact-equal before/after and all relation-probe Action potentials are exact-zero.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure_insufficient": "reuse PRED-CI0 heldout zero-outcome candidate interpretations; no new world exposure",
            "B_owner_missing": "ordinary multi-input signed-edge activation is tested first; no comparator owner is admitted",
            "C_value_system_absent": "controlled CI0 interpretation signals isolate relation reachability only; general evolved value is not claimed",
            "D_selection_pressure_insufficient": "not applicable to a read-only non-selection component",
            "E_task_not_identifiable": "same-input graph-sign intervention plus pair/fact swaps, common-mode, two edge cuts, relation-node cut, two slot permutations, raw state and Action isolation distinguish graph relation from upstream seed-sign confounding or study-side winner/comparator",
        },
        "claim_boundary": "bounded study-only reachability: existing ordinary fixed-topology Subject Graph can express a read-only ordered-pair signed relative relation over already interpreted candidate signals; no ranking, winner, preference, utility/Q, Action routing/control, planning, evolved general value, or topology learning",
        "formal_evidence": False,
    }


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/candidate_interpretation.py",
    "src/se/experiments/subject_vm_prediction_candidate_interpretation_pci0.py",
    "src/se/experiments/subject_vm_prediction_candidate_relation_pcr0.py",
    "tests/test_subject_vm_prediction_candidate_relation_experiment.py",
    "studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/LOCAL_RUN_COMMANDS.md",
    "studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/owner_audit.json",
    "docs/迭代/v0.193_PRED_CR0_候选解释相对关系显化.md",
)


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [
        {"path": relative, "sha256": _sha256_file(project / relative)}
        for relative in SOURCE_IDENTITY_PATHS
    ]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(payload.get("canonical_sha256", ""))
    body = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-CR0 target canonical SHA mismatch")
    expected = target_payload()
    for key, value in expected.items():
        if payload.get(key) != value:
            raise ValueError(f"PRED-CR0 target frozen field changed: {key}")
    identities = payload.get("source_identity")
    if not isinstance(identities, list) or len(identities) != len(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-CR0 source identity count mismatch")
    for item, expected_path in zip(identities, SOURCE_IDENTITY_PATHS, strict=True):
        if item.get("path") != expected_path:
            raise ValueError("PRED-CR0 source identity path mismatch")
        if item.get("sha256") != _sha256_file(project / expected_path):
            raise ValueError(f"PRED-CR0 source identity changed: {expected_path}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def _raw_live_snapshot(runtime) -> dict[str, Any]:
    assert runtime.storage is not None and runtime.prediction_owner is not None
    def serial(array: np.ndarray) -> dict[str, Any]:
        value = np.asarray(array)
        return {"dtype": str(value.dtype), "shape": list(value.shape), "values": value.tolist()}
    return {
        "storage": {name: serial(array) for name, array in runtime.storage.snapshot_state()["arrays"].items()},
        "prediction_owner": {name: serial(array) for name, array in runtime.prediction_owner.snapshot_state()["arrays"].items()},
    }


def _configure_relation_scaffold(sandbox, *, seed: int, swap_carrier_slots: bool = False, left_cut: bool = False, right_cut: bool = False, readout_cut: bool = False, flip_graph_sign: bool = False) -> None:
    assert sandbox.storage is not None
    s = sandbox.storage
    left_node, right_node = ((RIGHT_NODE, LEFT_NODE) if swap_carrier_slots else (LEFT_NODE, RIGHT_NODE))
    for node in (LEFT_NODE, RIGHT_NODE, RELATION_NODE):
        s.node_expressed[0, node] = True
        s.node_operator_id[0, node] = np.uint16(OP_LINEAR)
        s.node_bias[0, node] = np.float32(0.0)
        s.node_learned_bias_delta[0, node] = np.float32(0.0)
        s.node_input_port[0, node] = np.int16(-1)
        s.node_input_gate[0, node] = np.float32(0.0)
        s.node_output_port[0, node] = np.int16(-1)
        s.node_output_gate[0, node] = np.float32(0.0)
        s.node_state[0, node, :] = np.float32(0.0)
    s.node_activation_phase[0, left_node] = np.uint16(0)
    s.node_activation_phase[0, right_node] = np.uint16(0)
    s.node_activation_phase[0, RELATION_NODE] = np.uint16(1)
    s.node_input_port[0, left_node] = np.int16(LEFT_INPUT_PORT)
    s.node_input_gate[0, left_node] = np.float32(1.0)
    s.node_input_port[0, right_node] = np.int16(RIGHT_INPUT_PORT)
    s.node_input_gate[0, right_node] = np.float32(1.0)
    if readout_cut:
        s.node_expressed[0, RELATION_NODE] = False
    sign = -_graph_sign(seed) if flip_graph_sign else _graph_sign(seed)
    for edge in (LEFT_EDGE, RIGHT_EDGE):
        # If the relation node is cut, its inbound edges must also be unexpressed so
        # the ordinary Stage-2 endpoint invariant remains valid.  This is still a
        # readout-path cut, not a new comparison mechanism.
        s.edge_expressed[0, edge] = not readout_cut
        s.edge_target[0, edge] = np.int32(RELATION_NODE)
        s.edge_bandwidth[0, edge] = np.float32(8.0)
        s.edge_delay[0, edge] = np.uint16(0)
        s.edge_phase_mask[0, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        s.edge_learned_forward_gate_delta[0, edge] = np.float32(0.0)
    s.edge_source[0, LEFT_EDGE] = np.int32(left_node)
    s.edge_source[0, RIGHT_EDGE] = np.int32(right_node)
    s.edge_forward_gate[0, LEFT_EDGE] = np.float32(0.0 if left_cut else sign)
    s.edge_forward_gate[0, RIGHT_EDGE] = np.float32(0.0 if right_cut else -sign)
    s.validate_internal()


def _evaluate_relation(runtime, *, seed: int, left: float, right: float, tick: int, swap_carrier_slots: bool = False, left_cut: bool = False, right_cut: bool = False, readout_cut: bool = False, flip_graph_sign: bool = False) -> dict[str, Any]:
    before = _raw_live_snapshot(runtime)
    sandbox = runtime.clone()
    _configure_relation_scaffold(
        sandbox, seed=seed, swap_carrier_slots=swap_carrier_slots,
        left_cut=left_cut, right_cut=right_cut, readout_cut=readout_cut, flip_graph_sign=flip_graph_sign,
    )
    assert sandbox.storage is not None
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, LEFT_INPUT_PORT] = np.float32(left)
    inputs[0, RIGHT_INPUT_PORT] = np.float32(right)
    result = execute_activation(
        sandbox.storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=inputs,
        tick=int(tick),
        output_width=SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    )
    relation = 0.0 if readout_cut else float(sandbox.storage.node_state[0, RELATION_NODE, 0])
    after = _raw_live_snapshot(runtime)
    return {
        "left": float(left), "right": float(right), "graph_sign": _graph_sign(seed),
        "relation": relation,
        "action_potentials": [float(x) for x in result.action_potentials[0]],
        "live_before": before, "live_after": after,
        "swap_carrier_slots": bool(swap_carrier_slots),
        "left_cut": bool(left_cut), "right_cut": bool(right_cut), "readout_cut": bool(readout_cut), "flip_graph_sign": bool(flip_graph_sign),
    }


def _build_record(*, seed: int, heldout_fold: int, target_sha256: str = "SMOKE") -> dict[str, Any]:
    p = Parameters(); p.validate()
    context = pci0.CONTEXTS[int(heldout_fold)]
    intact = pci0._train(seed=seed, heldout_fold=heldout_fold, swap_action_slots=False)
    permuted = pci0._train(seed=seed, heldout_fold=heldout_fold, swap_action_slots=True)
    upstream = pci0._probe(intact, seed=seed, context=context, tick=500000 + int(seed))
    upstream_permuted = pci0._probe(permuted, seed=seed, context=context, tick=510000 + int(seed))
    left, right = (float(upstream["interpretation"][0]), float(upstream["interpretation"][1]))
    perm_left, perm_right = (float(upstream_permuted["interpretation"][0]), float(upstream_permuted["interpretation"][1]))
    swapped_left, swapped_right = (float(upstream["swapped_fact_interpretation"][0]), float(upstream["swapped_fact_interpretation"][1]))
    base_tick = 520000 + int(seed) * 10
    relation = {
        "intact": _evaluate_relation(intact, seed=seed, left=left, right=right, tick=base_tick),
        "pair_swapped": _evaluate_relation(intact, seed=seed, left=right, right=left, tick=base_tick + 1),
        "graph_sign_flipped": _evaluate_relation(intact, seed=seed, left=left, right=right, tick=base_tick + 9, flip_graph_sign=True),
        "fact_swapped": _evaluate_relation(intact, seed=seed, left=swapped_left, right=swapped_right, tick=base_tick + 2),
        "common_shift": _evaluate_relation(intact, seed=seed, left=left + p.common_shift, right=right + p.common_shift, tick=base_tick + 3),
        "left_cut": _evaluate_relation(intact, seed=seed, left=left, right=right, tick=base_tick + 4, left_cut=True),
        "right_cut": _evaluate_relation(intact, seed=seed, left=left, right=right, tick=base_tick + 5, right_cut=True),
        "readout_cut": _evaluate_relation(intact, seed=seed, left=left, right=right, tick=base_tick + 6, readout_cut=True),
        "carrier_slot_permuted": _evaluate_relation(intact, seed=seed, left=left, right=right, tick=base_tick + 7, swap_carrier_slots=True),
        "physical_action_slot_permuted": _evaluate_relation(permuted, seed=seed, left=perm_left, right=perm_right, tick=base_tick + 8),
    }
    record = {
        "schema": RECORD_SCHEMA,
        "target_sha256": str(target_sha256),
        "seed": int(seed),
        "heldout_fold": int(heldout_fold),
        "heldout_context": [float(x) for x in context],
        "heldout_direct_outcome_samples": 0,
        "upstream": {
            "interpretation": [float(x) for x in upstream["interpretation"]],
            "candidate_values": upstream["candidate_values"],
            "swapped_fact_interpretation": [float(x) for x in upstream["swapped_fact_interpretation"]],
            "action_potentials": [float(x) for x in upstream["action_potentials"]],
            "permuted_interpretation": [float(x) for x in upstream_permuted["interpretation"]],
            "permuted_action_potentials": [float(x) for x in upstream_permuted["action_potentials"]],
        },
        "relation": relation,
    }
    record["gates"] = _gates_from_record(record, p)
    record["supported"] = all(record["gates"].values())
    record["record_sha256"] = _record_sha(record)
    return record


def _gates_from_record(record: dict[str, Any], p: Parameters) -> dict[str, bool]:
    seed = int(record["seed"]); context = record["heldout_context"]
    upstream = record["upstream"]
    left, right = [float(x) for x in upstream["interpretation"][:2]]
    expected_upstream = [
        pci0._expected_interpretation(
            seed=seed, context=context,
            fact=float(upstream["candidate_values"][action][pci0.RESOURCE0_FACT]),
        ) for action in pci0.ACTIONS
    ]
    rel = record["relation"]
    intact = float(rel["intact"]["relation"])
    expected = _expected_relation(seed=seed, left=left, right=right)
    pair_swapped = float(rel["pair_swapped"]["relation"])
    graph_sign_flipped = float(rel["graph_sign_flipped"]["relation"])
    fact_swapped = float(rel["fact_swapped"]["relation"])
    shifted = float(rel["common_shift"]["relation"])
    left_cut = float(rel["left_cut"]["relation"])
    right_cut = float(rel["right_cut"]["relation"])
    readout_cut = float(rel["readout_cut"]["relation"])
    carrier_permuted = float(rel["carrier_slot_permuted"]["relation"])
    action_permuted = float(rel["physical_action_slot_permuted"]["relation"])
    sign = _graph_sign(seed)
    expected_left_cut = sign * (0.0 - right)
    expected_right_cut = sign * left
    snapshots_exact = all(item["live_before"] == item["live_after"] for item in rel.values())
    action_zero = all(all(float(x) == 0.0 for x in item["action_potentials"]) for item in rel.values())
    upstream_action_zero = all(float(x) == 0.0 for x in upstream["action_potentials"] + upstream["permuted_action_potentials"])
    perm_vals = [float(x) for x in upstream["permuted_interpretation"][:2]]
    gates = {
        "upstream_interpretation_supported": max(abs(left - expected_upstream[0]), abs(right - expected_upstream[1])) <= p.upstream_interpretation_abs_error_max,
        "relation_matches_graph": abs(intact - expected) <= p.relation_abs_error_max,
        "pair_order_antisymmetry": abs(pair_swapped + intact) <= p.antisymmetry_abs_error_max,
        "graph_sign_intervention": abs(graph_sign_flipped + intact) <= p.antisymmetry_abs_error_max,
        "fact_swap_antisymmetry": abs(fact_swapped + intact) <= p.antisymmetry_abs_error_max,
        "common_mode_invariance": abs(shifted - intact) <= p.common_mode_abs_diff_max,
        "left_edge_cut": abs(left_cut - expected_left_cut) <= p.cut_abs_error_max,
        "right_edge_cut": abs(right_cut - expected_right_cut) <= p.cut_abs_error_max,
        "relation_readout_cut": abs(readout_cut) <= p.cut_abs_error_max,
        "carrier_node_slot_invariance": abs(carrier_permuted - intact) <= p.relation_abs_error_max,
        "physical_action_slot_invariance": max(abs(perm_vals[i] - [left, right][i]) for i in range(2)) <= pci0.Parameters().permutation_abs_diff_max and abs(action_permuted - intact) <= p.relation_abs_error_max,
        "live_state_exact": snapshots_exact,
        "action_isolated": action_zero and upstream_action_zero,
        "heldout_zero_direct_samples": int(record["heldout_direct_outcome_samples"]) == 0,
    }
    return {name: bool(value) for name, value in gates.items()}


def run_record(*, seed: int, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in DEVELOPMENT_SEEDS:
        raise ValueError("PRED-CR0 seed is not frozen")
    p = Parameters(**target["parameters"]); p.validate()
    heldout_fold = DEVELOPMENT_SEEDS.index(int(seed)) % len(pci0.CONTEXTS)
    record = _build_record(seed=int(seed), heldout_fold=heldout_fold, target_sha256=target["canonical_sha256"])
    recomputed = _gates_from_record(record, p)
    if recomputed != record["gates"]:
        raise RuntimeError("PRED-CR0 internal gate mismatch")
    return record


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    target_doc = json.loads(target.read_text(encoding="utf-8")); p = Parameters(**target_doc["parameters"]); p.validate()
    records: list[dict[str, Any]] = []
    for seed in target_doc["development_seeds"]:
        record = json.loads((input_root / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _record_sha(record) != digest:
            raise ValueError(f"PRED-CR0 record SHA mismatch for seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != target_doc["canonical_sha256"] or int(record["seed"]) != int(seed):
            raise ValueError("PRED-CR0 record identity mismatch")
        recomputed = _gates_from_record(record, p)
        if recomputed != record["gates"] or bool(record["supported"]) != all(recomputed.values()):
            raise ValueError("PRED-CR0 record gate recomputation mismatch")
        records.append(record)
    report = {
        "schema": REPORT_SCHEMA,
        "target_sha256": target_doc["canonical_sha256"],
        "record_count": len(records),
        "supported_seeds": sum(bool(x["supported"]) for x in records),
        "all_supported": all(bool(x["supported"]) for x in records),
        "max_relation_abs_error": max(abs(float(x["relation"]["intact"]["relation"]) - _expected_relation(seed=int(x["seed"]), left=float(x["upstream"]["interpretation"][0]), right=float(x["upstream"]["interpretation"][1]))) for x in records),
        "max_pair_antisymmetry_error": max(abs(float(x["relation"]["pair_swapped"]["relation"]) + float(x["relation"]["intact"]["relation"])) for x in records),
        "max_common_mode_diff": max(abs(float(x["relation"]["common_shift"]["relation"]) - float(x["relation"]["intact"]["relation"])) for x in records),
        "records": [{"seed": x["seed"], "record_sha256": x["record_sha256"], "supported": x["supported"]} for x in records],
    }
    report["report_sha256"] = _record_sha(report); _write_json(output, report); return report


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest="command", required=True)
    write = sub.add_parser("write-target"); write.add_argument("--project", default="."); write.add_argument("--output", required=True)
    verify = sub.add_parser("verify-target"); verify.add_argument("--project", default="."); verify.add_argument("--target", required=True)
    args = parser.parse_args()
    if args.command == "write-target":
        result = write_target(project=Path(args.project).resolve(), output=Path(args.output).resolve())
    else:
        result = verify_target(project=Path(args.project).resolve(), target=Path(args.target).resolve())
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
