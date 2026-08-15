"""SG-34 rare-invasion lifecycle conversion component.

SG-33 showed that SG-32 has a stable proximal birth ordering but loses that
ordering by final lineage representation.  SG-34 changes only the initial focal
frequency from the frozen SG-32 8/48 standing probe to one nested founder out of
48.  It tests whether the empirically observed proximal static+/neutral/static-
ordering can survive real lifecycle conversion when the candidate begins at a
mutation-like rare frequency.

The positive/negative labels are diagnostic coordinates inherited from the
frozen SG-33 proximal ordering; they are not declared good/bad values.
"""
from __future__ import annotations

import argparse
import hashlib
from dataclasses import asdict
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from .subject_vm_context_conditioned_joint_opportunity_sg18 import ACQ_EDGE, ACQ_READOUT_NODE, REP_EDGE, REP_READOUT_NODE, _apply_opportunities
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from .subject_vm_denovo_context_joint_value_formation_sg19 import EPS, Parameters, _configured
from .subject_vm_rare_reproduction_sign_invasion_sg25 import FOCAL_ASSIGNMENT_XOR, _mean, _safe_log_ratio, _focal_entities
from .subject_vm_context_value_selection_identifiability_sg32 import (
    VALUE_CONTEXT_NODE,
    VALUE_FACT_NODE,
    VALUE_CONTEXT_EDGE,
    VALUE_FACT_EDGE,
    _candidate_contract,
    _configure_value_scaffold,
    _role_means,
    _distribution,
)

STUDY_SCHEMA = "se-subject-vm-rare-value-invasion-frequency-sg34-study-v1"
ARM_SCHEMA = "se-subject-vm-rare-value-invasion-frequency-sg34-arm-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-rare-value-invasion-frequency-sg34-development-v1"
FORMAL_REPORT_SCHEMA = "se-subject-vm-rare-value-invasion-frequency-sg34-formal-report-v1"
FORMAL_ASSESSMENT_SCHEMA = "se-subject-vm-rare-value-invasion-frequency-sg34-formal-assessment-v1"
TARGET_SCHEMA = "se-subject-vm-rare-value-invasion-frequency-sg34-target-v1"
DEVELOPMENT_SEEDS = (34001, 34002)
RARE_FOCAL_COUNT = 1
RARE_PLACEMENTS = tuple(range(8))
ARMS = ("static-positive-rare", "neutral-rare-sham", "static-negative-rare")


def _rare_focal_entities(entity_ids: np.ndarray, seed: int, placement_index: int = 0) -> set[int]:
    if int(placement_index) not in RARE_PLACEMENTS:
        raise ValueError(f"SG-34 placement_index must be one of {RARE_PLACEMENTS}")
    ids = np.asarray(entity_ids, dtype=np.uint64).copy()
    rng = np.random.default_rng(np.uint64(seed) ^ np.uint64(FOCAL_ASSIGNMENT_XOR))
    rng.shuffle(ids)
    return {int(ids[int(placement_index)])}


def _arm_contract(arm: str) -> tuple[str, bool]:
    if arm == "static-positive-rare":
        return "static-positive", False
    if arm == "static-negative-rare":
        return "static-negative", False
    if arm == "neutral-rare-sham":
        return "static-positive", True
    raise ValueError(f"unknown SG-34 arm {arm!r}")


def _structural_health(arm: dict[str, Any]) -> bool:
    return bool(
        arm["schedule_exact"]
        and int(arm["off_reproduction_attempts"]) == 0
        and int(arm["value_inheritance_mismatch"]) == 0
        and int(arm["acquisition_gate_mismatch"]) == 0
        and arm["rare_focal_count"] == RARE_FOCAL_COUNT
        and arm["rare_focal_is_subset_of_sg32_focal_set"]
        and not arm["correct_sign_used"]
        and not arm["correct_action_used"]
        and not arm["observer_output_enters_subject_path"]
        and not arm["fitness_selector_used"]
    )


def _run_arm(*, seed: int, arm: str, placement_index: int = 0) -> dict[str, Any]:
    candidate, modulation_cut = _arm_contract(arm)
    p = Parameters(seeds=(int(seed),))
    p.validate()
    cfg = _configured(int(seed), p, evolve_readout=False)
    sim = Simulation(cfg, Path("/tmp") / f"sg34-{seed}-{arm}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(0.0)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    founder_ids = np.asarray(sim.entities.entity_id[initial], dtype=np.uint64)
    focal_ids = _rare_focal_entities(founder_ids, int(seed), int(placement_index))
    sg32_focal_ids = _focal_entities(founder_ids, int(seed))
    if not focal_ids.issubset(sg32_focal_ids):
        raise RuntimeError("SG-34 rare focal founder must be nested inside frozen SG-32 focal assignment")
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
                if not bool(storage.node_expressed[child_row, VALUE_CONTEXT_NODE]): value_inheritance_mismatch += 1
                if not bool(storage.node_expressed[child_row, VALUE_FACT_NODE]): value_inheritance_mismatch += 1
                if not bool(storage.edge_expressed[child_row, VALUE_CONTEXT_EDGE]): value_inheritance_mismatch += 1
                if not bool(storage.edge_expressed[child_row, VALUE_FACT_EDGE]): value_inheritance_mismatch += 1
                if not np.isclose(float(storage.edge_forward_gate[child_row, VALUE_CONTEXT_EDGE]), context_gate, atol=EPS): value_inheritance_mismatch += 1
                if not np.isclose(float(storage.edge_forward_gate[child_row, VALUE_FACT_EDGE]), fact_gate, atol=EPS): value_inheritance_mismatch += 1
            else:
                if bool(storage.node_expressed[child_row, VALUE_CONTEXT_NODE]): value_inheritance_mismatch += 1
                if bool(storage.node_expressed[child_row, VALUE_FACT_NODE]): value_inheritance_mismatch += 1
                if bool(storage.edge_expressed[child_row, VALUE_CONTEXT_EDGE]): value_inheritance_mismatch += 1
                if bool(storage.edge_expressed[child_row, VALUE_FACT_EDGE]): value_inheritance_mismatch += 1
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
    payload = {
        "schema": ARM_SCHEMA,
        "study_schema": STUDY_SCHEMA,
        "seed": int(seed),
        "arm": arm,
        "candidate": "neutral" if modulation_cut else candidate,
        "scaffold_candidate": candidate,
        "modulation_cut": bool(modulation_cut),
        "parameters": asdict(p),
        "rare_focal_count": RARE_FOCAL_COUNT,
        "placement_index": int(placement_index),
        "founders": {"focal": RARE_FOCAL_COUNT, "resident": int(p.founders - RARE_FOCAL_COUNT)},
        "focal_founder_entity_ids": sorted(focal_ids),
        "sg32_nested_focal_founder_entity_ids": sorted(sg32_focal_ids),
        "rare_focal_is_subset_of_sg32_focal_set": bool(focal_ids.issubset(sg32_focal_ids)),
        "candidate_contract": {
            "context_edge_gate": float(context_gate),
            "fact_edge_gate": float(fact_gate),
            "intact_modulation_gate": float(candidate_modulation_gate),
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
            births["focal"] + RARE_FOCAL_COUNT,
            births["resident"] + (p.founders - RARE_FOCAL_COUNT),
        ),
        "correct_sign_used": False,
        "correct_action_used": False,
        "observer_output_enters_subject_path": False,
        "fitness_selector_used": False,
        "shared_runtime_changed": False,
    }
    payload["structural_health"] = _structural_health(payload)
    return payload


def _paired(seed: int, arm_dir: str | Path) -> dict[str, Any]:
    root = Path(arm_dir)
    arms = {arm: json.loads((root / f"seed_{seed}__{arm}.json").read_text(encoding="utf-8")) for arm in ARMS}
    if not all(_structural_health(payload) for payload in arms.values()):
        raise ValueError(f"SG-34 structural health failed for seed {seed}")
    neutral = arms["neutral-rare-sham"]
    def score(name: str, field: str) -> float:
        return float(arms[name][field] - neutral[field])
    return {
        "seed": int(seed),
        "structural_health": True,
        "rare_focal_founder_entity_id": int(neutral["focal_founder_entity_ids"][0]),
        "rare_focal_nested_in_sg32": bool(all(arms[a]["rare_focal_is_subset_of_sg32_focal_set"] for a in ARMS)),
        "static_positive": {
            "birth_effect_vs_neutral": score("static-positive-rare", "birth_log_focal_resident_expansion"),
            "final_effect_vs_neutral": score("static-positive-rare", "final_log_focal_resident_expansion"),
        },
        "static_negative": {
            "birth_effect_vs_neutral": score("static-negative-rare", "birth_log_focal_resident_expansion"),
            "final_effect_vs_neutral": score("static-negative-rare", "final_log_focal_resident_expansion"),
        },
        "positive_vs_negative": {
            "birth_effect": float(arms["static-positive-rare"]["birth_log_focal_resident_expansion"] - arms["static-negative-rare"]["birth_log_focal_resident_expansion"]),
            "final_effect": float(arms["static-positive-rare"]["final_log_focal_resident_expansion"] - arms["static-negative-rare"]["final_log_focal_resident_expansion"]),
        },
        "raw": {arm: {"births": arms[arm]["births"], "final_alive": arms[arm]["final_alive"]} for arm in ARMS},
    }


def assemble_development(*, arm_dir: str | Path, output: str | Path) -> dict[str, Any]:
    sources = [_paired(seed, arm_dir) for seed in DEVELOPMENT_SEEDS]
    payload = {
        "schema": DEVELOPMENT_SCHEMA,
        "formal": False,
        "seeds": list(DEVELOPMENT_SEEDS),
        "rare_focal_count": RARE_FOCAL_COUNT,
        "sources": sources,
        "all_structural_health": bool(all(s["structural_health"] for s in sources)),
        "all_rare_focal_nested_in_sg32": bool(all(s["rare_focal_nested_in_sg32"] for s in sources)),
        "interpretation_boundary": "development only; static +/- are diagnostics chosen from frozen SG-33 proximal ordering, not designer-declared correct values",
    }
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def assemble_placement_development(*, arm_dir: str | Path, output: str | Path) -> dict[str, Any]:
    root = Path(arm_dir)
    sources: list[dict[str, Any]] = []
    for seed in DEVELOPMENT_SEEDS:
        placements: list[dict[str, Any]] = []
        expected_sg32: set[int] | None = None
        observed: set[int] = set()
        for placement_index in RARE_PLACEMENTS:
            path = root / f"seed_{seed}__placement_{placement_index}__neutral-rare-sham.json"
            arm = json.loads(path.read_text(encoding="utf-8"))
            if int(arm.get("seed", -1)) != int(seed) or arm.get("arm") != "neutral-rare-sham":
                raise ValueError("SG-34 placement development arm identity mismatch")
            if int(arm.get("placement_index", -1)) != int(placement_index):
                raise ValueError("SG-34 placement index mismatch")
            if not _structural_health(arm):
                raise ValueError("SG-34 placement structural health failed")
            focal = int(arm["focal_founder_entity_ids"][0])
            observed.add(focal)
            current_expected = {int(v) for v in arm["sg32_nested_focal_founder_entity_ids"]}
            expected_sg32 = current_expected if expected_sg32 is None else expected_sg32
            if current_expected != expected_sg32:
                raise ValueError("SG-34 frozen SG-32 focal set changed across placements")
            placements.append({
                "placement_index": int(placement_index),
                "focal_founder_entity_id": focal,
                "focal_births": int(arm["births"]["focal"]),
                "focal_final_alive": int(arm["final_alive"]["focal"]),
                "reproduction_attempts": int(arm["attempts"]["reproduction"]["focal"]),
                "reproduction_successes": int(arm["successes"]["reproduction"]["focal"]),
            })
        assert expected_sg32 is not None
        sources.append({
            "seed": int(seed),
            "placements": placements,
            "unique_rare_founder_count": len(observed),
            "rare_founder_union_equals_sg32_focal_set": bool(observed == expected_sg32),
            "exposed_placement_count": int(sum(item["focal_births"] > 0 for item in placements)),
            "total_focal_births": int(sum(item["focal_births"] for item in placements)),
            "total_reproduction_attempts": int(sum(item["reproduction_attempts"] for item in placements)),
        })
    payload = {
        "schema": "se-subject-vm-rare-value-invasion-frequency-sg34-placement-development-v1",
        "formal": False,
        "rare_frequency_per_world": "1/48",
        "placement_count_per_source": len(RARE_PLACEMENTS),
        "sources": sources,
        "all_founder_unions_exact": bool(all(source["rare_founder_union_equals_sg32_focal_set"] for source in sources)),
        "interpretation_boundary": "neutral exposure development only; no selection effect is assessed",
    }
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def _sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_formal_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).resolve()
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-34 formal target schema mismatch")
    if target.get("experiment_source_sha256") != _sha256_file(Path(__file__).resolve()):
        raise ValueError("SG-34 target experiment source identity mismatch")
    for path_key, sha_key in (
        ("config_path", "config_sha256"),
        ("sg32_formal_report_path", "sg32_formal_report_sha256"),
        ("sg33_audit_path", "sg33_audit_sha256"),
        ("placement_development_report_path", "placement_development_report_sha256"),
    ):
        if target.get(sha_key) != _sha256_file(Path(target[path_key]).resolve()):
            raise ValueError(f"SG-34 target {path_key} identity mismatch")
    if tuple(int(v) for v in target.get("placements", ())) != RARE_PLACEMENTS:
        raise ValueError("SG-34 formal placements mismatch")
    if tuple(target.get("formal_arms", ())) != ARMS:
        raise ValueError("SG-34 formal arms mismatch")
    return target


def _mean(values: list[float]) -> float:
    return float(np.mean(np.asarray(values, dtype=np.float64))) if values else 0.0


def _gate(values: list[float], *, minimum_directional_sources: int, minimum_mean_log_effect: float) -> dict[str, Any]:
    directional = int(sum(float(v) > 0.0 for v in values))
    mean = _mean(values)
    return {
        "effects": [float(v) for v in values],
        "positive_source_count": directional,
        "mean_log_effect": mean,
        "passed": bool(directional >= int(minimum_directional_sources) and mean >= float(minimum_mean_log_effect)),
    }


def _formal_source(*, seed: int, arm_dir: str | Path, standing_source: dict[str, Any]) -> dict[str, Any]:
    root = Path(arm_dir)
    placements: list[dict[str, Any]] = []
    unions: dict[str, set[int]] = {arm: set() for arm in ARMS}
    structural = True
    for placement_index in RARE_PLACEMENTS:
        payloads: dict[str, dict[str, Any]] = {}
        for arm in ARMS:
            path = root / f"seed_{seed}__placement_{placement_index}__{arm}.json"
            payload = json.loads(path.read_text(encoding="utf-8"))
            if int(payload.get("seed", -1)) != int(seed) or payload.get("arm") != arm:
                raise ValueError("SG-34 formal arm identity mismatch")
            if int(payload.get("placement_index", -1)) != int(placement_index):
                raise ValueError("SG-34 formal placement identity mismatch")
            structural &= bool(_structural_health(payload))
            unions[arm].update(int(v) for v in payload["focal_founder_entity_ids"])
            payloads[arm] = payload
        neutral = payloads["neutral-rare-sham"]
        positive = payloads["static-positive-rare"]
        negative = payloads["static-negative-rare"]
        placements.append({
            "placement_index": int(placement_index),
            "focal_founder_entity_id": int(neutral["focal_founder_entity_ids"][0]),
            "neutral_focal_births": int(neutral["births"]["focal"]),
            "positive_birth_effect": float(positive["birth_log_focal_resident_expansion"] - neutral["birth_log_focal_resident_expansion"]),
            "negative_birth_effect": float(negative["birth_log_focal_resident_expansion"] - neutral["birth_log_focal_resident_expansion"]),
            "positive_final_effect": float(positive["final_log_focal_resident_expansion"] - neutral["final_log_focal_resident_expansion"]),
            "negative_final_effect": float(negative["final_log_focal_resident_expansion"] - neutral["final_log_focal_resident_expansion"]),
        })
    expected = {int(v) for v in next(iter(
        json.loads((root / f"seed_{seed}__placement_0__{arm}.json").read_text(encoding="utf-8"))["sg32_nested_focal_founder_entity_ids"]
        for arm in ARMS
    ))}
    union_exact = bool(all(unions[arm] == expected for arm in ARMS))
    rare_birth_positive = _mean([p["positive_birth_effect"] for p in placements])
    rare_birth_negative = _mean([p["negative_birth_effect"] for p in placements])
    rare_final_positive = _mean([p["positive_final_effect"] for p in placements])
    rare_final_negative = _mean([p["negative_final_effect"] for p in placements])
    standing_positive = standing_source["candidates"]["static-positive"]
    standing_birth_positive = float(standing_positive["birth_score_vs_neutral"])
    standing_final_positive = float(standing_positive["lineage_score_vs_neutral"])
    rare_conversion = float(rare_final_positive - rare_birth_positive)
    standing_conversion = float(standing_final_positive - standing_birth_positive)
    return {
        "seed": int(seed),
        "structural_health": bool(structural),
        "founder_union_equals_sg32_focal_set": union_exact,
        "neutral_exposed_placement_count": int(sum(p["neutral_focal_births"] > 0 for p in placements)),
        "neutral_total_focal_births": int(sum(p["neutral_focal_births"] for p in placements)),
        "rare_aggregate": {
            "positive_birth_effect": rare_birth_positive,
            "negative_birth_effect": rare_birth_negative,
            "positive_vs_negative_birth_effect": float(rare_birth_positive - rare_birth_negative),
            "positive_final_effect": rare_final_positive,
            "negative_final_effect": rare_final_negative,
            "positive_vs_negative_final_effect": float(rare_final_positive - rare_final_negative),
            "positive_post_birth_conversion": rare_conversion,
        },
        "standing_sg32": {
            "positive_birth_effect": standing_birth_positive,
            "positive_final_effect": standing_final_positive,
            "positive_post_birth_conversion": standing_conversion,
        },
        "frequency_comparison": {
            "positive_birth_frequency_gain": float(rare_birth_positive - standing_birth_positive),
            "positive_final_frequency_gain": float(rare_final_positive - standing_final_positive),
            "positive_post_birth_conversion_frequency_gain": float(rare_conversion - standing_conversion),
        },
        "placements": placements,
    }


def assemble_formal(*, target_path: str | Path, arm_dir: str | Path, report_output: str | Path, assessment_output: str | Path) -> dict[str, Any]:
    target = _load_formal_target(target_path)
    standing = json.loads(Path(target["sg32_formal_report_path"]).read_text(encoding="utf-8"))
    standing_by_seed = {int(source["seed"]): source for source in standing["sources"]}
    seeds = tuple(int(v) for v in target["formal_seeds"])
    if set(seeds) != set(standing_by_seed):
        raise ValueError("SG-34 formal seeds must exactly match frozen SG-32 formal seeds")
    sources = [_formal_source(seed=seed, arm_dir=arm_dir, standing_source=standing_by_seed[seed]) for seed in seeds]
    q = dict(target["qualification"])
    structural_count = int(sum(source["structural_health"] and source["founder_union_equals_sg32_focal_set"] for source in sources))
    exposure_count = int(sum(source["neutral_exposed_placement_count"] >= int(q["minimum_exposed_placements_per_source"]) for source in sources))
    min_dir = int(q["minimum_directional_sources"])
    min_mean = float(q["minimum_mean_log_effect"])

    birth_pos = [float(s["rare_aggregate"]["positive_birth_effect"]) for s in sources]
    birth_neutral_vs_neg = [float(-s["rare_aggregate"]["negative_birth_effect"]) for s in sources]
    birth_pos_vs_neg = [float(s["rare_aggregate"]["positive_vs_negative_birth_effect"]) for s in sources]
    final_pos = [float(s["rare_aggregate"]["positive_final_effect"]) for s in sources]
    final_neutral_vs_neg = [float(-s["rare_aggregate"]["negative_final_effect"]) for s in sources]
    final_pos_vs_neg = [float(s["rare_aggregate"]["positive_vs_negative_final_effect"]) for s in sources]
    final_freq_gain = [float(s["frequency_comparison"]["positive_final_frequency_gain"]) for s in sources]
    conversion_freq_gain = [float(s["frequency_comparison"]["positive_post_birth_conversion_frequency_gain"]) for s in sources]

    birth_gates = {
        "positive_vs_neutral": _gate(birth_pos, minimum_directional_sources=min_dir, minimum_mean_log_effect=min_mean),
        "neutral_vs_negative": _gate(birth_neutral_vs_neg, minimum_directional_sources=min_dir, minimum_mean_log_effect=min_mean),
        "positive_vs_negative": _gate(birth_pos_vs_neg, minimum_directional_sources=min_dir, minimum_mean_log_effect=min_mean),
    }
    final_gates = {
        "positive_vs_neutral": _gate(final_pos, minimum_directional_sources=min_dir, minimum_mean_log_effect=min_mean),
        "neutral_vs_negative": _gate(final_neutral_vs_neg, minimum_directional_sources=min_dir, minimum_mean_log_effect=min_mean),
        "positive_vs_negative": _gate(final_pos_vs_neg, minimum_directional_sources=min_dir, minimum_mean_log_effect=min_mean),
    }
    frequency_gates = {
        "positive_final_rare_minus_standing": _gate(final_freq_gain, minimum_directional_sources=min_dir, minimum_mean_log_effect=min_mean),
        "positive_post_birth_conversion_rare_minus_standing": _gate(conversion_freq_gain, minimum_directional_sources=min_dir, minimum_mean_log_effect=min_mean),
    }
    exposure_ok = bool(exposure_count >= int(q["required_exposure_sources"]))
    structural_ok = bool(structural_count >= int(q["required_structural_sources"]))
    birth_ordering = bool(all(item["passed"] for item in birth_gates.values()) and structural_ok and exposure_ok)
    final_ordering = bool(all(item["passed"] for item in final_gates.values()) and structural_ok and exposure_ok)
    frequency_conversion = bool(
        final_ordering
        and all(item["passed"] for item in frequency_gates.values())
    )
    if frequency_conversion:
        status = "QUALIFIED-RARE-INVASION-LINEAGE-GRADIENT-WITH-NEGATIVE-FREQUENCY-DEPENDENT-CONVERSION"
    elif final_ordering:
        status = "QUALIFIED-RARE-INVASION-LINEAGE-GRADIENT"
    elif birth_ordering:
        status = "NOT-QUALIFIED-RARE-LINEAGE-CONVERSION-DESPITE-PROXIMAL-ORDERING"
    else:
        status = "NOT-QUALIFIED-RARE-INVASION-SELECTION-IDENTIFIABILITY"
    report = {
        "schema": FORMAL_REPORT_SCHEMA,
        "formal": True,
        "target": target,
        "sources": sources,
        "shared_runtime_changed": False,
        "correct_sign_used": False,
        "correct_action_used": False,
        "fitness_selector_used": False,
        "evolved_context_value_qualified": False,
    }
    assessment = {
        "schema": FORMAL_ASSESSMENT_SCHEMA,
        "formal": True,
        "status": status,
        "source_count": len(sources),
        "structural_health_count": structural_count,
        "exposure_qualified_source_count": exposure_count,
        "birth_ordering_gates": birth_gates,
        "final_lineage_ordering_gates": final_gates,
        "frequency_conversion_gates": frequency_gates,
        "rare_birth_ordering_qualified": birth_ordering,
        "rare_lineage_ordering_qualified": final_ordering,
        "negative_frequency_dependent_conversion_qualified": frequency_conversion,
        "qualification": q,
        "evolved_context_value_qualified": False,
        "correct_sign_used": False,
        "correct_action_used": False,
        "fitness_selector_used": False,
        "claim_scope": "rare static-sign conversion/frequency component only; diagnostic phenotype ordering comes from frozen SG-33 proximal evidence and is not a designer value target",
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
    one.add_argument("--arm", choices=ARMS, required=True)
    one.add_argument("--placement-index", type=int, default=0)
    one.add_argument("--output", required=True)
    ass = sub.add_parser("assemble-development")
    ass.add_argument("--arm-dir", required=True)
    ass.add_argument("--output", required=True)
    place = sub.add_parser("assemble-placement-development")
    place.add_argument("--arm-dir", required=True)
    place.add_argument("--output", required=True)
    formal_ass = sub.add_parser("assemble-formal")
    formal_ass.add_argument("--target", required=True)
    formal_ass.add_argument("--arm-dir", required=True)
    formal_ass.add_argument("--report-output", required=True)
    formal_ass.add_argument("--assessment-output", required=True)
    args = parser.parse_args()
    if args.cmd == "run-arm":
        payload = _run_arm(seed=int(args.seed), arm=str(args.arm), placement_index=int(args.placement_index))
        path = Path(args.output); path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)
        print(json.dumps({"seed": int(args.seed), "arm": str(args.arm), "placement_index": int(args.placement_index), "output": str(path)}, ensure_ascii=False))
    elif args.cmd == "assemble-development":
        print(json.dumps(assemble_development(arm_dir=args.arm_dir, output=args.output), ensure_ascii=False, indent=2))
    elif args.cmd == "assemble-placement-development":
        print(json.dumps(assemble_placement_development(arm_dir=args.arm_dir, output=args.output), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(assemble_formal(target_path=args.target, arm_dir=args.arm_dir, report_output=args.report_output, assessment_output=args.assessment_output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
