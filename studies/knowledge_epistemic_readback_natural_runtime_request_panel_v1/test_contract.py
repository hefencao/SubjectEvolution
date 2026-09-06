from __future__ import annotations
import ast
import json
from pathlib import Path

from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v1.contract import (
    MAX_WORKERS, PANEL_SEEDS, REQUEST_FLOOR, RESULT_ROOT, SEARCH_PHASE_STEPS,
    SOURCE_FLOOR, TARGET_PATH, build_target, verify_target,
)


def test_fresh_panel_identity_and_budget_are_frozen() -> None:
    assert PANEL_SEEDS["P1"] == tuple(range(651101, 651133))
    assert PANEL_SEEDS["P2"] == tuple(range(651133, 651165))
    assert SEARCH_PHASE_STEPS == 191
    assert SOURCE_FLOOR == REQUEST_FLOOR == 8
    assert MAX_WORKERS == 16
    assert not RESULT_ROOT.exists()


def test_target_is_canonical_and_rebuilds_without_simulation() -> None:
    actual = json.loads(TARGET_PATH.read_text(encoding="utf-8"))
    assert actual == build_target()
    verified = verify_target(TARGET_PATH)
    assert verified["independent_source_count"] == 64
    assert verified["result_root_absent"] is True


def test_target_preserves_prospective_request_contract() -> None:
    target = json.loads(TARGET_PATH.read_text(encoding="utf-8"))
    source = target["source_contract"]
    estimand = target["primary_estimand"]
    execution = target["execution_contract"]
    assert source["source_selection_uses_future_request"] is False
    assert source["source_selection_uses_future_hit"] is False
    assert source["source_search_phase_steps"] == 191 and source["followup_phase_steps"] == 1
    assert estimand["event"] == "projection_paid_and_threshold_requested_and_quantized_query_nonzero"
    assert estimand["valid_execution_minimum_positive"] == 0
    assert execution["single_cli_invocation"] is True
    assert execution["automatic_resume_rerun_overwrite"] is False
    assert execution["controlled_v0654_fixture_excluded_from_support"] is True


def test_runner_requires_explicit_single_use_flag_and_does_not_run_on_import() -> None:
    path = Path(__file__).with_name("run_panel.py")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    assert any(isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument" for node in calls)
    text = path.read_text(encoding="utf-8")
    assert '"--run-panel"' in text
    assert "single-use result root already exists" in text
    assert "ProcessPoolExecutor" in text
