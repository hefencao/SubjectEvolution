from __future__ import annotations

import ast
from pathlib import Path

from contract import RESULT_ROOT, SOURCE_COUNT, TARGET_PATH, build_target, receiver_targets, verify_target


def test_frozen_target_exact_rebuilds_without_fresh_packet_execution() -> None:
    actual = verify_target(TARGET_PATH)
    assert actual["source_count"] == SOURCE_COUNT == 32
    assert actual["result_root_absent"] is True
    assert len(receiver_targets()) == 32
    target = build_target()
    assert len(target["receivers"]) == 32
    assert len({(v["seed"], v["source_index"]) for v in target["receivers"]}) == 32


def test_prereg_runner_and_assessor_are_separate_single_use_surfaces() -> None:
    runner = Path(__file__).with_name("run_panel.py").read_text()
    assessor = Path(__file__).with_name("assessor.py").read_text()
    assert "assessment.json" not in runner
    assert "scientific_assessment_performed" in runner
    assert "single-use result root already exists" in runner
    assert "single-use assessment already exists" in assessor
    assert "presence_support >= 12" in assessor
    assert "token_support >= 12" in assessor
    ast.parse(runner)
    ast.parse(assessor)


def test_prereg_does_not_consume_formal_result_root() -> None:
    assert not RESULT_ROOT.exists()
