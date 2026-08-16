"""SG-53 evolved-value integration into the original physical ThoughtEvent chain.

SG-52I is not promoted as a valid formal qualification: its frozen context
observer violated Action recoding semantics and the corrected posthoc diagnosis
still failed the preregistered source gate.  At the same time, the long-run
records establish strong ordinary lifecycle selection and hereditary value-locus
supply.  The project-wide layered-attribution experiment therefore returns to
its original physical benchmark instead of extending the hidden proxy.

SG-53 has two strictly separated stages:

1. Fresh SG-52 long-run selection from all-zero graph-owned value founders.
   One living intact representative is chosen by lineage/entity identity only;
   no gate sign, magnitude, fitness, context score, or observer result enters
   donor selection.
2. The representative's hereditary modulation gate for the already-fixed
   SG-38 physical-loss coordinate ``resolution_resource_delta.0`` is copied
   verbatim into SG-38's VALUE_NODE, which reads the same Objective-Fact port.
   A fresh SG-38 simulation means no lifetime acquired state is transferred.

The development panel retains the original causal-recall, noncausal-recall,
plasticity-write-cut, zero-value and controlled-value fixture controls.  It is a
direct integration diagnostic, not a new formal qualification and not a donor
winner search.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from . import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from . import catalytic_hidden_aperiodic_graph_owned_value_locus_sg52 as sg52f
from . import catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52 as sg52i
from . import subject_vm_original_thought_attribution_sg38 as sg38
from . import subject_vm_original_attribution_distributed_boundary_sg44 as sg44
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-53"
TARGET_SCHEMA = "se-sg53-evolved-value-physical-attribution-integration-target-v1"
SELECTION_RECORD_SCHEMA = "se-sg53-evolved-value-selection-donor-record-v1"
PHYSICAL_RECORD_SCHEMA = "se-sg53-evolved-value-physical-attribution-record-v1"
REPORT_SCHEMA = "se-sg53-evolved-value-physical-attribution-development-report-v1"
EXECUTION_SCHEMA = "se-sg53-evolved-value-physical-attribution-execution-v1"
PARENT_AUTHORITY = "fdf973f91afd2bbe96c8d153e6789f374e591ee3"

SELECTION_SEEDS = (53001, 53002)
SELECTION_RECODINGS = sg52f.RECODINGS
PHYSICAL_SEED_MAP = {
    (53001, "rest-contained"): 53101,
    (53001, "signal-contained"): 53102,
    (53002, "rest-contained"): 53103,
    (53002, "signal-contained"): 53104,
}
PHYSICAL_WORLDS = sg38.WORLDS
PHYSICAL_RECODINGS = sg38.RECODINGS
INTEGRATION_ARMS = (
    "evolved-intact",
    "evolved-causal-recall-cut",
    "evolved-noncausal-recall-cut",
    "evolved-plasticity-write-cut",
    "zero-value",
    "controlled-intact",
)
UNDERLYING_ARM = {
    "evolved-intact": "intact",
    "evolved-causal-recall-cut": "causal-recall-cut",
    "evolved-noncausal-recall-cut": "noncausal-recall-cut",
    "evolved-plasticity-write-cut": "plasticity-write-cut",
    "zero-value": "zero-value",
    "controlled-intact": "intact",
}
DONOR_COORDINATE = "resolution_resource_delta.0"
DONOR_COORDINATE_INDEX = sg52i.FACT_COORDINATES.index(DONOR_COORDINATE)
DONOR_NODE = int(sg52f.FACT_NODES[DONOR_COORDINATE_INDEX])
CHECKPOINT_INTERVAL_CYCLES = sg52i.CHECKPOINT_INTERVAL_CYCLES


@dataclass(frozen=True)
class Parameters:
    selection_seeds: tuple[int, ...] = SELECTION_SEEDS
    selection_recodings: tuple[str, ...] = SELECTION_RECODINGS
    physical_worlds: tuple[str, ...] = PHYSICAL_WORLDS
    physical_recodings: tuple[str, ...] = PHYSICAL_RECODINGS
    integration_arms: tuple[str, ...] = INTEGRATION_ARMS
    donor_coordinate: str = DONOR_COORDINATE

    def validate(self) -> None:
        if self.selection_seeds != SELECTION_SEEDS or self.selection_recodings != SELECTION_RECODINGS:
            raise ValueError("SG-53 frozen selection panel changed")
        if self.physical_worlds != PHYSICAL_WORLDS or self.physical_recodings != PHYSICAL_RECODINGS:
            raise ValueError("SG-53 original physical panel changed")
        if self.integration_arms != INTEGRATION_ARMS or self.donor_coordinate != DONOR_COORDINATE:
            raise ValueError("SG-53 integration owner/controls changed")
        if set(self.selection_seeds) & set(sg52i.FORMAL_SEEDS):
            raise ValueError("SG-53 selection seeds overlap SG-52I formal")
        if len(set(PHYSICAL_SEED_MAP.values())) != len(PHYSICAL_SEED_MAP):
            raise ValueError("SG-53 physical seed map must be unique")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def route_audit() -> dict[str, Any]:
    return {
        "schema": "se-sg53-evolved-value-physical-attribution-route-audit-v1",
        "status": "ROUTE-FROZEN-DIRECT-EVOLVED-VALUE-PHYSICAL-INTEGRATION",
        "main_experiment": "original layered ThoughtEvent physical attribution",
        "sg52_hidden_proxy_extended": False,
        "sg52i_valid_formal_claim": False,
        "selection_founder_value_locus": "all-zero-node-modulation-gates",
        "selection_parameters_reused_from_sg52i": True,
        "selection_result_enters_fitness": False,
        "donor_rule": "minimum-living-intact-lineage-id then minimum-entity-id within lineage",
        "donor_rule_reads_gate": False,
        "donor_rule_reads_fitness": False,
        "donor_rule_reads_context_observer": False,
        "donor_rule_reads_survivor_rank": False,
        "donor_coordinate": DONOR_COORDINATE,
        "donor_coordinate_preexisting_physical_owner": True,
        "donor_coordinate_selected_from_sg52_result": False,
        "population_mean_synthesizes_donor": False,
        "top_k_or_winner_synthesizes_donor": False,
        "transferred_state": "one hereditary node_modulation_gate scalar only",
        "acquired_lifetime_state_transferred": False,
        "physical_value_feedback_port": int(sg38.CONTROLLED_LOSS_FEEDBACK_PORT),
        "controlled_value_role": "fixture-health-control-only",
        "zero_value_control": True,
        "causal_recall_cut_control": True,
        "noncausal_recall_cut_control": True,
        "plasticity_write_cut_control": True,
        "formal_evidence": False,
        "claim_boundary": (
            "Development directly tests whether ordinary long-run selected hereditary interpretation of the already-fixed "
            "SG-38 material-loss Objective-Fact coordinate can replace the controlled modulation scalar and support the "
            "original physical ThoughtEvent attribution chain. Donor identity is chosen without reading value or outcome "
            "metrics. No development result is a formal qualification."
        ),
    }


def _source_paths() -> tuple[str, ...]:
    return (
        "src/se/experiments/subject_vm_evolved_value_physical_attribution_integration_sg53.py",
        "src/se/experiments/catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52.py",
        "src/se/experiments/catalytic_hidden_aperiodic_graph_owned_value_locus_sg52.py",
        "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
        "src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py",
        "studies/d1z_evolved_value_physical_attribution_integration_sg53_v1/run_development_resumable_processes.py",
        "docs/迭代/v0.193_思维链分层归因主实验链路.md",
        "docs/results/SG52I_LONGRUN_ENDOGENOUS_VALUE_SELECTION_FORMAL.md",
    )


def target_payload() -> dict[str, Any]:
    Parameters().validate()
    selection_parameters = json.loads(json.dumps(asdict(sg52i.Parameters())))
    selection_parameters["seeds"] = list(SELECTION_SEEDS)
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "parameters": json.loads(json.dumps(asdict(Parameters()))),
        "selection_parameters": selection_parameters,
        "physical_seed_map": [
            {"selection_seed": seed, "selection_recoding": recoding, "physical_seed": PHYSICAL_SEED_MAP[(seed, recoding)]}
            for seed in SELECTION_SEEDS for recoding in SELECTION_RECODINGS
        ],
        "selection_checkpoint_interval_cycles": CHECKPOINT_INTERVAL_CYCLES,
        "expected_selection_records": len(SELECTION_SEEDS) * len(SELECTION_RECODINGS),
        "expected_physical_records": len(PHYSICAL_SEED_MAP) * len(PHYSICAL_WORLDS) * len(PHYSICAL_RECODINGS) * len(INTEGRATION_ARMS),
        "route_audit": route_audit(),
        "development_success_threshold": None,
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    core = target_payload()
    identity = []
    for rel in _source_paths():
        path = project / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        identity.append({"path": rel, "sha256": _sha256_file(path)})
    payload = {**core, "source_identity": identity}
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return payload


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = payload.get("canonical_sha256")
    source_identity = payload.get("source_identity")
    core = {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}}
    if core != target_payload():
        raise ValueError("SG-53 target scientific payload mismatch")
    if not isinstance(source_identity, list) or not source_identity:
        raise ValueError("SG-53 target source identity missing")
    if canonical != _canonical_sha256({**core, "source_identity": source_identity}):
        raise ValueError("SG-53 target canonical hash mismatch")
    for item in source_identity:
        path = project / str(item["path"])
        if not path.is_file() or _sha256_file(path) != str(item["sha256"]):
            raise ValueError(f"SG-53 frozen source identity mismatch: {item['path']}")
    return {"passed": True, "target_sha256": str(canonical), "selection_records": core["expected_selection_records"], "physical_records": core["expected_physical_records"]}


def _progress_identity(target: dict[str, Any], *, seed: int, recoding: str) -> dict[str, Any]:
    return {
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "seed": int(seed),
        "recoding": recoding,
        "source_identity": target["source_identity"],
    }


def _identity_donor(rows: np.ndarray, *, lineages: np.ndarray, entity_ids: np.ndarray) -> int | None:
    """Return the row index of the identity-only representative."""
    if rows.size == 0:
        return None
    lineage_values = lineages[rows].astype(np.uint64, copy=False)
    minimum_lineage = int(np.min(lineage_values))
    candidates = rows[lineage_values == np.uint64(minimum_lineage)]
    candidate_entities = entity_ids[candidates].astype(np.uint64, copy=False)
    return int(candidates[int(np.argmin(candidate_entities))])


def _capture_snapshot_wrapper(original_snapshot: Any, capture: dict[str, Any]):
    value_wrapper = sg52i._snapshot_wrapper(original_snapshot)

    def wrapped(sim: Any, lineage_to_cohort: dict[int, str]) -> dict[str, Any]:
        payload = value_wrapper(sim, lineage_to_cohort)
        rows = shared._rows_for_cohort(sim, lineage_to_cohort, shared.COHORTS[0])
        row = _identity_donor(
            np.asarray(rows, dtype=np.int32),
            lineages=np.asarray(sim.entities.lineage_subject_id),
            entity_ids=np.asarray(sim.entities.entity_id),
        )
        capture.clear()
        capture["living_intact_rows"] = int(len(rows))
        if row is None:
            capture["donor_available"] = False
            return payload
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("SG-53 donor capture requires SubjectVM storage")
        gates = storage.node_modulation_gate[row, sg52f.FACT_NODES].astype(np.float64, copy=False)
        capture.update(
            {
                "donor_available": True,
                "selection_rule": route_audit()["donor_rule"],
                "lineage_subject_id": int(sim.entities.lineage_subject_id[row]),
                "entity_id": int(sim.entities.entity_id[row]),
                "primary_subject_id": int(sim.entities.primary_subject_id[row]),
                "coordinate": DONOR_COORDINATE,
                "coordinate_index": DONOR_COORDINATE_INDEX,
                "source_node": DONOR_NODE,
                "source_feedback_port": int(storage.node_feedback_port[row, DONOR_NODE]),
                "hereditary_modulation_gate": float(gates[DONOR_COORDINATE_INDEX]),
                "hereditary_fact_gate_vector": [float(v) for v in gates.tolist()],
                "hereditary_fact_gate_vector_sha256": hashlib.sha256(np.asarray(gates, dtype=np.float32).tobytes()).hexdigest(),
            }
        )
        return payload

    return wrapped


def run_selection_record(
    *, seed: int, recoding: str, output_root: Path, target: dict[str, Any], progress_path: Path | None
) -> dict[str, Any]:
    if int(seed) not in SELECTION_SEEDS or recoding not in SELECTION_RECODINGS:
        raise ValueError("SG-53 selection record outside frozen panel")
    if not target.get("canonical_sha256"):
        raise ValueError("SG-53 selection record requires verified target")

    base_p = sg52i.Parameters()
    f1p = sg52i._f1p(base_p)
    original_cfg = shared._formal_cfg
    original_prime = shared._prime_learning_standing_variation
    original_regime = shared._regime_high
    original_contest = shared._contest_slot
    original_snapshot = shared._cohort_snapshot
    capture: dict[str, Any] = {}

    def cfg_wrapper(*, seed: int, p: Any):
        return sg52i._configured(original_cfg, seed=int(seed), p=base_p, recoding=recoding)

    def prime_wrapper(sim: Any, rows: np.ndarray, *, seed: int, p: Any):
        return sg52f._install_neutral_value_graph(sim, np.asarray(rows, dtype=np.int32))

    shared._formal_cfg = cfg_wrapper
    shared._prime_learning_standing_variation = prime_wrapper
    shared._regime_high = sg52i._regime_high
    shared._contest_slot = sg52i._contest_slot
    shared._cohort_snapshot = _capture_snapshot_wrapper(original_snapshot, capture)
    try:
        world = shared._run_world(
            seed=int(seed), output_root=output_root, p=f1p,
            progress_path=progress_path,
            progress_identity=_progress_identity(target, seed=int(seed), recoding=recoding),
            checkpoint_interval_cycles=CHECKPOINT_INTERVAL_CYCLES if progress_path is not None else None,
        )
    finally:
        shared._formal_cfg = original_cfg
        shared._prime_learning_standing_variation = original_prime
        shared._regime_high = original_regime
        shared._contest_slot = original_contest
        shared._cohort_snapshot = original_snapshot

    initial_i = world["initial_cohorts"][shared.COHORTS[0]]["graph_owned_value_locus"]
    initial_c = world["initial_cohorts"][shared.COHORTS[1]]["graph_owned_value_locus"]
    topology = world["final_cohorts"][shared.COHORTS[0]]["global_topology_evolution_accounting"]
    hard = dict(world["hard_mechanism_gate"])
    hard.update(
        {
            "founder_value_exact_neutral": bool(world["pairing_audit"]["standing_variation"]["founder_value_exact_neutral"]),
            "both_initial_cohorts_value_exact_neutral": int(initial_i["nonzero_fact_gate_count"]) == 0 and int(initial_c["nonzero_fact_gate_count"]) == 0,
            "ordinary_birth_mutation_exercised": int(topology["mutated_births"]) > 0,
            "node_modulation_mutation_exercised": int(topology["node_modulation_mutations"]) > 0,
            "identity_donor_available": bool(capture.get("donor_available")),
        }
    )
    return {
        "schema": SELECTION_RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-SELECTION-DONOR-RECORD",
        "target_sha256": str(target["canonical_sha256"]),
        "seed": int(seed),
        "recoding": recoding,
        "physical_seed": int(PHYSICAL_SEED_MAP[(int(seed), recoding)]),
        "route_audit": route_audit(),
        "hard_mechanism_gate": hard,
        "donor": dict(capture),
        "selection_contrast_descriptive_only": world["selection_contrast"],
        "final_cohorts": world["final_cohorts"],
        "topology_evolution_accounting": topology,
        "requested_backend": world["requested_backend"],
        "execution_backend": world["execution_backend"],
        "formal_evidence": False,
    }


def _underlying_sg38_parameters(seed: int) -> sg38.Parameters:
    return sg38.Parameters(seeds=(int(seed),))


def run_physical_record(
    *, donor_record: dict[str, Any], physical_seed: int, world: str, recoding: str,
    integration_arm: str, runtime_dir: Path, target: dict[str, Any]
) -> dict[str, Any]:
    if integration_arm not in INTEGRATION_ARMS or world not in PHYSICAL_WORLDS or recoding not in PHYSICAL_RECODINGS:
        raise ValueError("SG-53 physical record outside frozen panel")
    if donor_record.get("schema") != SELECTION_RECORD_SCHEMA or donor_record.get("target_sha256") != target.get("canonical_sha256"):
        raise ValueError("SG-53 donor record identity mismatch")
    donor = donor_record.get("donor", {})
    if not donor.get("donor_available"):
        raise RuntimeError("SG-53 physical integration requires living identity donor")
    if int(donor_record.get("physical_seed", -1)) != int(physical_seed):
        raise ValueError("SG-53 physical seed/donor identity mismatch")

    donor_gate = float(donor["hereditary_modulation_gate"])
    underlying = UNDERLYING_ARM[integration_arm]
    original_configure = sg38._configure_graph
    injection: dict[str, Any] = {}

    def configure_wrapper(sim: Any, *, responder: int, arm: str, p: Any) -> None:
        original_configure(sim, responder=responder, arm=arm, p=p)
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("SG-53 physical integration requires SubjectVM storage")
        if integration_arm.startswith("evolved-"):
            storage.node_modulation_gate[responder, sg38.VALUE_NODE] = np.float32(donor_gate)
        actual = float(storage.node_modulation_gate[responder, sg38.VALUE_NODE])
        injection.update(
            {
                "integration_arm": integration_arm,
                "underlying_sg38_arm": arm,
                "donor_coordinate": DONOR_COORDINATE,
                "donor_gate": donor_gate,
                "installed_modulation_gate": actual,
                "mapping_exact": bool(
                    (integration_arm.startswith("evolved-") and np.float32(actual) == np.float32(donor_gate))
                    or (integration_arm == "zero-value" and actual == 0.0)
                    or (integration_arm == "controlled-intact" and actual == 1.0)
                ),
                "feedback_port": int(storage.node_feedback_port[responder, sg38.VALUE_NODE]),
                "feedback_port_matches_fixed_physical_loss": int(storage.node_feedback_port[responder, sg38.VALUE_NODE]) == int(sg38.CONTROLLED_LOSS_FEEDBACK_PORT),
                "fresh_acquired_node_l1": float(np.sum(np.abs(storage.node_learned_bias_delta[responder]), dtype=np.float64)),
                "fresh_acquired_edge_l1": float(np.sum(np.abs(storage.edge_learned_forward_gate_delta[responder]), dtype=np.float64)),
                "donor_gate_selected_by_sign": False,
                "donor_gate_selected_by_fitness": False,
            }
        )
        storage.validate_internal()

    sg38._configure_graph = configure_wrapper
    try:
        raw = sg38._run_record(
            seed=int(physical_seed), world=world, recoding=recoding, arm=underlying,
            runtime_dir=runtime_dir, p=_underlying_sg38_parameters(int(physical_seed)),
        )
    finally:
        sg38._configure_graph = original_configure

    return {
        "schema": PHYSICAL_RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-PHYSICAL-RECORD",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_seed": int(donor_record["seed"]),
        "selection_recoding": donor_record["recoding"],
        "physical_seed": int(physical_seed),
        "world": world,
        "recoding": recoding,
        "integration_arm": integration_arm,
        "donor_identity": {
            "lineage_subject_id": int(donor["lineage_subject_id"]),
            "entity_id": int(donor["entity_id"]),
            "coordinate": donor["coordinate"],
            "hereditary_modulation_gate": donor_gate,
            "hereditary_fact_gate_vector_sha256": donor["hereditary_fact_gate_vector_sha256"],
        },
        "injection_audit": injection,
        "sg38_record": raw,
        "formal_evidence": False,
    }


def _selection_path(record_dir: Path, seed: int, recoding: str) -> Path:
    return record_dir / f"{seed}__{recoding}.json"


def _physical_key(selection_seed: int, selection_recoding: str, world: str, recoding: str, arm: str) -> str:
    return f"{selection_seed}__{selection_recoding}__{world}__{recoding}__{arm}"


def assemble_development(*, selection_dir: Path, physical_dir: Path, output_root: Path, target: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    selection_records: dict[tuple[int, str], dict[str, Any]] = {}
    for seed in SELECTION_SEEDS:
        for srec in SELECTION_RECODINGS:
            path = _selection_path(selection_dir, seed, srec)
            if not path.is_file():
                raise FileNotFoundError(path)
            row = json.loads(path.read_text(encoding="utf-8"))
            if row.get("schema") != SELECTION_RECORD_SCHEMA or row.get("target_sha256") != target.get("canonical_sha256"):
                raise ValueError("SG-53 selection record identity mismatch")
            selection_records[(seed, srec)] = row

    donor_rows = []
    physical_count = 0
    for (seed, srec), selection in selection_records.items():
        by_recoding: dict[str, Any] = {}
        for prec in PHYSICAL_RECODINGS:
            records_by_world: dict[str, dict[str, dict[str, Any]]] = {}
            for world in PHYSICAL_WORLDS:
                arms: dict[str, dict[str, Any]] = {}
                for arm in INTEGRATION_ARMS:
                    key = _physical_key(seed, srec, world, prec, arm)
                    path = physical_dir / f"{key}.json"
                    if not path.is_file():
                        raise FileNotFoundError(path)
                    row = json.loads(path.read_text(encoding="utf-8"))
                    if row.get("schema") != PHYSICAL_RECORD_SCHEMA or row.get("target_sha256") != target.get("canonical_sha256"):
                        raise ValueError(f"SG-53 physical record identity mismatch: {key}")
                    arms[arm] = row
                    physical_count += 1
                records_by_world[world] = arms

            evolved_exposure = records_by_world["exposure-causal"]["evolved-intact"]["sg38_record"]
            evolved_defense = records_by_world["defense-causal"]["evolved-intact"]["sg38_record"]
            controlled_exposure = records_by_world["exposure-causal"]["controlled-intact"]["sg38_record"]
            controlled_defense = records_by_world["defense-causal"]["controlled-intact"]["sg38_record"]
            evolved_metrics = sg44._record_pair_metrics(evolved_exposure, evolved_defense)
            controlled_metrics = sg44._record_pair_metrics(controlled_exposure, controlled_defense)

            criteria = sg44.FormalCriteria(); criteria.validate()
            evolved_controls = {}
            for world in PHYSICAL_WORLDS:
                arms = records_by_world[world]
                primary = arms["evolved-intact"]["sg38_record"]
                control_map = {
                    "causal-recall-cut": arms["evolved-causal-recall-cut"]["sg38_record"],
                    "noncausal-recall-cut": arms["evolved-noncausal-recall-cut"]["sg38_record"],
                    "zero-value": arms["zero-value"]["sg38_record"],
                    "plasticity-write-cut": arms["evolved-plasticity-write-cut"]["sg38_record"],
                }
                evolved_controls[world] = sg44._raw_combo_controls(primary, control_map, criteria)

            controlled_fixture = {
                "causal_floor_both_worlds": all(
                    float(record["causal_contained_gain"]) >= criteria.causal_physical_gain_floor
                    and float(record["causal_edge_alignment"]) >= criteria.causal_edge_alignment_floor
                    and float(record["pair_action_fraction"]) >= criteria.pair_action_fraction_floor
                    for record in (controlled_exposure, controlled_defense)
                ),
                "distributed_reweight_direction": bool(
                    controlled_metrics["edge_reweight_exposure_to_defense"] > 0.0
                    and controlled_metrics["physical_reweight_exposure_to_defense"] > 0.0
                ),
            }
            by_recoding[prec] = {
                "evolved_metrics": evolved_metrics,
                "evolved_distributed_reweight_direction": bool(
                    evolved_metrics["edge_reweight_exposure_to_defense"] > 0.0
                    and evolved_metrics["physical_reweight_exposure_to_defense"] > 0.0
                ),
                "evolved_controls": evolved_controls,
                "controlled_fixture": controlled_fixture,
                "controlled_metrics": controlled_metrics,
            }
        donor_rows.append(
            {
                "selection_seed": seed,
                "selection_recoding": srec,
                "physical_seed": int(selection["physical_seed"]),
                "selection_mechanism_healthy": bool(all(selection["hard_mechanism_gate"].values())),
                "donor": selection["donor"],
                "physical_recodings": by_recoding,
            }
        )

    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-COMPLETE-DIRECT-EVOLVED-VALUE-PHYSICAL-INTEGRATION",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_record_count": len(selection_records),
        "physical_record_count": physical_count,
        "donor_count": len(donor_rows),
        "donors": donor_rows,
        "route_audit": route_audit(),
        "formal_evidence": False,
        "claim_boundary": route_audit()["claim_boundary"],
    }
    execution = {
        "schema": EXECUTION_SCHEMA,
        "status": "COMPLETE",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_records": len(selection_records),
        "expected_selection_records": int(target["expected_selection_records"]),
        "physical_records": physical_count,
        "expected_physical_records": int(target["expected_physical_records"]),
    }
    output_root.mkdir(parents=True, exist_ok=True)
    _write_json(output_root / "development_report.json", report)
    _write_json(output_root / "execution.json", execution)
    return report, execution


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write-target"); w.add_argument("--project", type=Path, default=Path(".")); w.add_argument("--output", type=Path, required=True)
    v = sub.add_parser("verify-target"); v.add_argument("--project", type=Path, default=Path(".")); v.add_argument("--target", type=Path, required=True)
    s = sub.add_parser("selection-record"); s.add_argument("--project", type=Path, default=Path(".")); s.add_argument("--target", type=Path, required=True); s.add_argument("--seed", type=int, required=True); s.add_argument("--recoding", choices=SELECTION_RECODINGS, required=True); s.add_argument("--output-root", type=Path, required=True); s.add_argument("--progress", type=Path); s.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("physical-record"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--donor-record", type=Path, required=True); p.add_argument("--physical-seed", type=int, required=True); p.add_argument("--world", choices=PHYSICAL_WORLDS, required=True); p.add_argument("--recoding", choices=PHYSICAL_RECODINGS, required=True); p.add_argument("--arm", choices=INTEGRATION_ARMS, required=True); p.add_argument("--runtime-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    a = sub.add_parser("assemble-development"); a.add_argument("--project", type=Path, default=Path(".")); a.add_argument("--target", type=Path, required=True); a.add_argument("--selection-dir", type=Path, required=True); a.add_argument("--physical-dir", type=Path, required=True); a.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "write-target":
        result = write_target(project=args.project, output=args.output); print(json.dumps({"target_sha256": result["canonical_sha256"]}, ensure_ascii=False)); return
    target = json.loads(args.target.read_text(encoding="utf-8")); verify_target(project=args.project, target=args.target)
    if args.command == "verify-target":
        print(json.dumps(verify_target(project=args.project, target=args.target), ensure_ascii=False, indent=2)); return
    if args.command == "selection-record":
        result = run_selection_record(seed=args.seed, recoding=args.recoding, output_root=args.output_root, target=target, progress_path=args.progress); _write_json(args.output, result); return
    if args.command == "physical-record":
        donor = json.loads(args.donor_record.read_text(encoding="utf-8")); result = run_physical_record(donor_record=donor, physical_seed=args.physical_seed, world=args.world, recoding=args.recoding, integration_arm=args.arm, runtime_dir=args.runtime_dir, target=target); _write_json(args.output, result); return
    report, execution = assemble_development(selection_dir=args.selection_dir, physical_dir=args.physical_dir, output_root=args.output_root, target=target); print(json.dumps({"report": report, "execution": execution}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
