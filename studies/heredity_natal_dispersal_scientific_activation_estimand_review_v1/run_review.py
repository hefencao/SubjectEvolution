from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.cfg import load_config

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
SCHEMA = "subjectevolution-inherited-natal-dispersal-scientific-activation-estimand-review-v1"
CLASSIFICATION = (
    "ONE_CELL_NEUTRAL_LOCOMOTION_COST_CALIBRATION_SUPPORTED_"
    "SAME_ENABLED_CONFIG_EXPRESSION_CUT_PREFLIGHT_REQUIRED_NO_SCIENCE_EXECUTION_YET"
)
NEXT = "PREFLIGHT_INHERITED_NATAL_DISPERSAL_EXPRESSION_CUT_COMMON_PREHISTORY"
V0508 = PROJECT / "studies/heredity_joint_reproduction_structural_local_mixing_autocorrelation_v1/report.json"
V0511 = PROJECT / "docs/迭代/v0.511_inherited_energy_costed_natal_dispersal_shared_runtime工程实现.md"
SOURCE_PATHS = (
    "configs/mvp_small.json",
    "src/se/cfg.py",
    "src/se/policy.py",
    "src/se/runtime/natal_dispersal.py",
    "src/se/runtime/state.py",
    "src/se/runtime/reproduction.py",
    "src/se/runtime/reproduction_transaction.py",
    "src/se/runtime/sim.py",
    "src/se/evolution/recombination.py",
    "src/se/checkpointing.py",
    "docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md",
    "docs/迭代/v0.508_joint_reproduction_structural_class_local_mixing_autocorrelation_source-first审查.md",
    "docs/迭代/v0.510_inherited_energy_costed_natal_dispersal_mechanical_preflight.md",
    "docs/迭代/v0.511_inherited_energy_costed_natal_dispersal_shared_runtime工程实现.md",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _source_contract() -> list[dict[str, str]]:
    texts = {p: (PROJECT / p).read_text() for p in SOURCE_PATHS}
    markers = {
        "src/se/runtime/natal_dispersal.py": (
            "NATAL_DISPERSAL_RANDOM_PHASE = 72",
            "fraction = 0.5 * (np.clip(values, -1.0, 1.0) + 1.0)",
            "debit = np.minimum(realized * energy_per_distance, energy)",
        ),
        "src/se/runtime/state.py": (
            "transmitted_allele=inherited_genotype[:, natal_dispersal_gene]",
            "mut_ctx = RandomContext(self.cfg.run.seed, tick, phase=71, stream=Stream.MUTATION)",
        ),
        "src/se/runtime/sim.py": (
            "0.35 + 0.10 * np.clip(ent.genotype[movers, 5], -1.0, 1.0)",
            "cfg.entities.movement_cost",
        ),
        "src/se/runtime/reproduction.py": (
            "float(cfg.entities.reproduction_cost) * 0.45",
            "return investment",
        ),
        "src/se/policy.py": (
            "def natal_dispersal_gene_index",
            "return base + (1 if cls.natal_dispersal_enabled(cfg) else 0)",
        ),
    }
    for path, needles in markers.items():
        missing = [needle for needle in needles if needle not in texts[path]]
        if missing:
            raise ValueError(f"source contract drift {path}: {missing}")
    return [{"path": p, "sha256": sha(PROJECT / p)} for p in SOURCE_PATHS]


def build() -> dict[str, Any]:
    cfg = load_config(PROJECT / "configs/mvp_small.json")
    if cfg.entities.natal_dispersal_schema != "disabled":
        raise ValueError("canonical baseline natal dispersal must remain disabled")
    if not cfg.world.periodic or (cfg.world.grid_x, cfg.world.grid_y) != (64, 64):
        raise ValueError("frozen heredity geometry owner drift")
    cell_width = float(cfg.world.width) / int(cfg.world.grid_x)
    cell_height = float(cfg.world.height) / int(cfg.world.grid_y)
    if cell_width != cell_height:
        raise ValueError("first activation review requires square frozen cells")

    neutral_speed = 0.35
    movement_cost = float(cfg.entities.movement_cost)
    locomotion_energy_per_distance = movement_cost / neutral_speed
    newborn_endowment = float(cfg.entities.reproduction_cost) * 0.45
    first_max_distance = cell_width
    max_debit = first_max_distance * locomotion_energy_per_distance
    neutral_allele_distance = 0.5 * first_max_distance
    neutral_allele_debit = neutral_allele_distance * locomotion_energy_per_distance

    v0508 = json.loads(V0508.read_text())
    summary = v0508["summary"]
    unsigned = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "execution_boundary": {
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "fresh_seed_reads": 0,
            "formal_source_reruns": 0,
            "shared_runtime_changes": 0,
            "parameter_changes": 0,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "engineering_identity": {
            "engineering_version": "0.278.0",
            "engineering_doc": str(V0511.relative_to(PROJECT)),
            "engineering_doc_sha256": sha(V0511),
            "enabled_schema": "inherited-energy-costed-isotropic-natal-dispersal-v1",
            "canonical_default_schema": "disabled",
        },
        "physical_calibration": {
            "world_width": float(cfg.world.width),
            "world_height": float(cfg.world.height),
            "grid_x": int(cfg.world.grid_x),
            "grid_y": int(cfg.world.grid_y),
            "cell_width_world_units": cell_width,
            "historical_newborn_jitter_sigma_world_units": 0.35,
            "ordinary_movement_cost_per_action": movement_cost,
            "ordinary_neutral_gene5_speed_world_units_per_action": neutral_speed,
            "ordinary_neutral_locomotion_energy_per_world_unit": locomotion_energy_per_distance,
            "legacy_newborn_endowment_energy": newborn_endowment,
            "first_activation_max_distance_world_units": first_max_distance,
            "first_activation_max_distance_cells": 1.0,
            "first_activation_energy_per_distance": locomotion_energy_per_distance,
            "max_distance_energy_debit": max_debit,
            "max_distance_debit_fraction_of_newborn_endowment": max_debit / newborn_endowment,
            "neutral_allele_expected_distance_world_units": neutral_allele_distance,
            "neutral_allele_expected_debit": neutral_allele_debit,
            "neutral_allele_debit_fraction_of_newborn_endowment": neutral_allele_debit / newborn_endowment,
            "mechanical_fixture_max_distance_used_as_science_parameter": False,
            "mechanical_fixture_energy_per_distance_used_as_science_parameter": False,
            "nearest_different_class_distance_used_to_choose_dose": False,
            "rationale": "Distance uses exactly one existing spatial cell as the smallest model-owned local-neighborhood envelope; cost density matches ordinary locomotion at neutral morphology gene5=0. Neither calibration reads heredity outcomes.",
        },
        "upstream_diagnostic_context": {
            "v0_508_report_sha256": sha(V0508),
            "acting_parent_nearest_different_class_cell_distance_median_observer_only": summary["acting_parent_nearest_different_class_cell_distance"]["median"],
            "descendant_descendant_same_class_fraction_observer_only": summary["descendant_descendant_same_class_fraction"],
            "acting_parent_age_median_observer_only": summary["acting_parent_age"]["median"],
            "distance_calibration_reads_these_outcomes": False,
        },
        "arm_design_comparison": [
            {
                "design": "canonical_disabled_vs_enabled_config",
                "decision": "REJECT_AS_FIRST_CAUSAL_ARM",
                "reason": "Enabled config changes genome width and founder standing tail allele; allele zero maps to half max distance, so activation begins with nonzero expression and cannot share exact enabled-genotype prehistory with a disabled-width control.",
            },
            {
                "design": "enabled_config_fixed_zero_or_low_tail_control",
                "decision": "REJECT",
                "reason": "Editing the hereditary tail allele changes the genetic treatment itself and its mutation/recombination trajectory rather than isolating physical expression.",
            },
            {
                "design": "same_enabled_config_expression_cut",
                "decision": "ADMIT_MECHANICAL_PREFLIGHT_ONLY",
                "reason": "Both arms retain identical enabled config, genome width, founder tail, mutation and recombination. A study-local identity settlement cut can suppress only physical natal displacement/debit during common prehistory/control while treatment later uses the production settlement owner.",
            },
        ],
        "prospective_causal_contract": {
            "common_config": "enabled natal-dispersal schema in all arms",
            "common_prehistory": "same enabled genotype/world with study-local natal settlement expression cut active",
            "prospective_anchor": "first tick with at least one accepted physical birth under common prehistory; source selection does not inspect tail magnitude, structural class, lineage, fitness or future outcome",
            "branch_boundary": "tick-start checkpoint immediately before prospective first accepted birth",
            "treatment": "release natal settlement expression for all subsequent newborns",
            "control": "continue expression cut for all subsequent newborns",
            "tail_genotype_mutation_recombination_same_both_arms": True,
            "production_parent_selection_reproduction_transaction_same_both_arms": True,
            "expression_cut_mechanically_qualified": False,
            "fresh_science_authorized": False,
        },
        "estimand_layers": {
            "expression_support": [
                "requested/affordable/realized natal displacement and newborn energy debit",
                "birth count reaching the enabled settlement owner",
            ],
            "spatial_mechanism": [
                "direct parent-child periodic distance by child age",
                "same-structural-class local edge excess over label-frequency expectation",
                "nearest different-class distance and fraction with different-class alive neighbor within one-cell locality",
                "different-class access among reproduction-eligible/accepted actors as observer-only downstream access",
            ],
            "ecological_cost": [
                "newborn survival by fixed age windows",
                "alive/death counts and mean energy",
                "harvest/resource-access totals",
                "partner/social contact diagnostics where already observable",
                "reproduction eligibility/accepted births and physical child throughput",
            ],
            "heredity_consequence_secondary_only": [
                "two-parent event exposure",
                "ancestry-weighted descendant birth mass",
                "living descendant ancestry mass",
            ],
            "rule": "Spatial decorrelation is a mechanism endpoint, not a substitute for ecological or ancestry/fitness benefit; all layers must remain separately reported.",
        },
        "next_component": NEXT,
        "claim_boundary": "This zero-Simulation review derives a source-owned first activation calibration and selects a same-enabled-config expression-cut causal design for mechanical preflight only. It does not mechanically qualify the cut, freeze a fresh panel/seeds/horizon/gate, execute science, demonstrate ecological benefit, or qualify Selection/V7.",
        "source_contract": _source_contract(),
    }
    return {**unsigned, "review_canonical_sha256": canonical(unsigned)}


def main() -> None:
    result = build()
    out = STUDY / "review.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "classification": result["classification"],
        "review_canonical_sha256": result["review_canonical_sha256"],
        "review_file_sha256": sha(out),
        "next_component": result["next_component"],
        "simulation_runs": result["execution_boundary"]["simulation_runs"],
    }))

if __name__ == "__main__":
    main()
