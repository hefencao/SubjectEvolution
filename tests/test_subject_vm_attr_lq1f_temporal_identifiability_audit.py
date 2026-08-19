from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1"


def _module():
    spec = importlib.util.spec_from_file_location("attr_lq1f_temporal_audit", STUDY / "posthoc_temporal_identifiability_audit.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_frozen_formal_and_root_cause_audit_preserve_negative() -> None:
    report = json.loads((STUDY / "frozen/formal_report.json").read_text())
    independent = json.loads((STUDY / "frozen/independent_assessment.json").read_text())
    audit = json.loads((STUDY / "frozen/temporal_identifiability_root_cause.json").read_text())
    assert report["supported_source_count"] == independent["supported_source_count"] == 6
    assert report["required_supported_sources"] == 7
    assert report["supported"] is independent["supported"] is False
    assert [row["seed"] for row in report["sources"] if not row["supported"]] == [73802, 73806]
    assert audit["conclusion"]["failure_class"].startswith("E_task_not_identifiable")
    assert audit["conclusion"]["owner_gap_supported"] is False
    assert audit["conclusion"]["action_mapping_gap_supported"] is False


def test_retained_ordinary_context_loses_original_stage_age_but_internal_path_keeps_age(tmp_path: Path) -> None:
    mod = _module()
    for world, expected_internal in (
        ("exposure-causal", ([2, 2], [0, 0])),
        ("defense-causal", ([3, 3], [1, 1])),
    ):
        row = mod._trace_first_episode(seed=73806, world=world, recoding="rest-contained", runtime_dir=tmp_path / world)
        summary = row["feedback_age_summary"]
        assert summary["ordinary_early"] == [0, 0]
        assert summary["ordinary_late"] == [0, 0]
        assert summary["ordinary_original_stage_age_separation_present"] is False
        assert summary["internal_early"] == expected_internal[0]
        assert summary["internal_late"] == expected_internal[1]
        assert summary["internal_stage_age_separation_present"] is True
