"""SG-55 source-level formal for evolved resource0 value → physical ThoughtEvent attribution.

SG-54 is a bounded-positive development, but donors are not independent
replicates and SG-14's historical formal claim is multi-fact rather than an
exact-resource0 preregistration. SG-55 therefore uses fresh selection sources
as the only replication unit. Each source reruns the frozen SG-14 mechanism
with matched de-novo intact/write-cut arms, preregisters a direction-only
resource0 selection gate, and transfers a result-blind identity-hash donor
panel into the unchanged SG-38/44 physical attribution fixture.

All blind donors remain in the source aggregate. Zero carriers contribute zero;
negative carriers contribute their signed physical effect. No donor is removed
or replaced by gate sign, magnitude, fitness, lineage performance, or physical
outcome.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..runtime.sim import Simulation
from . import subject_vm_multifact_value_readout_selection_sg14 as sg14
from . import subject_vm_original_attribution_distributed_boundary_sg44 as sg44
from . import subject_vm_sg14_evolved_value_physical_integration_sg54 as sg54
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-55"
TARGET_SCHEMA = "se-sg55-source-level-evolved-resource0-physical-formal-target-v1"
SELECTION_RECORD_SCHEMA = "se-sg55-source-level-resource0-selection-record-v1"
PHYSICAL_RECORD_SCHEMA = "se-sg55-source-level-resource0-physical-record-v1"
REPORT_SCHEMA = "se-sg55-source-level-evolved-resource0-physical-formal-report-v1"
ASSESSMENT_SCHEMA = "se-sg55-source-level-evolved-resource0-physical-formal-assessment-v1"
EXECUTION_SCHEMA = "se-sg55-source-level-evolved-resource0-physical-formal-execution-v1"
PARENT_AUTHORITY = "7f3d1c59edbc27b0f3bb6496a494473a1616b62f"

# SHA256("SG55-FORMAL-i") derived before any SG-55 outcome.
FORMAL_SEEDS = (
    2145268118,
    2105488623,
    1180448631,
    1435578092,
    1172167352,
    1471551968,
    1884132892,
    182351660,
)
PHYSICAL_SEEDS = {seed: seed ^ 0x55AA55AA for seed in FORMAL_SEEDS}
PANEL_SIZE = 8
REQUIRED_SOURCES = 7
WORLDS = sg54.PHYSICAL_WORLDS
RECODINGS = sg54.PHYSICAL_RECODINGS
EVOLVED_ARMS = sg54.EVOLVED_ARMS
CONTROL_ARMS = sg54.CONTROL_ARMS
EPS = sg14.EPS


@dataclass(frozen=True)
class FormalCriteria:
    required_source_count: int = REQUIRED_SOURCES

    def validate(self) -> None:
        if self.required_source_count != 7:
            raise ValueError("SG-55 required source count changed")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _source_paths() -> tuple[str, ...]:
    return (
        "src/se/experiments/subject_vm_sg14_evolved_value_physical_integration_formal_sg55.py",
        "src/se/experiments/subject_vm_sg14_evolved_value_physical_integration_sg54.py",
        "src/se/experiments/subject_vm_multifact_value_readout_selection_sg14.py",
        "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
        "src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py",
        "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json",
        "studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1/run_formal_resumable_processes.py",
        "studies/d1z_sg14_evolved_value_physical_attribution_integration_sg54_v1/final/sg54_diagnosis.json",
        "studies/d1z_subject_vm_multifact_value_readout_selection_sg14_v1/final/sg14_assessment.json",
        "protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json",
        "protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json",
        "docs/results/SG54_SG14_RESOURCE0_PHYSICAL_INTEGRATION_DEVELOPMENT.md",
        "docs/迭代/v0.193_SG55_资源价值接回物理归因正式复现.md",
    )


def route_audit() -> dict[str, Any]:
    return {
        "schema": "se-sg55-source-level-formal-route-audit-v1",
        "status": "FORMAL-FROZEN-SOURCE-LEVEL-RESOURCE0-INTEGRATION",
        "main_experiment": "original layered ThoughtEvent physical attribution with evolved value carrier",
        "replication_unit": "fresh SG-14 selection source",
        "donor_is_independent_replication_unit": False,
        "donor_panel_size": PANEL_SIZE,
        "donor_rule": "sha256(SG54-DONOR|selection_seed|final_alive_entity_id), first 8",
        "donor_rule_reads_gate_or_outcome": False,
        "zero_or_negative_donor_removed": False,
        "physical_source_aggregate_includes_all_donors": True,
        "physical_source_aggregate_is_signed": True,
        "donor_level_votes_for_formal_qualification": False,
        "sg14_parameters_changed": False,
        "sg38_parameters_changed": False,
        "resource0_coordinate_preexisting": True,
        "transferred_state": "resource0 hereditary node_modulation_gate scalar only",
        "full_evolved_graph_transferred": False,
        "claim_scope": "source-level resource0 sign-carrier compositional integration; not graded value magnitude or full evolved-graph transplantation",
        "development_effect_size_threshold_reused": False,
    }


def _resource0_exact_gate(*, intact_exact: dict[str, Any], write_cut_exact: dict[str, Any]) -> dict[str, bool]:
    """Direction-only exact-resource0 selection gate.

    The gate deliberately uses each arm's own neutral-parent mutation supply as
    its reference.  It does not reuse any SG-54 development effect size.
    """
    i_supply = intact_exact["neutral_parent_resource0_mutation_supply"]
    c_supply = write_cut_exact["neutral_parent_resource0_mutation_supply"]
    i_final = intact_exact["final_population_resource0_readout"]
    c_final = write_cut_exact["final_population_resource0_readout"]
    i_enrichment = float(i_final["positive_fraction_nonzero"]) - float(i_supply["positive_fraction_nonzero"])
    c_enrichment = float(c_final["positive_fraction_nonzero"]) - float(c_supply["positive_fraction_nonzero"])
    return {
        "intact_supply_both_signs": int(i_supply["positive"]) > 0 and int(i_supply["negative"]) > 0,
        "write_cut_supply_both_signs": int(c_supply["positive"]) > 0 and int(c_supply["negative"]) > 0,
        "intact_final_resource0_mean_gt_zero": float(i_final["mean"]) > 0.0,
        "intact_final_resource0_mean_gt_write_cut": float(i_final["mean"]) > float(c_final["mean"]),
        "intact_positive_fraction_enrichment_gt_zero": i_enrichment > 0.0,
        "intact_enrichment_gt_write_cut_enrichment": i_enrichment > c_enrichment,
    }


def _blind_panel_signed_mean(values: list[float]) -> float:
    """Aggregate every frozen blind donor; no sign/zero filtering is legal."""
    if len(values) != PANEL_SIZE:
        raise ValueError(f"SG-55 blind panel aggregate requires exactly {PANEL_SIZE} donors")
    return float(np.mean(np.asarray(values, dtype=np.float64)))


def _sg14_target() -> dict[str, Any]:
    return json.loads(Path("protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json").read_text(encoding="utf-8"))


def _sg44_target() -> dict[str, Any]:
    return json.loads(Path("protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json").read_text(encoding="utf-8"))


def target_payload() -> dict[str, Any]:
    c = FormalCriteria(); c.validate()
    sg14_target = _sg14_target()
    historical = set(int(v) for v in sg14_target["formal_seeds"]) | set(int(v) for v in sg14.DEVELOPMENT_SEEDS) | set(sg54.SELECTION_SEEDS)
    if historical & set(FORMAL_SEEDS):
        raise ValueError("SG-55 formal seeds overlap prior SG-14/54 sources")
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "formal_seeds": list(FORMAL_SEEDS),
        "physical_seed_map": [{"selection_seed": s, "physical_seed": PHYSICAL_SEEDS[s]} for s in FORMAL_SEEDS],
        "donor_panel_size": PANEL_SIZE,
        "criteria": asdict(c),
        "sg14_parameters": dict(sg14_target["parameters"]),
        "sg14_frozen_qualification": dict(sg14_target["qualification"]),
        "sg44_frozen_criteria": dict(_sg44_target()["criteria"]),
        "physical_worlds": list(WORLDS),
        "physical_recodings": list(RECODINGS),
        "evolved_arms": list(EVOLVED_ARMS),
        "control_arms": list(CONTROL_ARMS),
        "expected_selection_records": len(FORMAL_SEEDS),
        "expected_donor_physical_records": len(FORMAL_SEEDS) * PANEL_SIZE * len(WORLDS) * len(RECODINGS) * len(EVOLVED_ARMS),
        "expected_control_physical_records": len(FORMAL_SEEDS) * len(WORLDS) * len(RECODINGS) * len(CONTROL_ARMS),
        "expected_physical_records": len(FORMAL_SEEDS) * (PANEL_SIZE * len(WORLDS) * len(RECODINGS) * len(EVOLVED_ARMS) + len(WORLDS) * len(RECODINGS) * len(CONTROL_ARMS)),
        "resource0_exact_selection_gate": {
            "intact_neutral_parent_supply_requires_both_signs": True,
            "write_cut_neutral_parent_supply_requires_both_signs": True,
            "intact_final_resource0_mean_gt_zero": True,
            "intact_final_resource0_mean_gt_write_cut": True,
            "intact_positive_fraction_enrichment_gt_zero": True,
            "intact_enrichment_gt_write_cut_enrichment": True,
            "numeric_effect_size_floor": None,
        },
        "physical_source_gate": {
            "blind_panel_mean_edge_reweight_gt_zero_in_each_recoding": True,
            "blind_panel_mean_physical_reweight_gt_zero_in_each_recoding": True,
            "zero_donors_included_in_mean": True,
            "negative_donors_included_with_signed_effect": True,
            "donor_level_votes_for_qualification": False,
            "positive_carrier_controls_reuse_sg44_frozen_floors": True,
            "zero_carrier_requires_null_evolved_intact": True,
            "controlled_fixture_direction_required": True,
        },
        "route_audit": route_audit(),
        "formal_evidence": True,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    old = Path.cwd()
    try:
        # target_payload reads repository-relative frozen targets.
        import os
        os.chdir(project)
        core = target_payload()
    finally:
        os.chdir(old)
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
    if _canonical_sha256({k: v for k, v in payload.items() if k != "canonical_sha256"}) != canonical:
        raise ValueError("SG-55 target canonical SHA mismatch")
    old = Path.cwd()
    try:
        import os
        os.chdir(project)
        core = target_payload()
    finally:
        os.chdir(old)
    if {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}} != core:
        raise ValueError("SG-55 target scientific payload mismatch")
    for row in payload.get("source_identity", []):
        path = project / str(row["path"])
        if _sha256_file(path) != str(row["sha256"]):
            raise ValueError(f"SG-55 frozen source changed: {row['path']}")
    return {"status": "VERIFIED", "target_sha256": str(canonical), "source_count": len(payload.get("source_identity", []))}


def _run_denovo_arm(*, seed: int, write_cut: bool, runtime_dir: Path, collect_panel: bool) -> dict[str, Any]:
    p = sg14.Parameters(seeds=(int(seed),)); p.validate()
    base = load_config(sg14.BASE_CONFIG)
    cfg = sg14._configured_world(base, seed=int(seed), p=p, evolve_readout=True)
    sim = Simulation(cfg, runtime_dir, backend="cpu")
    sim.freeze_genotype = True
    initial = sg14._alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(p.initial_fertility)
    sim.entities.x[initial] = np.float32(0.5); sim.entities.y[initial] = np.float32(0.5)
    sg14._configure_graph(sim, initial, p, controlled_value=False)
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-55 selection requires SubjectVM storage")
    founder_vectors = [sg14._gate_vector(storage, int(row)) for row in initial.tolist()]
    useful_supply: list[float] = []
    resource0_supply: list[float] = []
    distractor_supply: list[float] = []
    site_counts = {"resource0": 0, "resource3": 0, "distractor": 0, "other": 0}
    action_hasher = hashlib.sha256(); resource_budget_exact = True; harvest_attempts = 0; harvest_successes = 0
    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        resource_budget_exact &= bool(sg14._fixed_global_resource_budget(sim, p))
        before = {int(sim.entities.entity_id[row]): sg14._gate_vector(storage, int(row)) for row in sg14._alive_rows(sim).tolist()}
        sim.step()
        intents = sim.last_intents; resolutions = sim.last_resolutions
        if intents is not None:
            actors = np.asarray(intents.carrier_index, dtype=np.int32); actions = np.asarray(intents.action, dtype=np.int16)
            actor_ids = np.asarray(sim.entities.entity_id[actors], dtype=np.uint64)
            action_hasher.update(actor_ids.tobytes()); action_hasher.update(actions.tobytes())
            harvesting = actions == int(sg14.Action.HARVEST)
            harvest_attempts += int(np.count_nonzero(harvesting))
            if resolutions is not None:
                harvest_successes += int(np.count_nonzero(harvesting & np.asarray(resolutions.success, dtype=bool)))
        row_by_id = sg14._row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(), np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(), strict=True):
            parent_vector = before[int(parent_id)]
            row = row_by_id.get(int(child_id))
            if row is None:
                raise RuntimeError("SG-55 newborn missing after ordinary birth commit")
            child_vector = sg14._gate_vector(storage, row)
            if all(abs(v) <= EPS for v in parent_vector):
                diffs = np.asarray(child_vector, dtype=np.float64) - np.asarray(parent_vector, dtype=np.float64)
                changed = np.flatnonzero(np.abs(diffs) > EPS)
                if changed.size == 1:
                    idx = int(changed[0]); value = float(child_vector[idx])
                    if idx == 0:
                        site_counts["resource0"] += 1; resource0_supply.append(value); useful_supply.append(value)
                    elif idx == 1:
                        site_counts["resource3"] += 1; useful_supply.append(value)
                    else:
                        site_counts["distractor"] += 1; distractor_supply.append(value)
                elif changed.size:
                    site_counts["other"] += 1
        if write_cut:
            alive = sg14._alive_rows(sim)
            storage.node_learned_bias_delta[alive] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive] = np.float32(0.0)
    alive = sg14._alive_rows(sim)
    vectors = [sg14._gate_vector(storage, int(row)) for row in alive.tolist()]
    useful_scores = np.asarray([sg14._useful_score(v) for v in vectors], dtype=np.float64)
    distractor = np.asarray([v[2] for v in vectors], dtype=np.float64)
    resource0 = np.asarray([v[0] for v in vectors], dtype=np.float64)
    learned = storage.node_learned_bias_delta[alive, sg14.HARVEST_NODE].astype(np.float64)
    compatible = {
        "label": "de-novo-cut" if write_cut else "de-novo-intact",
        "controlled_value": False,
        "evolve_readout": True,
        "write_cut": bool(write_cut),
        "founder_gate_vectors": founder_vectors[:4],
        "resource_budget_exact_every_tick": bool(resource_budget_exact),
        "final_alive": int(alive.size),
        "total_births": int(sim.total_births),
        "total_deaths": int(sim.total_deaths),
        "harvest_attempts": int(harvest_attempts),
        "harvest_successes": int(harvest_successes),
        "neutral_parent_useful_mutation_supply": sg14._distribution(useful_supply),
        "neutral_parent_distractor_mutation_supply": sg14._distribution(distractor_supply),
        "neutral_parent_mutation_site_counts": site_counts,
        "final_useful_readout_score": sg14._distribution(useful_scores),
        "final_distractor_readout": sg14._distribution(distractor),
        "final_mean_harvest_learned_bias": float(np.mean(learned)) if learned.size else 0.0,
        "final_positive_useful_mean_harvest_learned_bias": float(np.mean(learned[useful_scores > EPS])) if np.any(useful_scores > EPS) else 0.0,
        "action_trajectory_fingerprint": action_hasher.hexdigest(),
    }
    exact = {
        "neutral_parent_resource0_mutation_supply": sg14._distribution(resource0_supply),
        "final_population_resource0_readout": sg14._distribution(resource0),
    }
    panel: list[dict[str, Any]] = []
    if collect_panel:
        selected_rows = sg54._identity_hash_panel(alive, entity_ids=np.asarray(sim.entities.entity_id), seed=int(seed), panel_size=PANEL_SIZE)
        for rank, row in enumerate(selected_rows):
            vector = sg14._gate_vector(storage, int(row)); entity_id = int(sim.entities.entity_id[row])
            panel.append({
                "donor_rank": rank,
                "identity_hash": sg54._identity_hash(int(seed), entity_id),
                "entity_id": entity_id,
                "lineage_subject_id": int(sim.entities.lineage_subject_id[row]),
                "generation": int(sim.entities.generation[row]),
                "resource0_hereditary_modulation_gate": float(vector[0]),
                "resource3_hereditary_modulation_gate": float(vector[1]),
                "distractor_hereditary_modulation_gate": float(vector[2]),
                "hereditary_readout_vector_sha256": hashlib.sha256(np.asarray(vector, dtype=np.float32).tobytes()).hexdigest(),
            })
    return {"compatible": compatible, "exact": exact, "donor_panel": panel}


def run_selection_record(*, seed: int, runtime_dir: Path, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in FORMAL_SEEDS:
        raise ValueError("SG-55 selection seed outside frozen panel")
    p = sg14.Parameters(seeds=(int(seed),)); p.validate()
    controls = {
        "controlled-value-intact": sg14._run_arm(seed=int(seed), p=p, controlled_value=True, evolve_readout=False, write_cut=False),
        "controlled-value-write-cut": sg14._run_arm(seed=int(seed), p=p, controlled_value=True, evolve_readout=False, write_cut=True),
    }
    intact = _run_denovo_arm(seed=int(seed), write_cut=False, runtime_dir=runtime_dir / "denovo_intact", collect_panel=True)
    cut = _run_denovo_arm(seed=int(seed), write_cut=True, runtime_dir=runtime_dir / "denovo_write_cut", collect_panel=False)
    arms = {
        **controls,
        "de-novo-intact": intact["compatible"],
        "de-novo-write-cut": cut["compatible"],
    }
    sg14_assessment = sg14.assess({"records": [{"seed": int(seed), "arms": arms}]}, dict(target["sg14_frozen_qualification"]))["sources"][0]
    exact_gate = _resource0_exact_gate(intact_exact=intact["exact"], write_cut_exact=cut["exact"])
    return {
        "schema": SELECTION_RECORD_SCHEMA,
        "stage": STAGE,
        "status": "FORMAL-SELECTION-RECORD",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_seed": int(seed),
        "physical_seed": int(PHYSICAL_SEEDS[int(seed)]),
        "route_audit": route_audit(),
        "sg14_multifact_source_assessment": sg14_assessment,
        "resource0_exact_gate": exact_gate,
        "resource0_exact_gate_pass": bool(all(exact_gate.values())),
        "de_novo_intact_resource0": intact["exact"],
        "de_novo_write_cut_resource0": cut["exact"],
        "donor_panel": intact["donor_panel"],
        "donor_panel_resource0": sg14._distribution([r["resource0_hereditary_modulation_gate"] for r in intact["donor_panel"]]),
        "formal_evidence": True,
    }


def run_donor_physical_record(*, selection_record: dict[str, Any], donor_rank: int, world: str, recoding: str, integration_arm: str, runtime_dir: Path, target: dict[str, Any]) -> dict[str, Any]:
    if integration_arm not in EVOLVED_ARMS:
        raise ValueError("SG-55 donor arm outside frozen panel")
    if selection_record.get("schema") != SELECTION_RECORD_SCHEMA or selection_record.get("target_sha256") != target.get("canonical_sha256"):
        raise ValueError("SG-55 selection record identity mismatch")
    donor = selection_record["donor_panel"][int(donor_rank)]
    gate = float(donor["resource0_hereditary_modulation_gate"])
    raw, injection = sg54._physical_base(
        physical_seed=int(selection_record["physical_seed"]), world=world, recoding=recoding,
        integration_arm=integration_arm, donor_gate=gate, runtime_dir=runtime_dir,
    )
    return {
        "schema": PHYSICAL_RECORD_SCHEMA,
        "stage": STAGE,
        "status": "FORMAL-DONOR-PHYSICAL-RECORD",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_seed": int(selection_record["selection_seed"]),
        "physical_seed": int(selection_record["physical_seed"]),
        "record_role": "donor",
        "donor_rank": int(donor_rank),
        "donor_identity": donor,
        "world": world,
        "recoding": recoding,
        "integration_arm": integration_arm,
        "injection_audit": injection,
        "sg38_record": raw,
        "formal_evidence": True,
    }


def run_control_physical_record(*, selection_seed: int, world: str, recoding: str, integration_arm: str, runtime_dir: Path, target: dict[str, Any]) -> dict[str, Any]:
    if int(selection_seed) not in FORMAL_SEEDS or integration_arm not in CONTROL_ARMS:
        raise ValueError("SG-55 control outside frozen panel")
    raw, injection = sg54._physical_base(
        physical_seed=int(PHYSICAL_SEEDS[int(selection_seed)]), world=world, recoding=recoding,
        integration_arm=integration_arm, donor_gate=None, runtime_dir=runtime_dir,
    )
    return {
        "schema": PHYSICAL_RECORD_SCHEMA,
        "stage": STAGE,
        "status": "FORMAL-CONTROL-PHYSICAL-RECORD",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_seed": int(selection_seed),
        "physical_seed": int(PHYSICAL_SEEDS[int(selection_seed)]),
        "record_role": "control",
        "donor_rank": None,
        "donor_identity": None,
        "world": world,
        "recoding": recoding,
        "integration_arm": integration_arm,
        "injection_audit": injection,
        "sg38_record": raw,
        "formal_evidence": True,
    }


def _selection_path(record_dir: Path, seed: int) -> Path:
    return record_dir / f"{seed}.json"


def _donor_key(seed: int, rank: int, world: str, recoding: str, arm: str) -> str:
    return f"{seed}__d{rank:02d}__{world}__{recoding}__{arm}"


def _control_key(seed: int, world: str, recoding: str, arm: str) -> str:
    return f"{seed}__control__{world}__{recoding}__{arm}"


def _load_physical(path: Path, target_sha: str) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(path)
    row = json.loads(path.read_text(encoding="utf-8"))
    if row.get("schema") != PHYSICAL_RECORD_SCHEMA or row.get("target_sha256") != target_sha:
        raise ValueError(f"SG-55 physical record identity mismatch: {path.name}")
    return row


def _zero_donor_null(pair: dict[str, dict[str, Any]]) -> bool:
    m = sg44._record_pair_metrics(pair["exposure-causal"]["evolved-intact"]["sg38_record"], pair["defense-causal"]["evolved-intact"]["sg38_record"])
    return all(abs(float(v)) <= 1e-12 for k, v in m.items() if k.endswith("edge") or k.endswith("physical"))


def assemble_formal(*, selection_dir: Path, physical_dir: Path, output_root: Path, target: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    criteria = FormalCriteria(**target["criteria"]); criteria.validate()
    sg44_criteria = sg44.FormalCriteria(**target["sg44_frozen_criteria"]); sg44_criteria.validate()
    source_rows = []; physical_count = 0
    for seed in FORMAL_SEEDS:
        sp = _selection_path(selection_dir, seed)
        selection = json.loads(sp.read_text(encoding="utf-8"))
        if selection.get("schema") != SELECTION_RECORD_SCHEMA or selection.get("target_sha256") != target.get("canonical_sha256"):
            raise ValueError(f"SG-55 selection identity mismatch: {seed}")
        controls: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
        fixture_rows = {}
        for rec in RECODINGS:
            intact_pair = {}
            for world in WORLDS:
                controls[(world, rec)] = {}
                for arm in CONTROL_ARMS:
                    row = _load_physical(physical_dir / f"{_control_key(seed, world, rec, arm)}.json", str(target["canonical_sha256"])); physical_count += 1
                    controls[(world, rec)][arm] = row
                intact_pair[world] = controls[(world, rec)]["controlled-intact"]["sg38_record"]
            fm = sg44._record_pair_metrics(intact_pair["exposure-causal"], intact_pair["defense-causal"])
            fixture_rows[rec] = {
                "distributed_direction": bool(fm["edge_reweight_exposure_to_defense"] > 0.0 and fm["physical_reweight_exposure_to_defense"] > 0.0),
                "causal_floor": bool(
                    float(intact_pair["exposure-causal"]["causal_contained_gain"]) >= sg44_criteria.causal_physical_gain_floor
                    and float(intact_pair["defense-causal"]["causal_contained_gain"]) >= sg44_criteria.causal_physical_gain_floor
                    and float(intact_pair["exposure-causal"]["causal_edge_alignment"]) >= sg44_criteria.causal_edge_alignment_floor
                    and float(intact_pair["defense-causal"]["causal_edge_alignment"]) >= sg44_criteria.causal_edge_alignment_floor
                ),
                "metrics": fm,
            }
        donor_rows = []
        aggregate = {rec: {"edge": [], "physical": []} for rec in RECODINGS}
        positive_controls_ok = True; zero_null_ok = True; injection_ok = True
        for donor in selection["donor_panel"]:
            rank = int(donor["donor_rank"]); gate = float(donor["resource0_hereditary_modulation_gate"])
            rec_rows = {}
            for rec in RECODINGS:
                pair: dict[str, dict[str, Any]] = {}
                combo_controls = {}
                for world in WORLDS:
                    arms = {}
                    for arm in EVOLVED_ARMS:
                        row = _load_physical(physical_dir / f"{_donor_key(seed, rank, world, rec, arm)}.json", str(target["canonical_sha256"])); physical_count += 1
                        arms[arm] = row
                        injection_ok &= bool(row["injection_audit"]["mapping_exact"] and row["injection_audit"]["feedback_port_matches_fixed_physical_loss"] and row["injection_audit"]["fresh_acquired_node_l1"] == 0.0 and row["injection_audit"]["fresh_acquired_edge_l1"] == 0.0)
                    pair[world] = arms
                    if gate > EPS:
                        combo_controls[world] = sg44._raw_combo_controls(
                            arms["evolved-intact"]["sg38_record"],
                            {
                                "causal-recall-cut": arms["evolved-causal-recall-cut"]["sg38_record"],
                                "noncausal-recall-cut": arms["evolved-noncausal-recall-cut"]["sg38_record"],
                                "plasticity-write-cut": arms["evolved-plasticity-write-cut"]["sg38_record"],
                                "zero-value": controls[(world, rec)]["zero-value"]["sg38_record"],
                            }, sg44_criteria,
                        )
                        positive_controls_ok &= all(combo_controls[world].values())
                m = sg44._record_pair_metrics(pair["exposure-causal"]["evolved-intact"]["sg38_record"], pair["defense-causal"]["evolved-intact"]["sg38_record"])
                aggregate[rec]["edge"].append(float(m["edge_reweight_exposure_to_defense"]))
                aggregate[rec]["physical"].append(float(m["physical_reweight_exposure_to_defense"]))
                if abs(gate) <= EPS:
                    zero_null_ok &= _zero_donor_null(pair)
                rec_rows[rec] = {"metrics": m, "positive_carrier_controls": combo_controls if gate > EPS else None}
            donor_rows.append({"donor": donor, "recodings": rec_rows})
        aggregate_rows = {}
        aggregate_ok = True
        for rec in RECODINGS:
            e = _blind_panel_signed_mean(aggregate[rec]["edge"]); ph = _blind_panel_signed_mean(aggregate[rec]["physical"])
            ok = e > 0.0 and ph > 0.0
            aggregate_rows[rec] = {"blind_panel_mean_edge_reweight": e, "blind_panel_mean_physical_reweight": ph, "positive_direction": ok}
            aggregate_ok &= ok
        selection_ok = bool(
            selection["sg14_multifact_source_assessment"]["controlled_value_health"]
            and selection["sg14_multifact_source_assessment"]["value_readout_selection"]
            and selection["resource0_exact_gate_pass"]
        )
        fixture_ok = all(bool(x["distributed_direction"] and x["causal_floor"]) for x in fixture_rows.values())
        source_ok = bool(selection_ok and fixture_ok and aggregate_ok and positive_controls_ok and zero_null_ok and injection_ok)
        source_rows.append({
            "selection_seed": seed,
            "physical_seed": PHYSICAL_SEEDS[seed],
            "qualified": source_ok,
            "selection_qualified": selection_ok,
            "sg14_multifact_source_assessment": selection["sg14_multifact_source_assessment"],
            "resource0_exact_gate": selection["resource0_exact_gate"],
            "donor_panel_resource0": selection["donor_panel_resource0"],
            "blind_panel_aggregate": aggregate_rows,
            "positive_carrier_controls_healthy": bool(positive_controls_ok),
            "zero_carrier_null_healthy": bool(zero_null_ok),
            "injection_audit_healthy": bool(injection_ok),
            "controlled_fixture": fixture_rows,
            "donors": donor_rows,
        })
    qualified = sum(int(s["qualified"]) for s in source_rows)
    formal_ok = qualified >= criteria.required_source_count
    status = "QUALIFIED-SOURCE-LEVEL-EVOLVED-RESOURCE0-PHYSICAL-THOUGHTEVENT-INTEGRATION" if formal_ok else "NOT-QUALIFIED-SOURCE-LEVEL-EVOLVED-RESOURCE0-PHYSICAL-THOUGHTEVENT-INTEGRATION"
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "status": "FORMAL-COMPLETE",
        "formal_status": status,
        "target_sha256": str(target["canonical_sha256"]),
        "source_count": len(source_rows),
        "qualified_source_count": qualified,
        "required_source_count": criteria.required_source_count,
        "physical_record_count": physical_count,
        "sources": source_rows,
        "route_audit": route_audit(),
        "claim_boundary": route_audit()["claim_scope"],
    }
    assessment = {
        "schema": ASSESSMENT_SCHEMA,
        "status": status,
        "qualified": formal_ok,
        "qualified_source_count": qualified,
        "required_source_count": criteria.required_source_count,
        "claim_boundary": route_audit()["claim_scope"],
    }
    execution = {
        "schema": EXECUTION_SCHEMA,
        "status": "COMPLETE",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_records": len(FORMAL_SEEDS),
        "expected_selection_records": int(target["expected_selection_records"]),
        "physical_records": physical_count,
        "expected_physical_records": int(target["expected_physical_records"]),
    }
    output_root.mkdir(parents=True, exist_ok=True)
    _write_json(output_root / "formal_report.json", report); _write_json(output_root / "formal_assessment.json", assessment); _write_json(output_root / "execution.json", execution)
    return report, assessment, execution


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__); sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("write-target"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("verify-target"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True)
    p = sub.add_parser("selection-record"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--seed", type=int, required=True); p.add_argument("--runtime-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("donor-physical-record"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--selection-record", type=Path, required=True); p.add_argument("--donor-rank", type=int, required=True); p.add_argument("--world", choices=WORLDS, required=True); p.add_argument("--recoding", choices=RECODINGS, required=True); p.add_argument("--arm", choices=EVOLVED_ARMS, required=True); p.add_argument("--runtime-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("control-physical-record"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--selection-seed", type=int, required=True); p.add_argument("--world", choices=WORLDS, required=True); p.add_argument("--recoding", choices=RECODINGS, required=True); p.add_argument("--arm", choices=CONTROL_ARMS, required=True); p.add_argument("--runtime-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("assemble-formal"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--selection-dir", type=Path, required=True); p.add_argument("--physical-dir", type=Path, required=True); p.add_argument("--output-root", type=Path, required=True)
    args = ap.parse_args(); project = args.project.resolve()
    if args.command == "write-target":
        print(json.dumps({"target_sha256": write_target(project=project, output=args.output)["canonical_sha256"]})); return
    target = json.loads(args.target.read_text(encoding="utf-8")); verify_target(project=project, target=args.target)
    if args.command == "verify-target":
        print(json.dumps(verify_target(project=project, target=args.target), indent=2)); return
    if args.command == "selection-record":
        _write_json(args.output, run_selection_record(seed=args.seed, runtime_dir=args.runtime_dir, target=target)); return
    if args.command == "donor-physical-record":
        selection = json.loads(args.selection_record.read_text(encoding="utf-8")); _write_json(args.output, run_donor_physical_record(selection_record=selection, donor_rank=args.donor_rank, world=args.world, recoding=args.recoding, integration_arm=args.arm, runtime_dir=args.runtime_dir, target=target)); return
    if args.command == "control-physical-record":
        _write_json(args.output, run_control_physical_record(selection_seed=args.selection_seed, world=args.world, recoding=args.recoding, integration_arm=args.arm, runtime_dir=args.runtime_dir, target=target)); return
    report, assessment, execution = assemble_formal(selection_dir=args.selection_dir, physical_dir=args.physical_dir, output_root=args.output_root, target=target)
    print(json.dumps({"report": report, "assessment": assessment, "execution": execution}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
