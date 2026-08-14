"""SG-32: sign-agnostic selection identifiability for context-value phenotypes.

SG-31 established that existing ordinary generic graph mutation can reach both
orientations of context-conditioned Objective-Fact interpretation.  SG-32 does
*not* yet combine mutation with selection.  It isolates the next prerequisite:
can the frozen SG-18/SG-25 ecology convert controlled, SG-31-reachable value
phenotypes into a reproducible lineage-fitness ordering?

Acquisition-positive value remains a controlled middleware background for all
lineages.  Reproduction ``resolution_energy_cost`` is interpreted by a
fact-causal affine graph using raw ``body-energy-ratio``.  Four non-neutral
candidate phenotypes (static +/- and crossing increasing/decreasing) compete as
8/48 focal founder lineages against neutral residents.  Every candidate has a
matched modulation-cut arm with identical graph structure and edge parameters.
No candidate is declared correct.  A later formal winner rule may name neutral
or any of the four non-neutral candidates only from cross-source lineage
fitness; this component still cannot qualify evolved value formation.
"""
from __future__ import annotations

import argparse
import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import OP_LINEAR
from ..subject_vm.storage import ACTIVATION_PHASE_MASK
from .subject_vm_context_conditioned_joint_opportunity_sg18 import (
    ACQ_EDGE,
    ACQ_READOUT_NODE,
    REP_EDGE,
    REP_READOUT_NODE,
    _apply_opportunities,
)
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from .subject_vm_denovo_context_joint_value_formation_sg19 import (
    EPS,
    Parameters,
    _configure_graph,
    _configured,
)
from .subject_vm_multiopportunity_value_system_sg15 import REPRODUCTION_PORT
from .subject_vm_rare_reproduction_sign_invasion_sg25 import (
    FOCAL_ASSIGNMENT_XOR,
    FOCAL_COUNT,
    _focal_entities,
    _mean,
    _safe_log_ratio,
)

STUDY_SCHEMA = "se-subject-vm-context-value-selection-identifiability-sg32-study-v1"
ARM_SCHEMA = "se-subject-vm-context-value-selection-identifiability-sg32-arm-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-context-value-selection-identifiability-sg32-development-v1"
TARGET_SCHEMA = "se-subject-vm-context-value-selection-identifiability-sg32-target-v1"
FORMAL_REPORT_SCHEMA = "se-subject-vm-context-value-selection-identifiability-sg32-formal-report-v1"
FORMAL_ASSESSMENT_SCHEMA = "se-subject-vm-context-value-selection-identifiability-sg32-formal-assessment-v1"
DEVELOPMENT_SEEDS = (32001, 32002)
CANDIDATES = ("static-positive", "static-negative", "crossing-increasing", "crossing-decreasing")
ARMS = tuple(f"{candidate}-{mode}" for candidate in CANDIDATES for mode in ("intact", "modulation-cut"))
FORMAL_PHENOTYPES = ("neutral",) + CANDIDATES
FORMAL_ARMS = ("neutral-sham",) + tuple(f"{candidate}-intact" for candidate in CANDIDATES)
BODY_ENERGY_RATIO_PORT = 1
VALUE_CONTEXT_NODE = 15
VALUE_FACT_NODE = 16
VALUE_CONTEXT_EDGE = 3
VALUE_FACT_EDGE = 4
CROSSING_CONTEXT_CENTER = 0.5


def _candidate_contract(candidate: str, p: Parameters) -> tuple[float, float, float]:
    """Return context-edge, fact-edge, modulation gates for a controlled candidate."""
    if candidate == "static-positive":
        return 0.0, 1.0, 1.0
    if candidate == "static-negative":
        return 0.0, 1.0, -1.0
    # resolution_energy_cost == p.reproduction_cost on successful reproduction;
    # this centers the affine crossing at the representation-neutral midpoint
    # body-energy-ratio=0.5 without assigning which side is good.
    fact_gate = -float(CROSSING_CONTEXT_CENTER) / float(p.reproduction_cost)
    if candidate == "crossing-increasing":
        return 1.0, fact_gate, 1.0
    if candidate == "crossing-decreasing":
        return 1.0, fact_gate, -1.0
    raise ValueError(f"unknown SG-32 candidate {candidate!r}")


def _parse_arm(arm: str) -> tuple[str, bool]:
    if arm == "neutral-sham":
        # Development proved all four candidate-specific zero-modulation cuts
        # have bit-exact subject/world path projections.  Formal therefore
        # reuses the cheapest representative scaffold as one shared neutral.
        return "static-positive", True
    for candidate in CANDIDATES:
        if arm == f"{candidate}-intact":
            return candidate, False
        if arm == f"{candidate}-modulation-cut":
            return candidate, True
    raise ValueError(f"unknown SG-32 arm {arm!r}")


def _configure_value_scaffold(
    sim: Simulation,
    rows: np.ndarray,
    p: Parameters,
    *,
    candidate: str,
    focal_ids: set[int],
    modulation_cut: bool,
) -> None:
    """Embed the SG-31 affine value scaffold without changing SG-18 policy owners."""
    rows = np.asarray(rows, dtype=np.int32)
    _configure_graph(sim, rows, p, controlled_value=True)
    storage = sim.subject_vm.storage
    assert storage is not None
    if storage.node_capacity <= VALUE_FACT_NODE or storage.edge_capacity <= VALUE_FACT_EDGE:
        raise ValueError("SG-32 requires existing G0 graph capacity")
    context_gate, fact_gate, modulation_gate = _candidate_contract(candidate, p)

    # All residents keep the frozen SG-18 graph but have reproduction
    # modulation exact-neutral.  The context-value scaffold is expressed only
    # on focal lineages.  This is path-equivalent to expressing the same inert
    # scaffold on residents (their modulation gate was zero), while avoiding
    # a large amount of irrelevant graph activation in 40/48 resident
    # founders and descendants.  Development explicitly replays the original
    # all-row implementation and requires world/lineage estimands to remain
    # exact before this optimization may support formal execution.
    storage.node_modulation_gate[rows, REP_READOUT_NODE] = np.float32(0.0)
    focal_rows = np.asarray(
        [int(row) for row in rows.tolist() if int(sim.entities.entity_id[int(row)]) in focal_ids],
        dtype=np.int32,
    )
    if focal_rows.size == 0:
        raise ValueError("SG-32 focal value scaffold requires at least one focal founder")

    # On focal lineages, SG-18's direct reproduction readout is replaced by a
    # graph-owned downstream readout; acquisition-positive middleware remains
    # unchanged on node 12 for every lineage.
    storage.node_feedback_port[focal_rows, REP_READOUT_NODE] = np.int16(-1)
    storage.node_feedback_gate[focal_rows, REP_READOUT_NODE] = np.float32(0.0)
    storage.node_input_port[focal_rows, REP_READOUT_NODE] = np.int16(-1)
    storage.node_input_gate[focal_rows, REP_READOUT_NODE] = np.float32(0.0)
    storage.node_bias[focal_rows, REP_READOUT_NODE] = np.float32(0.0)
    storage.node_learned_bias_delta[focal_rows, REP_READOUT_NODE] = np.float32(0.0)
    storage.node_activation_phase[focal_rows, REP_READOUT_NODE] = np.uint16(1)

    storage.node_expressed[focal_rows, VALUE_CONTEXT_NODE] = True
    storage.node_operator_id[focal_rows, VALUE_CONTEXT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[focal_rows, VALUE_CONTEXT_NODE] = np.uint16(0)
    storage.node_input_port[focal_rows, VALUE_CONTEXT_NODE] = np.int16(BODY_ENERGY_RATIO_PORT)
    storage.node_input_gate[focal_rows, VALUE_CONTEXT_NODE] = np.float32(1.0)

    storage.node_expressed[focal_rows, VALUE_FACT_NODE] = True
    storage.node_operator_id[focal_rows, VALUE_FACT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[focal_rows, VALUE_FACT_NODE] = np.uint16(0)
    storage.node_feedback_port[focal_rows, VALUE_FACT_NODE] = np.int16(REPRODUCTION_PORT)
    storage.node_feedback_gate[focal_rows, VALUE_FACT_NODE] = np.float32(1.0)
    storage.node_modulation_gate[focal_rows, VALUE_FACT_NODE] = np.float32(0.0)

    for edge, source, gate in (
        (VALUE_CONTEXT_EDGE, VALUE_CONTEXT_NODE, context_gate),
        (VALUE_FACT_EDGE, VALUE_FACT_NODE, fact_gate),
    ):
        storage.edge_expressed[focal_rows, edge] = True
        storage.edge_source[focal_rows, edge] = np.int32(source)
        storage.edge_target[focal_rows, edge] = np.int32(REP_READOUT_NODE)
        storage.edge_forward_gate[focal_rows, edge] = np.float32(gate)
        storage.edge_learned_forward_gate_delta[focal_rows, edge] = np.float32(0.0)
        storage.edge_delay[focal_rows, edge] = np.uint16(0)
        storage.edge_bandwidth[focal_rows, edge] = np.float32(p.edge_bandwidth)
        storage.edge_phase_mask[focal_rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        storage.edge_eligibility_gate[focal_rows, edge] = np.float32(0.0)
        storage.plasticity_flags[focal_rows, edge] = np.uint8(0)

    if not modulation_cut:
        storage.node_modulation_gate[focal_rows, REP_READOUT_NODE] = np.float32(modulation_gate)
    storage.validate_internal()


def _role_means(storage: Any, sim: Simulation, roles: dict[int, str], edge: int) -> dict[str, float]:
    values: dict[str, list[float]] = {"focal": [], "resident": []}
    for row in _alive_rows(sim).tolist():
        role = roles.get(int(sim.entities.entity_id[row]))
        if role in values:
            values[role].append(float(storage.edge_learned_forward_gate_delta[row, edge]))
    return {role: _mean(vals) for role, vals in values.items()}


def _distribution(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "min": None, "q25": None, "median": None, "q75": None, "max": None, "below_center_count": 0, "above_center_count": 0}
    arr = np.asarray(values, dtype=np.float64)
    return {
        "count": int(arr.size),
        "min": float(np.min(arr)),
        "q25": float(np.quantile(arr, 0.25)),
        "median": float(np.median(arr)),
        "q75": float(np.quantile(arr, 0.75)),
        "max": float(np.max(arr)),
        "below_center_count": int(np.count_nonzero(arr < CROSSING_CONTEXT_CENTER)),
        "above_center_count": int(np.count_nonzero(arr > CROSSING_CONTEXT_CENTER)),
    }


def _expected_modulation(candidate: str, energy_ratio: float, p: Parameters) -> float:
    context_gate, fact_gate, modulation_gate = _candidate_contract(candidate, p)
    return float(modulation_gate * (context_gate * float(energy_ratio) + fact_gate * float(p.reproduction_cost)))


def _run_arm(*, seed: int, arm: str) -> dict[str, Any]:
    candidate, modulation_cut = _parse_arm(arm)
    neutral_sham = arm == "neutral-sham"
    p = Parameters(seeds=(int(seed),))
    p.validate()
    cfg = _configured(int(seed), p, evolve_readout=False)
    sim = Simulation(cfg, Path("/tmp") / f"sg32-{seed}-{arm}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(0.0)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    founder_ids = np.asarray(sim.entities.entity_id[initial], dtype=np.uint64)
    focal_ids = _focal_entities(founder_ids, int(seed))
    roles = {int(eid): ("focal" if int(eid) in focal_ids else "resident") for eid in founder_ids.tolist()}
    _configure_value_scaffold(sim, initial, p, candidate=candidate, focal_ids=focal_ids, modulation_cut=modulation_cut)
    storage = sim.subject_vm.storage
    assert storage is not None
    context_gate, fact_gate, candidate_modulation_gate = _candidate_contract(candidate, p)

    schedule_exact = True
    off_acquisition_attempts = 0
    off_reproduction_attempts = 0
    births = {"focal": 0, "resident": 0}
    attempts = {"acquisition": {"focal": 0, "resident": 0}, "reproduction": {"focal": 0, "resident": 0}}
    successes = {"acquisition": {"focal": 0, "resident": 0}, "reproduction": {"focal": 0, "resident": 0}}
    post_reproduction_energy_ratio = {"focal": [], "resident": []}
    value_inheritance_mismatch = 0
    acquisition_gate_mismatch = 0

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        acq_open, rep_open, exact = _apply_opportunities(sim, p, tick)
        schedule_exact &= bool(exact)
        sim.step()
        row_after = _row_by_entity_id(sim)
        intents, resolutions = sim.last_intents, sim.last_resolutions
        if intents is not None and resolutions is not None:
            actor_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
            actions = np.asarray(intents.action, dtype=np.int16)
            ok = np.asarray(resolutions.success, dtype=bool)
            for eid, action, success in zip(actor_ids.tolist(), actions.tolist(), ok.tolist(), strict=True):
                role = roles.get(int(eid))
                if role not in ("focal", "resident"):
                    continue
                if int(action) == int(Action.HARVEST):
                    attempts["acquisition"][role] += 1
                    successes["acquisition"][role] += int(bool(success))
                    off_acquisition_attempts += int(not acq_open)
                elif int(action) == int(Action.REPRODUCE):
                    attempts["reproduction"][role] += 1
                    successes["reproduction"][role] += int(bool(success))
                    off_reproduction_attempts += int(not rep_open)
                    row = row_after.get(int(eid))
                    if row is not None:
                        post_reproduction_energy_ratio[role].append(float(sim.entities.energy[row]) / float(p.max_energy))

        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            role = roles.get(int(parent_id))
            child_row = row_after.get(int(child_id))
            if role not in ("focal", "resident") or child_row is None:
                continue
            roles[int(child_id)] = role
            births[role] += 1
            expected_mod = candidate_modulation_gate if role == "focal" and not modulation_cut else 0.0
            if not np.isclose(float(storage.node_modulation_gate[child_row, REP_READOUT_NODE]), expected_mod, atol=EPS):
                value_inheritance_mismatch += 1
            if role == "focal":
                if not bool(storage.node_expressed[child_row, VALUE_CONTEXT_NODE]):
                    value_inheritance_mismatch += 1
                if not bool(storage.node_expressed[child_row, VALUE_FACT_NODE]):
                    value_inheritance_mismatch += 1
                if not bool(storage.edge_expressed[child_row, VALUE_CONTEXT_EDGE]):
                    value_inheritance_mismatch += 1
                if not bool(storage.edge_expressed[child_row, VALUE_FACT_EDGE]):
                    value_inheritance_mismatch += 1
                if not np.isclose(float(storage.edge_forward_gate[child_row, VALUE_CONTEXT_EDGE]), context_gate, atol=EPS):
                    value_inheritance_mismatch += 1
                if not np.isclose(float(storage.edge_forward_gate[child_row, VALUE_FACT_EDGE]), fact_gate, atol=EPS):
                    value_inheritance_mismatch += 1
            else:
                if bool(storage.node_expressed[child_row, VALUE_CONTEXT_NODE]):
                    value_inheritance_mismatch += 1
                if bool(storage.node_expressed[child_row, VALUE_FACT_NODE]):
                    value_inheritance_mismatch += 1
                if bool(storage.edge_expressed[child_row, VALUE_CONTEXT_EDGE]):
                    value_inheritance_mismatch += 1
                if bool(storage.edge_expressed[child_row, VALUE_FACT_EDGE]):
                    value_inheritance_mismatch += 1
            if not np.isclose(float(storage.node_modulation_gate[child_row, ACQ_READOUT_NODE]), p.controlled_readout_gate, atol=EPS):
                acquisition_gate_mismatch += 1

    alive = _alive_rows(sim)
    final_alive = {"focal": 0, "resident": 0}
    final_energy: dict[str, list[float]] = {"focal": [], "resident": []}
    for row in alive.tolist():
        role = roles.get(int(sim.entities.entity_id[row]))
        if role in final_alive:
            final_alive[role] += 1
            final_energy[role].append(float(sim.entities.energy[row]))
    final_acq = _role_means(storage, sim, roles, ACQ_EDGE)
    final_rep = _role_means(storage, sim, roles, REP_EDGE)
    return {
        "schema": ARM_SCHEMA,
        "study_schema": STUDY_SCHEMA,
        "seed": int(seed),
        "arm": arm,
        "candidate": "neutral" if neutral_sham else candidate,
        "scaffold_candidate": candidate,
        "modulation_cut": bool(modulation_cut),
        "shared_neutral_sham": bool(neutral_sham),
        "parameters": asdict(p),
        "founders": {"focal": FOCAL_COUNT, "resident": int(p.founders - FOCAL_COUNT)},
        "focal_founder_entity_ids": sorted(focal_ids),
        "candidate_contract": {
            "context_edge_gate": float(context_gate),
            "fact_edge_gate": float(fact_gate),
            "intact_modulation_gate": float(candidate_modulation_gate),
            "crossing_context_center": CROSSING_CONTEXT_CENTER if candidate.startswith("crossing-") else None,
            "modulation_at_energy_ratio_0p25": _expected_modulation(candidate, 0.25, p),
            "modulation_at_energy_ratio_0p75": _expected_modulation(candidate, 0.75, p),
        },
        "schedule_exact": bool(schedule_exact),
        "off_acquisition_attempts": int(off_acquisition_attempts),
        "off_reproduction_attempts": int(off_reproduction_attempts),
        "value_inheritance_mismatch": int(value_inheritance_mismatch),
        "acquisition_gate_mismatch": int(acquisition_gate_mismatch),
        "births": births,
        "attempts": attempts,
        "successes": successes,
        "post_reproduction_energy_ratio": {role: _distribution(values) for role, values in post_reproduction_energy_ratio.items()},
        "final_alive": final_alive,
        "final_energy_mean": {role: _mean(values) for role, values in final_energy.items()},
        "final_edge_delta_mean": {"acquisition": final_acq, "reproduction": final_rep},
        "final_log_focal_resident_expansion": _safe_log_ratio(final_alive["focal"], final_alive["resident"]),
        "birth_log_focal_resident_expansion": _safe_log_ratio(
            births["focal"] + FOCAL_COUNT,
            births["resident"] + (p.founders - FOCAL_COUNT),
        ),
        "correct_sign_used": False,
        "correct_action_used": False,
        "observer_output_enters_subject_path": False,
        "fitness_selector_used": False,
        "shared_runtime_changed": False,
    }


def _structural_health(arm: dict[str, Any]) -> bool:
    return bool(
        arm["schedule_exact"]
        and int(arm["off_reproduction_attempts"]) == 0
        and int(arm["value_inheritance_mismatch"]) == 0
        and int(arm["acquisition_gate_mismatch"]) == 0
        and not arm["correct_sign_used"]
        and not arm["correct_action_used"]
        and not arm["observer_output_enters_subject_path"]
        and not arm["fitness_selector_used"]
    )


def _worker(job: tuple[int, str]) -> tuple[int, str, dict[str, Any]]:
    seed, arm = job
    return int(seed), arm, _run_arm(seed=int(seed), arm=arm)


def _run_arm_subprocess(*, seed: int, arm: str, output: Path) -> None:
    env = os.environ.copy()
    src_root = str(Path(__file__).resolve().parents[2])
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = src_root if not existing else f"{src_root}{os.pathsep}{existing}"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "se.experiments.subject_vm_context_value_selection_identifiability_sg32",
            "run-arm",
            "--seed",
            str(int(seed)),
            "--arm",
            arm,
            "--output",
            str(output),
        ],
        check=True,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=None,
    )


def _run_arm_panel(*, seeds: tuple[int, ...], arms: tuple[str, ...], arm_dir: str | Path, max_workers: int) -> dict[str, Any]:
    root = Path(arm_dir)
    root.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[int, str, Path]] = []
    completed: list[str] = []
    for seed in seeds:
        for arm in arms:
            path = root / f"seed_{seed}__{arm}.json"
            if path.is_file():
                try:
                    payload = json.loads(path.read_text(encoding="utf-8"))
                    if payload.get("schema") == ARM_SCHEMA and int(payload.get("seed", -1)) == int(seed) and payload.get("arm") == arm:
                        completed.append(path.name)
                        continue
                except Exception:
                    pass
            jobs.append((int(seed), arm, path))
    if jobs:
        workers = min(max(1, int(max_workers)), len(jobs))
        if workers == 1:
            for seed, arm, path in jobs:
                _run_arm_subprocess(seed=seed, arm=arm, output=path)
                completed.append(path.name)
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {
                    pool.submit(_run_arm_subprocess, seed=seed, arm=arm, output=path): (seed, arm, path)
                    for seed, arm, path in jobs
                }
                for future in as_completed(futures):
                    seed, arm, path = futures[future]
                    future.result()
                    completed.append(path.name)
    return {
        "schema": STUDY_SCHEMA,
        "completed": sorted(completed),
        "pending": [],
        "max_workers": int(max_workers),
        "scientific_target_identity_input": False,
        "execution_worker_isolation": "fresh-python-subprocess-per-arm",
    }


def run_panel(*, seeds: tuple[int, ...], arm_dir: str | Path, max_workers: int) -> dict[str, Any]:
    return _run_arm_panel(seeds=seeds, arms=ARMS, arm_dir=arm_dir, max_workers=max_workers)


def _neutral_path_projection(arm: dict[str, Any]) -> dict[str, Any]:
    """Drop only candidate-identity metadata from a modulation-cut arm.

    A zero-modulation value scaffold cannot enter policy/lifecycle physics.
    SG-32 nevertheless proves this empirically in development before allowing
    one shared neutral sham to replace four redundant candidate-specific cuts
    in formal execution.
    """
    projection = dict(arm)
    for key in ("arm", "candidate", "candidate_contract"):
        projection.pop(key, None)
    return projection


def _canonical_sha256(payload: Any) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()

def _paired_candidate(seed: int, root: Path, candidate: str) -> dict[str, Any]:
    intact = json.loads((root / f"seed_{seed}__{candidate}-intact.json").read_text(encoding="utf-8"))
    cut = json.loads((root / f"seed_{seed}__{candidate}-modulation-cut.json").read_text(encoding="utf-8"))
    if intact["focal_founder_entity_ids"] != cut["focal_founder_entity_ids"]:
        raise ValueError("SG-32 matched focal placement mismatch")
    if intact["candidate_contract"] != cut["candidate_contract"]:
        raise ValueError("SG-32 matched candidate graph contract mismatch")
    effect = float(intact["final_log_focal_resident_expansion"] - cut["final_log_focal_resident_expansion"])
    birth_effect = float(intact["birth_log_focal_resident_expansion"] - cut["birth_log_focal_resident_expansion"])
    intact_gap = float(intact["final_edge_delta_mean"]["reproduction"]["focal"] - intact["final_edge_delta_mean"]["reproduction"]["resident"])
    cut_gap = float(cut["final_edge_delta_mean"]["reproduction"]["focal"] - cut["final_edge_delta_mean"]["reproduction"]["resident"])
    focal_context = intact["post_reproduction_energy_ratio"]["focal"]
    return {
        "candidate": candidate,
        "structural_health": bool(_structural_health(intact) and _structural_health(cut)),
        "lineage_invasion_effect": effect,
        "birth_invasion_effect": birth_effect,
        "reproduction_edge_role_gap_effect": float(intact_gap - cut_gap),
        "intact_final_alive": intact["final_alive"],
        "cut_final_alive": cut["final_alive"],
        "intact_births": intact["births"],
        "cut_births": cut["births"],
        "focal_post_reproduction_energy_ratio": focal_context,
        "crossing_context_exposure_both_sides": bool(
            int(focal_context["below_center_count"]) > 0 and int(focal_context["above_center_count"]) > 0
        ) if candidate.startswith("crossing-") else None,
    }


def assemble_development(*, arm_dir: str | Path, output: str | Path) -> dict[str, Any]:
    root = Path(arm_dir)
    per_source = []
    neutral_path_equivalence = []
    for seed in DEVELOPMENT_SEEDS:
        candidates = {candidate: _paired_candidate(int(seed), root, candidate) for candidate in CANDIDATES}
        cut_projections = []
        for candidate in CANDIDATES:
            cut = json.loads((root / f"seed_{seed}__{candidate}-modulation-cut.json").read_text(encoding="utf-8"))
            cut_projections.append(_neutral_path_projection(cut))
        equivalent = bool(all(item == cut_projections[0] for item in cut_projections[1:]))
        neutral_path_equivalence.append(
            {
                "seed": int(seed),
                "candidate_specific_modulation_cut_path_exact": equivalent,
                "shared_neutral_path_projection_sha256": _canonical_sha256(cut_projections[0]),
            }
        )
        per_source.append({"seed": int(seed), "candidates": candidates})
    report = {
        "schema": DEVELOPMENT_SCHEMA,
        "formal": False,
        "seeds": list(DEVELOPMENT_SEEDS),
        "candidates": list(CANDIDATES),
        "per_source": per_source,
        "candidate_specific_modulation_cut_path_equivalence": neutral_path_equivalence,
        "shared_neutral_sham_authorized_for_formal": bool(
            all(item["candidate_specific_modulation_cut_path_exact"] for item in neutral_path_equivalence)
        ),
        "selection_claim_authorized": False,
        "evolved_context_value_qualified": False,
        "interpretation_boundary": "development only; candidate identities are controlled selection probes and no phenotype is predeclared correct",
        "shared_runtime_changed": False,
    }
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report




def _sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _formal_source(seed: int, root: Path) -> dict[str, Any]:
    neutral = json.loads((root / f"seed_{seed}__neutral-sham.json").read_text(encoding="utf-8"))
    if neutral.get("arm") != "neutral-sham" or neutral.get("candidate") != "neutral":
        raise ValueError("SG-32 formal neutral sham identity mismatch")
    if not _structural_health(neutral):
        neutral_health = False
    else:
        neutral_health = True
    neutral_log = float(neutral["final_log_focal_resident_expansion"])
    neutral_focal_ids = neutral["focal_founder_entity_ids"]
    candidates: dict[str, Any] = {}
    for candidate in CANDIDATES:
        arm = json.loads((root / f"seed_{seed}__{candidate}-intact.json").read_text(encoding="utf-8"))
        if arm.get("candidate") != candidate or arm.get("arm") != f"{candidate}-intact":
            raise ValueError("SG-32 formal candidate arm identity mismatch")
        if arm["focal_founder_entity_ids"] != neutral_focal_ids:
            raise ValueError("SG-32 formal focal placement mismatch")
        focal_context = arm["post_reproduction_energy_ratio"]["focal"]
        candidates[candidate] = {
            "candidate": candidate,
            "structural_health": bool(_structural_health(arm)),
            "lineage_score_vs_neutral": float(arm["final_log_focal_resident_expansion"] - neutral_log),
            "birth_score_vs_neutral": float(arm["birth_log_focal_resident_expansion"] - neutral["birth_log_focal_resident_expansion"]),
            "reproduction_edge_role_gap": float(
                arm["final_edge_delta_mean"]["reproduction"]["focal"]
                - arm["final_edge_delta_mean"]["reproduction"]["resident"]
            ),
            "focal_post_reproduction_energy_ratio": focal_context,
            "crossing_context_exposure_both_sides": bool(
                int(focal_context["below_center_count"]) > 0 and int(focal_context["above_center_count"]) > 0
            ) if candidate.startswith("crossing-") else None,
            "final_alive": arm["final_alive"],
            "births": arm["births"],
        }
    return {
        "seed": int(seed),
        "neutral_structural_health": bool(neutral_health),
        "neutral_final_alive": neutral["final_alive"],
        "neutral_births": neutral["births"],
        "candidates": candidates,
    }


def _pairwise_winner_assessment(
    sources: list[dict[str, Any]],
    *,
    minimum_directional_sources: int,
    minimum_mean_pairwise_log_effect: float,
) -> tuple[dict[str, Any], list[str]]:
    scores = {
        phenotype: [
            0.0 if phenotype == "neutral" else float(source["candidates"][phenotype]["lineage_score_vs_neutral"])
            for source in sources
        ]
        for phenotype in FORMAL_PHENOTYPES
    }
    assessment: dict[str, Any] = {}
    winners: list[str] = []
    for phenotype in FORMAL_PHENOTYPES:
        rivals: dict[str, Any] = {}
        stable = True
        for rival in FORMAL_PHENOTYPES:
            if rival == phenotype:
                continue
            diffs = [float(a - b) for a, b in zip(scores[phenotype], scores[rival], strict=True)]
            directional = int(sum(v > 0.0 for v in diffs))
            mean_diff = _mean(diffs)
            passed = bool(
                directional >= int(minimum_directional_sources)
                and mean_diff >= float(minimum_mean_pairwise_log_effect)
            )
            rivals[rival] = {
                "paired_log_effects": diffs,
                "positive_source_count": directional,
                "mean_log_effect": mean_diff,
                "passed": passed,
            }
            stable &= passed
        assessment[phenotype] = {"stable_winner": bool(stable), "rivals": rivals}
        if stable:
            winners.append(phenotype)
    return assessment, winners


def _load_formal_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).resolve()
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-32 formal target schema mismatch")
    source_path = Path(__file__).resolve()
    if target.get("experiment_source_sha256") != _sha256_file(source_path):
        raise ValueError("SG-32 target experiment source identity mismatch")
    config_path = Path(target["config_path"]).resolve()
    if target.get("config_sha256") != _sha256_file(config_path):
        raise ValueError("SG-32 target config identity mismatch")
    development_path = Path(target["development_report_path"]).resolve()
    if target.get("development_report_sha256") != _sha256_file(development_path):
        raise ValueError("SG-32 target development identity mismatch")
    development = json.loads(development_path.read_text(encoding="utf-8"))
    if not bool(development.get("shared_neutral_sham_authorized_for_formal")):
        raise ValueError("SG-32 target requires frozen shared-neutral development equivalence")
    if tuple(target.get("formal_phenotypes", ())) != FORMAL_PHENOTYPES:
        raise ValueError("SG-32 formal phenotype panel mismatch")
    if tuple(target.get("formal_arms", ())) != FORMAL_ARMS:
        raise ValueError("SG-32 formal arm panel mismatch")
    return target


def run_formal_panel(*, target_path: str | Path, arm_dir: str | Path, max_workers: int) -> dict[str, Any]:
    target = _load_formal_target(target_path)
    seeds = tuple(int(v) for v in target["formal_seeds"])
    return _run_arm_panel(seeds=seeds, arms=FORMAL_ARMS, arm_dir=arm_dir, max_workers=max_workers)


def assemble_formal(
    *,
    target_path: str | Path,
    arm_dir: str | Path,
    report_output: str | Path,
    assessment_output: str | Path,
) -> dict[str, Any]:
    target = _load_formal_target(target_path)
    seeds = tuple(int(v) for v in target["formal_seeds"])
    root = Path(arm_dir)
    sources = [_formal_source(seed, root) for seed in seeds]
    q = dict(target["qualification"])
    structural_count = int(sum(
        source["neutral_structural_health"]
        and all(candidate["structural_health"] for candidate in source["candidates"].values())
        for source in sources
    ))
    crossing_exposure_counts = {
        candidate: int(sum(bool(source["candidates"][candidate]["crossing_context_exposure_both_sides"]) for source in sources))
        for candidate in ("crossing-increasing", "crossing-decreasing")
    }
    pairwise, winners = _pairwise_winner_assessment(
        sources,
        minimum_directional_sources=int(q["minimum_directional_sources"]),
        minimum_mean_pairwise_log_effect=float(q["minimum_mean_pairwise_log_effect"]),
    )
    context_identifiable = bool(all(
        count >= int(q["minimum_crossing_context_exposure_sources"])
        for count in crossing_exposure_counts.values()
    ))
    qualified = bool(
        structural_count >= int(q["required_structural_sources"])
        and context_identifiable
        and len(winners) == 1
    )
    status = (
        "QUALIFIED-SIGN-AGNOSTIC-CONTEXT-VALUE-SELECTION-IDENTIFIABILITY-COMPONENT"
        if qualified
        else "NOT-QUALIFIED-SIGN-AGNOSTIC-CONTEXT-VALUE-SELECTION-IDENTIFIABILITY-COMPONENT"
    )
    report = {
        "schema": FORMAL_REPORT_SCHEMA,
        "target": target,
        "sources": sources,
        "shared_neutral_sham": True,
        "evolved_context_value_qualified": False,
        "shared_runtime_changed": False,
    }
    assessment = {
        "schema": FORMAL_ASSESSMENT_SCHEMA,
        "formal": True,
        "status": status,
        "qualified": qualified,
        "source_count": len(sources),
        "structural_health_count": structural_count,
        "crossing_context_exposure_source_counts": crossing_exposure_counts,
        "context_identifiable": context_identifiable,
        "pairwise_winner_assessment": pairwise,
        "stable_winner_candidates": winners,
        "stable_winner": winners[0] if qualified else None,
        "qualification": q,
        "claim_scope": "controlled standing-phenotype lifecycle-selection/task-identifiability only; no mutation+selection integration and no evolved value formation",
        "evolved_context_value_qualified": False,
        "winner_identity_predeclared": False,
        "correct_sign_used": False,
        "correct_action_used": False,
        "fitness_selector_used": False,
    }
    Path(report_output).parent.mkdir(parents=True, exist_ok=True)
    Path(assessment_output).parent.mkdir(parents=True, exist_ok=True)
    Path(report_output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    Path(assessment_output).write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
    return assessment

def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    one = sub.add_parser("run-arm")
    one.add_argument("--seed", type=int, required=True)
    one.add_argument("--arm", required=True)
    one.add_argument("--output", required=True)
    run = sub.add_parser("run-development")
    run.add_argument("--arm-dir", required=True)
    run.add_argument("--max-workers", type=int, required=True)
    run.add_argument("--execution-output")
    ass = sub.add_parser("assemble-development")
    ass.add_argument("--arm-dir", required=True)
    ass.add_argument("--output", required=True)
    formal_run = sub.add_parser("run-formal")
    formal_run.add_argument("--target", required=True)
    formal_run.add_argument("--arm-dir", required=True)
    formal_run.add_argument("--max-workers", type=int, required=True)
    formal_run.add_argument("--execution-output")
    formal_ass = sub.add_parser("assemble-formal")
    formal_ass.add_argument("--target", required=True)
    formal_ass.add_argument("--arm-dir", required=True)
    formal_ass.add_argument("--report-output", required=True)
    formal_ass.add_argument("--assessment-output", required=True)
    args = parser.parse_args()
    if args.cmd == "run-arm":
        payload = _run_arm(seed=int(args.seed), arm=str(args.arm))
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)
        print(json.dumps({"seed": int(args.seed), "arm": str(args.arm), "output": str(path)}, ensure_ascii=False))
    elif args.cmd == "run-development":
        result = run_panel(seeds=DEVELOPMENT_SEEDS, arm_dir=args.arm_dir, max_workers=int(args.max_workers))
        if args.execution_output:
            Path(args.execution_output).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.cmd == "assemble-development":
        print(json.dumps(assemble_development(arm_dir=args.arm_dir, output=args.output), ensure_ascii=False, indent=2))
    elif args.cmd == "run-formal":
        result = run_formal_panel(target_path=args.target, arm_dir=args.arm_dir, max_workers=int(args.max_workers))
        if args.execution_output:
            Path(args.execution_output).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(assemble_formal(target_path=args.target, arm_dir=args.arm_dir, report_output=args.report_output, assessment_output=args.assessment_output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
