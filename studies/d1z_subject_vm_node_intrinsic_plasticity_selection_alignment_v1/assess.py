"""Raw-only frozen assessor for v0.405 intrinsic plasticity-selection alignment."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY))

from contract import (  # noqa: E402
    ASSESSMENT_SCHEMA,
    PANEL_ECOLOGY,
    RECORD_SCHEMA,
    STANDING_SEEDS,
    STUDY_ID,
    TARGET,
    Parameters,
    canonical_sha256,
    file_sha256,
    record_filename,
    record_identities,
    verify_target,
)

STRUCTURE_ARMS = ("matched-preintrinsic-template", "intrinsic-period-bias")


def _average_ranks(values: np.ndarray) -> np.ndarray:
    values = np.asarray(values, dtype=np.float64)
    order = np.argsort(values, kind="stable")
    ranks = np.empty(values.size, dtype=np.float64)
    start = 0
    while start < order.size:
        end = start + 1
        while end < order.size and values[order[end]] == values[order[start]]:
            end += 1
        # 1-based average rank for the tied block.
        rank = ((start + 1) + end) / 2.0
        ranks[order[start:end]] = rank
        start = end
    return ranks


def _spearman(a: np.ndarray, b: np.ndarray) -> float | None:
    ra = _average_ranks(np.asarray(a, dtype=np.float64))
    rb = _average_ranks(np.asarray(b, dtype=np.float64))
    da = ra - float(np.mean(ra))
    db = rb - float(np.mean(rb))
    denom = float(np.sqrt(np.sum(da * da) * np.sum(db * db)))
    if denom == 0.0:
        return None
    return float(np.sum(da * db) / denom)


def null_permutation(*, standing_seed: int, permutation_index: int, count: int) -> tuple[int, ...]:
    labels = list(range(int(count)))
    labels.sort(
        key=lambda label: hashlib.sha256(
            (
                f"{STUDY_ID}|repeatability-null|{int(standing_seed)}|"
                f"{int(permutation_index)}|{int(label)}"
            ).encode()
        ).digest()
    )
    return tuple(labels)


def _permutation_p(
    first: np.ndarray,
    second: np.ndarray,
    *,
    standing_seed: int,
    permutation_count: int,
) -> dict[str, Any]:
    observed = _spearman(first, second)
    if observed is None:
        return {
            "spearman_rho": None,
            "permutation_p": 1.0,
            "exceedance_count": int(permutation_count),
            "permutation_count": int(permutation_count),
        }
    exceed = 0
    for index in range(int(permutation_count)):
        order = np.asarray(
            null_permutation(
                standing_seed=int(standing_seed),
                permutation_index=index,
                count=int(second.size),
            ),
            dtype=np.int32,
        )
        rho = _spearman(first, second[order])
        if rho is not None and float(rho) >= float(observed):
            exceed += 1
    p_value = float((1 + exceed) / (1 + int(permutation_count)))
    return {
        "spearman_rho": float(observed),
        "permutation_p": p_value,
        "exceedance_count": int(exceed),
        "permutation_count": int(permutation_count),
    }


def _load_record(
    *,
    records_dir: Path,
    panel_index: int,
    ecology_seed: int,
    structure_arm: str,
    target_verification: dict[str, Any],
) -> dict[str, Any]:
    path = records_dir / record_filename(panel_index, ecology_seed, structure_arm)
    if not path.is_file():
        raise FileNotFoundError(f"missing alignment record: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    reported = str(data.get("record_sha256", ""))
    core = {k: v for k, v in data.items() if k != "record_sha256"}
    if canonical_sha256(core) != reported:
        raise ValueError(f"alignment record canonical drift: {path.name}")
    if data.get("schema") != RECORD_SCHEMA or data.get("study_id") != STUDY_ID:
        raise ValueError(f"alignment record schema drift: {path.name}")
    if (
        int(data.get("panel_index", -1)) != int(panel_index)
        or int(data.get("ecology_seed", -1)) != int(ecology_seed)
        or data.get("structure_arm") != structure_arm
    ):
        raise ValueError(f"alignment record identity drift: {path.name}")
    if data.get("target_canonical_sha256") != target_verification["canonical_sha256"]:
        raise ValueError(f"alignment record target canonical drift: {path.name}")
    if data.get("target_file_sha256") != target_verification["file_sha256"]:
        raise ValueError(f"alignment record target file drift: {path.name}")
    return data


def _pair_map(record: dict[str, Any]) -> dict[int, dict[str, Any]]:
    rows = record.get("pair_observations", [])
    result = {int(row["variant_label"]): row for row in rows}
    if set(result) != set(range(Parameters().pairs)):
        raise ValueError("alignment pair observation label coverage drift")
    return result


def _matched_pairing_exact(template: dict[str, Any], intrinsic: dict[str, Any]) -> bool:
    if template["standing_install"]["label_permutation"] != intrinsic["standing_install"]["label_permutation"]:
        return False
    ta = _pair_map(template)
    ia = _pair_map(intrinsic)
    keys = (
        "pair_index",
        "donor_entity_id",
        "mate_entity_id",
        "donor_cohort",
        "mate_cohort",
        "intact_lineage_subject_id",
        "write_cut_lineage_subject_id",
        "base_structure_sha256",
    )
    return all(all(ta[label][key] == ia[label][key] for key in keys) for label in range(Parameters().pairs))


def _effect_record(template: dict[str, Any], intrinsic: dict[str, Any]) -> dict[str, Any]:
    t = _pair_map(template)
    i = _pair_map(intrinsic)
    labels = list(range(Parameters().pairs))
    birth_effect = [
        int(i[label]["intact_minus_cut_cumulative_births"])
        - int(t[label]["intact_minus_cut_cumulative_births"])
        for label in labels
    ]
    alive_effect = [
        int(i[label]["intact_minus_cut_final_alive"])
        - int(t[label]["intact_minus_cut_final_alive"])
        for label in labels
    ]
    return {
        "labels": labels,
        "birth_effect_E": birth_effect,
        "final_alive_effect_E_descriptive": alive_effect,
        "nonzero_birth_effect_labels": int(sum(int(v) != 0 for v in birth_effect)),
        "distinct_birth_effect_values": int(len(set(int(v) for v in birth_effect))),
        "birth_effect_min": int(min(birth_effect)),
        "birth_effect_max": int(max(birth_effect)),
        "birth_effect_mean": float(np.mean(np.asarray(birth_effect, dtype=np.float64))),
    }


def assess(*, target: Path, output_root: Path) -> dict[str, Any]:
    verification = verify_target(target=target)
    p = Parameters(); p.validate()
    assessment_path = output_root / "assessment.json"
    manifest_path = output_root / "artifact_manifest.json"
    if assessment_path.exists() or manifest_path.exists():
        raise FileExistsError("alignment assessment is single-use")
    records_dir = output_root / "records"
    records: dict[tuple[int, int, str], dict[str, Any]] = {}
    for panel_index, ecology_seed, structure_arm in record_identities():
        records[(panel_index, ecology_seed, structure_arm)] = _load_record(
            records_dir=records_dir,
            panel_index=panel_index,
            ecology_seed=ecology_seed,
            structure_arm=structure_arm,
            target_verification=verification,
        )

    all_records_valid = all(bool(row.get("mechanically_valid")) for row in records.values())
    panel_rows: list[dict[str, Any]] = []
    pairing_exact_all = True
    independent_placement_all = True
    for panel_index, ecology_seeds in enumerate(PANEL_ECOLOGY):
        replicate_effects: list[dict[str, Any]] = []
        placements: list[tuple[int, ...]] = []
        for ecology_seed in ecology_seeds:
            template = records[(panel_index, int(ecology_seed), STRUCTURE_ARMS[0])]
            intrinsic = records[(panel_index, int(ecology_seed), STRUCTURE_ARMS[1])]
            matched = _matched_pairing_exact(template, intrinsic)
            pairing_exact_all = bool(pairing_exact_all and matched)
            placements.append(tuple(int(v) for v in template["standing_install"]["label_permutation"]))
            effect = _effect_record(template, intrinsic)
            effect.update(
                {
                    "ecology_seed": int(ecology_seed),
                    "intrinsic_template_initial_pairing_exact": bool(matched),
                    "template_record_sha256": str(template["record_sha256"]),
                    "intrinsic_record_sha256": str(intrinsic["record_sha256"]),
                    "support_gate": bool(
                        effect["nonzero_birth_effect_labels"] >= p.minimum_nonzero_effect_labels
                        and effect["distinct_birth_effect_values"] >= p.minimum_distinct_effect_values
                    ),
                }
            )
            replicate_effects.append(effect)
        placement_independent = placements[0] != placements[1]
        independent_placement_all = bool(independent_placement_all and placement_independent)
        first = np.asarray(replicate_effects[0]["birth_effect_E"], dtype=np.float64)
        second = np.asarray(replicate_effects[1]["birth_effect_E"], dtype=np.float64)
        repeatability = _permutation_p(
            first,
            second,
            standing_seed=int(STANDING_SEEDS[panel_index]),
            permutation_count=p.permutation_count,
        )
        panel_pass = bool(
            placement_independent
            and all(bool(row["support_gate"]) for row in replicate_effects)
            and repeatability["spearman_rho"] is not None
            and float(repeatability["spearman_rho"]) > 0.0
            and float(repeatability["permutation_p"]) <= p.permutation_p_max
        )
        panel_rows.append(
            {
                "panel_index": int(panel_index),
                "standing_seed": int(STANDING_SEEDS[panel_index]),
                "ecology_seeds": [int(v) for v in ecology_seeds],
                "independent_result_blind_placement": bool(placement_independent),
                "replicates": replicate_effects,
                "repeatability": repeatability,
                "panel_pass": panel_pass,
            }
        )

    hard_valid = bool(all_records_valid and pairing_exact_all and independent_placement_all)
    qualified = bool(hard_valid and all(bool(row["panel_pass"]) for row in panel_rows))
    if not hard_valid:
        status = "INVALID_FAIL_CLOSED"
    elif qualified:
        status = "QUALIFIED_INTRINSIC_PLASTICITY_ECOLOGICAL_ALIGNMENT_DISCRIMINATOR"
    else:
        status = "NOT_QUALIFIED_OR_INCONCLUSIVE"
    assessment = {
        "schema": ASSESSMENT_SCHEMA,
        "study_id": STUDY_ID,
        "target_canonical_sha256": verification["canonical_sha256"],
        "target_file_sha256": verification["file_sha256"],
        "variant_bank_file_sha256": verification["bank_file_sha256"],
        "record_count": len(records),
        "mechanically_valid_record_count": sum(bool(row.get("mechanically_valid")) for row in records.values()),
        "hard_valid": hard_valid,
        "intrinsic_template_pairing_exact_all_replicates": pairing_exact_all,
        "independent_result_blind_placement_all_panels": independent_placement_all,
        "panels": panel_rows,
        "qualified": qualified,
        "status": status,
        "selection_qualification": False,
        "V7_authorized": False,
        "integrated_B0_B4_qualification": False,
        "overall_positive_fitness_direction_claimed": False,
        "primary_metric": "cumulative births difference-of-differences E(label,replicate)",
        "secondary_final_alive_descriptive_only": True,
        "claim_boundary": (
            "This assessment can qualify only repeatable variant-specific interaction between frozen period/base-bias "
            "standing structure and retained lifetime Learning. It cannot qualify Selection, an overall positive "
            "fitness direction, integrated mediation, V7, RL/value semantics or parameter tuning."
        ),
    }
    assessment["assessment_sha256"] = canonical_sha256(assessment)
    assessment_path.write_text(
        json.dumps(assessment, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    files: dict[str, str] = {}
    for path in sorted(output_root.rglob("*.json")):
        if path == manifest_path:
            continue
        files[path.relative_to(output_root).as_posix()] = file_sha256(path)
    manifest = {
        "schema": "se-subject-vm-node-intrinsic-plasticity-selection-alignment-artifact-manifest-v1",
        "target_file_sha256": verification["file_sha256"],
        "assessment_sha256": assessment["assessment_sha256"],
        "files": files,
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=TARGET)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    out = assess(target=args.target, output_root=args.output_root)
    print(json.dumps({
        "status": out["status"],
        "qualified": out["qualified"],
        "assessment_sha256": out["assessment_sha256"],
        "selection_qualification": out["selection_qualification"],
        "V7_authorized": out["V7_authorized"],
    }, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
