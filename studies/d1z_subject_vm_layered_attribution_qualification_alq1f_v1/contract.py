from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import hashlib
import json
from typing import Any

from se.experiments import subject_vm_layered_attribution_qualification_lq1 as lq1
from se.experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "ATTR-LQ1F"
TARGET_SCHEMA = "se-subject-vm-attr-lq1f-target-v1"
RECORD_SCHEMA = "se-subject-vm-attr-lq1f-record-v1"
REPORT_SCHEMA = "se-subject-vm-attr-lq1f-formal-report-v1"
FORMAL_SEEDS = tuple(range(73801, 73809))
REQUIRED_SUPPORTED_SOURCES = 7
DEVELOPMENT_TARGET_SHA256 = "f5f067dcdc3ddbe76cd50b97abb1b25ac738922d0e0f71ce2143a9e40d7036c8"
DEVELOPMENT_REPORT_SHA256 = "8445a16c9812ca95243214a152e0b1ed11616c09d29e6effe43b15dbdf66479f"
DEVELOPMENT_INDEPENDENT_SHA256 = "f5b365c5595458531430d49edfe908b35b34f3664041387650bca8f7f4098620"

SOURCE_IDENTITY_PATHS = (
    "src/se/experiments/subject_vm_layered_attribution_qualification_lq1.py",
    "src/se/experiments/subject_vm_layered_attribution_action_mapping.py",
    "src/se/experiments/subject_vm_layered_attribution_qualification.py",
    "src/se/experiments/subject_vm_layered_attribution_identifiability.py",
    "src/se/experiments/subject_vm_layered_control_identifiability.py",
    "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/target.json",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/frozen/development_report.json",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/frozen/independent_assessment.json",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/contract.py",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/run_record.py",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/run_formal.py",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/independent_assessment.py",
    "studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/LOCAL_RUN_COMMANDS.md",
    "tests/test_subject_vm_attr_lq1f_formal_confirmation.py",
    "docs/results/ATTR_LQ1_ACTION_MAPPING_LAYERED_ATTRIBUTION_DEVELOPMENT.md",
    "docs/迭代/v0.194_ATTR_LQ1F_最终Action映射分层归因正式确认.md",
)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def target_payload() -> dict[str, Any]:
    p = lq1.Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "FORMAL",
        "formal_seeds": list(FORMAL_SEEDS),
        "excluded_prior_seeds": [*range(73501, 73503), *range(73601, 73609), *range(73701, 73709)],
        "parameters": asdict(p),
        "required_supported_sources": REQUIRED_SUPPORTED_SOURCES,
        "prior_development": {
            "target_sha256": DEVELOPMENT_TARGET_SHA256,
            "development_report_sha256": DEVELOPMENT_REPORT_SHA256,
            "independent_assessment_sha256": DEVELOPMENT_INDEPENDENT_SHA256,
            "supported_source_count": 7,
            "source_count": 8,
            "failed_source": 73702,
            "gate_changes_after_development": False,
        },
        "stop_conditions": [
            "Stop if formal confirmation requires shared runtime/owner/value/Q/planner/memory/world/topology changes.",
            "Stop if any LQ1 development parameter, cell/control/mapping gate, or >=7/8 aggregation must change.",
            "Stop below 7/8 fresh 73801..73808; no rescue seeds, experience, draws, or source replacement.",
            "Stop if independent raw-only assessment disagrees with canonical formal assembly.",
        ],
        "support_conditions": [
            "Each qualified source preserves all frozen LQ1 per-world cell, exact-control, internal-cut and final Action mapping gates.",
            "For each recoding, combined early/late learned-credit reweight and learned final Action logit-margin reweight are positive.",
            "Cross-world 24-draw paired physical effect magnitude reweight remains observer-only; per-world paired physical causality remains gated.",
            "At least 7 of 8 fresh 73801..73808 sources qualify and an independent raw-only assessor reproduces source-level qualification.",
        ],
        "protocol": {
            "training_episodes": 96,
            "paired_probe_draws": 24,
            "max_microsteps": 1,
            "worlds": list(lq1.WORLDS),
            "recodings": list(lq1.RECODINGS),
            "arms": list(lq1.ARMS),
            "record_count_per_seed": 24,
            "fresh_source_count": 8,
            "source_aggregation": "require >=7/8 qualified fresh sources",
            "mapping_probe": "same trained model; same deterministic probe tick; intact/ordinary-cut/internal-cut/both-cut; existing PolicyDecision diagnostics",
        },
        "interpretation": "independent formal confirmation of ATTR-LQ1 development; no gate retuning and no LQ0 rescore",
        "claim_boundary": "controlled-value robbery early/late distributed ThoughtEvent attribution reaches ordinary sampled Action and physical custody behaviour; no general/evolved value, selected-locus owner, arbitrary-depth correctness, Q/planner/memory/topology",
        "formal_evidence": True,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [{"path": path, "sha256": _sha(project / path)} for path in SOURCE_IDENTITY_PATHS]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(payload["canonical_sha256"])
    body = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("ATTR-LQ1F canonical SHA mismatch")
    for key, value in target_payload().items():
        if payload.get(key) != value:
            raise ValueError(f"ATTR-LQ1F frozen target field changed: {key}")
    identities = payload.get("source_identity", [])
    if [x.get("path") for x in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("ATTR-LQ1F source identity path set changed")
    for item in identities:
        if _sha(project / str(item["path"])) != item["sha256"]:
            raise ValueError(f"ATTR-LQ1F frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verified = verify_target(project=project, target=target)
    expected = {(w, r, a) for w in lq1.WORLDS for r in lq1.RECODINGS for a in lq1.ARMS}
    sources: list[dict[str, Any]] = []
    hashes: dict[str, str] = {}
    for seed in FORMAL_SEEDS:
        rows = []
        for path in sorted(raw_root.glob(f"{seed}__*.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            digest = record.pop("record_sha256")
            if _canonical_sha256(record) != digest:
                raise ValueError(f"ATTR-LQ1F record SHA mismatch: {path.name}")
            record["record_sha256"] = digest
            if record.get("target_sha256") != verified["target_sha256"]:
                raise ValueError(f"ATTR-LQ1F target mismatch: {path.name}")
            if record.get("stage") != STAGE or record.get("evidence_class") != "FORMAL":
                raise ValueError(f"ATTR-LQ1F formal record identity mismatch: {path.name}")
            rows.append(record); hashes[path.name] = digest
        if {(r["world"], r["recoding"], r["arm"]) for r in rows} != expected or len(rows) != len(expected):
            raise ValueError(f"ATTR-LQ1F incomplete source {seed}: {len(rows)}")
        assessment = lq1.assess_source(rows, lq1.Parameters())
        sources.append({"seed": seed, "supported": bool(assessment["supported"]), "gates": assessment["gates"], "recodings": assessment["recodings"]})
    count = sum(int(row["supported"]) for row in sources)
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "evidence_class": "FORMAL",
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
