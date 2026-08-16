"""SG-52E cross-common-garden identifiability for retained-plasticity value traits.

SG-52D found three beneficial result-blind structures in source 52202 but none
in source 52201.  That proves ordinary mutation can reach a beneficial
retained-plasticity structure somewhere, but it does not establish whether the
sign is a persistent hereditary-structure trait or a structure x hidden-schedule
realization interaction.

SG-52E generates no new candidate panel and performs no selection.  It reuses
the exact frozen SG-52D source structures and evaluates each one on the *other*
frozen evaluation schedule.  The diagonal SG-52D report is read-only evidence.
No trait enters policy, feedback, mutation, birth, death, or fitness.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

from . import catalytic_hidden_aperiodic_plasticity_candidate_space_sg52 as sg52d
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-52E"
RECORD_SCHEMA = "se-sg52e-hidden-aperiodic-retained-plasticity-cross-garden-record-v1"
DEVELOPMENT_SCHEMA = "se-sg52e-hidden-aperiodic-retained-plasticity-cross-garden-development-v1"
ROUTE_AUDIT_SCHEMA = "se-sg52e-hidden-aperiodic-retained-plasticity-cross-garden-route-audit-v1"
PARENT_AUTHORITY = "984d862c"
DIAGONAL_REPORT_RELATIVE = Path(
    "studies/d1z_catalytic_hidden_aperiodic_plasticity_candidate_space_sg52_v1/"
    "development_evidence/development_report.json"
)
DIAGONAL_REPORT_SHA256 = "e2f3e16d06af9071432fe7f51ade9655e668a316112df04b7d06b922da17d26a"
SOURCE_TO_DIAGONAL_EVALUATION = {52201: 52301, 52202: 52302}
SOURCE_TO_CROSS_EVALUATION = {52201: 52302, 52202: 52301}
VARIANT_COUNT = 8


@dataclass(frozen=True)
class Parameters:
    sources: tuple[tuple[int, int], ...] = ((52201, 52302), (52202, 52301))
    variant_count: int = VARIANT_COUNT
    cycles: int = 512
    population_scale: int = 1
    experience_density: int = 2

    def validate(self) -> None:
        if self.sources != ((52201, 52302), (52202, 52301)):
            raise ValueError("SG-52E cross-evaluation panel changed")
        if (self.variant_count, self.cycles, self.population_scale, self.experience_density) != (8, 512, 1, 2):
            raise ValueError("SG-52E frozen common-garden scale changed")
        if set(SOURCE_TO_DIAGONAL_EVALUATION) != {source for source, _ in self.sources}:
            raise ValueError("SG-52E source identity mismatch")


def route_audit() -> dict[str, Any]:
    return {
        "schema": ROUTE_AUDIT_SCHEMA,
        "status": "ROUTE-CROSS-COMMON-GARDEN-TRAIT-IDENTIFIABILITY",
        "question": "Is retained-plasticity benefit persistent to hereditary structure across independent hidden-aperiodic schedule realizations, or dominated by structure x schedule interaction?",
        "new_mutation_generated": False,
        "variant_filtering": False,
        "world_or_learner_tuning": False,
        "selection_or_fitness_tested": False,
        "diagonal_evidence_read_only": True,
        "cross_garden_uses_same_sg52d_subject_path": True,
        "common_garden_trait_is_fitness": False,
        "claim_boundary": "Diagnostic trait identifiability only. It does not qualify long-run selection or evolved value. Any later selection design must be based on the observed persistence/interaction structure rather than treating a single-garden positive sign as a hereditary value gene.",
    }


def _sha256_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_diagonal_report(project: Path) -> dict[str, Any]:
    path = project / DIAGONAL_REPORT_RELATIVE
    if not path.is_file():
        raise FileNotFoundError(path)
    actual = _sha256_bytes(path)
    if actual != DIAGONAL_REPORT_SHA256:
        raise RuntimeError(f"SG-52E frozen SG-52D report SHA mismatch: {actual}")
    report = json.loads(path.read_text())
    if report.get("schema") != sg52d.DEVELOPMENT_SCHEMA or int(report.get("record_count", -1)) != 16:
        raise RuntimeError("SG-52E frozen diagonal report identity mismatch")
    return report


def _diagonal_index(report: dict[str, Any]) -> dict[tuple[int, int], dict[str, Any]]:
    out: dict[tuple[int, int], dict[str, Any]] = {}
    for source in report["sources"]:
        source_seed = int(source["source_seed"])
        if int(source["evaluation_seed"]) != SOURCE_TO_DIAGONAL_EVALUATION[source_seed]:
            raise RuntimeError("SG-52E diagonal evaluation identity mismatch")
        for row in source["records"]:
            out[(source_seed, int(row["variant"]))] = dict(row)
    if len(out) != 16:
        raise RuntimeError("SG-52E diagonal report must expose 16 variant rows")
    return out


def run_record(
    *,
    source_seed: int,
    cross_evaluation_seed: int,
    variant_index: int,
    output_root: Path,
    project: Path,
    p: Parameters = Parameters(),
) -> dict[str, Any]:
    p.validate()
    pair = (int(source_seed), int(cross_evaluation_seed))
    if pair not in p.sources:
        raise ValueError("SG-52E source/cross-evaluation pair outside frozen panel")
    diagonal = _diagonal_index(load_diagonal_report(project))[(int(source_seed), int(variant_index))]
    raw = sg52d.run_record(
        source_seed=int(source_seed),
        evaluation_seed=int(cross_evaluation_seed),
        variant_index=int(variant_index),
        output_root=output_root,
        p=p,  # duck-typed: same fixed SG-52D common-garden scale, cross pairs only
    )
    if str(raw["structure_sha256"]) != str(diagonal["structure_sha256"]):
        raise RuntimeError("SG-52E cross garden regenerated a different hereditary structure")
    diagonal_healthy = bool(diagonal["mechanism_healthy"])
    cross_healthy = bool(raw["mechanism_healthy"])
    diagonal_contrast = diagonal["contrast"]
    cross_contrast = raw["retained_plasticity_context_adaptation_contrast"]
    comparable = bool(
        diagonal_healthy
        and cross_healthy
        and diagonal_contrast is not None
        and cross_contrast is not None
    )
    persistent_beneficial = bool(comparable and float(diagonal_contrast) > 0.0 and float(cross_contrast) > 0.0)
    persistent_harmful = bool(comparable and float(diagonal_contrast) < 0.0 and float(cross_contrast) < 0.0)
    sign_flip = bool(comparable and float(diagonal_contrast) * float(cross_contrast) < 0.0)
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-RECORD-NOT-FORMAL",
        "source_seed": int(source_seed),
        "variant": int(variant_index),
        "source_entity_id": int(raw["source_entity_id"]),
        "structure_sha256": str(raw["structure_sha256"]),
        "diagonal_evaluation_seed": int(SOURCE_TO_DIAGONAL_EVALUATION[int(source_seed)]),
        "cross_evaluation_seed": int(cross_evaluation_seed),
        "diagonal_mechanism_healthy": diagonal_healthy,
        "cross_mechanism_healthy": cross_healthy,
        "diagonal_contrast": diagonal_contrast,
        "cross_contrast": cross_contrast,
        "comparable_across_gardens": comparable,
        "persistent_beneficial": persistent_beneficial,
        "persistent_harmful": persistent_harmful,
        "sign_flip": sign_flip,
        "cross_raw_sg52d_record": raw,
        "observer_trait_fitness_consumer": False,
        "claim_boundary": route_audit()["claim_boundary"],
    }


def assemble_development(*, project: Path, record_dir: Path, output: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    diagonal_report = load_diagonal_report(project)
    diagonal = _diagonal_index(diagonal_report)
    records: list[dict[str, Any]] = []
    source_summaries: list[dict[str, Any]] = []
    for source_seed, cross_eval in p.sources:
        rows: list[dict[str, Any]] = []
        for variant in range(p.variant_count):
            path = record_dir / f"{source_seed}__v{variant}.json"
            if not path.is_file():
                raise FileNotFoundError(path)
            row = json.loads(path.read_text())
            if (int(row["source_seed"]), int(row["cross_evaluation_seed"]), int(row["variant"])) != (int(source_seed), int(cross_eval), int(variant)):
                raise RuntimeError("SG-52E record identity mismatch")
            if str(row["structure_sha256"]) != str(diagonal[(int(source_seed), variant)]["structure_sha256"]):
                raise RuntimeError("SG-52E structure SHA mismatch against frozen diagonal evidence")
            rows.append(row); records.append(row)
        comparable = [row for row in rows if bool(row["comparable_across_gardens"])]
        source_summaries.append({
            "source_seed": int(source_seed),
            "diagonal_evaluation_seed": int(SOURCE_TO_DIAGONAL_EVALUATION[int(source_seed)]),
            "cross_evaluation_seed": int(cross_eval),
            "variant_count": len(rows),
            "unique_structure_count": len({str(row["structure_sha256"]) for row in rows}),
            "comparable_count": len(comparable),
            "persistent_beneficial_count": sum(bool(row["persistent_beneficial"]) for row in rows),
            "persistent_harmful_count": sum(bool(row["persistent_harmful"]) for row in rows),
            "sign_flip_count": sum(bool(row["sign_flip"]) for row in rows),
            "diagonal_beneficial_count": sum(bool(diagonal[(int(source_seed), int(row["variant"]))]["beneficial_retained_plasticity"]) for row in rows),
            "cross_beneficial_count": sum(bool(row["cross_raw_sg52d_record"]["beneficial_retained_plasticity"]) for row in rows),
            "records": [{
                "variant": int(row["variant"]),
                "structure_sha256": str(row["structure_sha256"]),
                "diagonal_healthy": bool(row["diagonal_mechanism_healthy"]),
                "cross_healthy": bool(row["cross_mechanism_healthy"]),
                "diagonal_contrast": row["diagonal_contrast"],
                "cross_contrast": row["cross_contrast"],
                "persistent_beneficial": bool(row["persistent_beneficial"]),
                "persistent_harmful": bool(row["persistent_harmful"]),
                "sign_flip": bool(row["sign_flip"]),
            } for row in rows],
        })
    persistent_beneficial_total = sum(int(s["persistent_beneficial_count"]) for s in source_summaries)
    sign_flip_total = sum(int(s["sign_flip_count"]) for s in source_summaries)
    comparable_total = sum(int(s["comparable_count"]) for s in source_summaries)
    report = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-CROSS-COMMON-GARDEN-TRAIT-DIAGNOSTIC-COMPLETE",
        "formal_evidence": False,
        "parameters": asdict(p),
        "route_audit": route_audit(),
        "frozen_diagonal_report_sha256": DIAGONAL_REPORT_SHA256,
        "record_count": len(records),
        "source_count": len(source_summaries),
        "comparable_structure_count": comparable_total,
        "persistent_beneficial_structure_count": persistent_beneficial_total,
        "sign_flip_structure_count": sign_flip_total,
        "sources": source_summaries,
        "diagnostic_only": True,
        "selection_authorized_by_this_report": False,
        "record_digest": _canonical_sha256({f"{r['source_seed']}__v{r['variant']}": r for r in sorted(records, key=lambda x:(int(x['source_seed']),int(x['variant'])))}),
        "claim_boundary": route_audit()["claim_boundary"],
    }
    report["canonical_sha256"] = _canonical_sha256(report)
    _write_json(output, report)
    return report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    rr = sub.add_parser("run-record")
    rr.add_argument("--project", type=Path, required=True)
    rr.add_argument("--source-seed", type=int, required=True)
    rr.add_argument("--cross-evaluation-seed", type=int, required=True)
    rr.add_argument("--variant", type=int, required=True)
    rr.add_argument("--output", type=Path, required=True)
    rr.add_argument("--runtime-root", type=Path, required=True)
    aa = sub.add_parser("assemble-development")
    aa.add_argument("--project", type=Path, required=True)
    aa.add_argument("--record-dir", type=Path, required=True)
    aa.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    p=Parameters(); p.validate()
    if args.cmd == "run-record":
        record=run_record(source_seed=int(args.source_seed),cross_evaluation_seed=int(args.cross_evaluation_seed),variant_index=int(args.variant),output_root=args.runtime_root.resolve(),project=args.project.resolve(),p=p)
        _write_json(args.output.resolve(),record)
        print(json.dumps({"source_seed":record["source_seed"],"variant":record["variant"],"cross_healthy":record["cross_mechanism_healthy"]},sort_keys=True))
    else:
        report=assemble_development(project=args.project.resolve(),record_dir=args.record_dir.resolve(),output=args.output.resolve(),p=p)
        print(json.dumps({"status":report["status"],"persistent_beneficial":report["persistent_beneficial_structure_count"],"sign_flips":report["sign_flip_structure_count"]},sort_keys=True,indent=2))


if __name__ == "__main__":
    main()
