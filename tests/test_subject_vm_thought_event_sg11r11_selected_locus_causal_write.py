from __future__ import annotations

import inspect
import json
from pathlib import Path

from se.experiments.subject_vm_thought_event_sg11r11_selected_locus_causal_write import (
    ARMS,
    DEVELOPMENT_SEEDS,
    DEVELOPMENT_TICK_OFFSETS,
    Parameters,
    SEEDS,
    STAGE,
    TICK_OFFSETS,
    _source,
    verify_target,
)
from se.subject_vm.attribution_live_write import prepare_exact_historical_write

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/subject_vm_thought_event_sg11r11_selected_locus_causal_write_v1.json"


def test_r11_target_freezes_independent_formal_sources_and_development_exclusions() -> None:
    report = verify_target(TARGET)
    assert report["verified"] and report["stage"] == STAGE and report["source_count"] == 8
    raw = json.loads(TARGET.read_text())
    assert raw["status"] == "PREREGISTERED"
    assert tuple(row["seed"] for row in raw["sources"]) == SEEDS
    assert tuple(row["tick_offset"] for row in raw["sources"]) == TICK_OFFSETS
    assert len(set(SEEDS)) == len(SEEDS) == 8
    assert len(set(TICK_OFFSETS)) == len(TICK_OFFSETS) == 8
    assert set(raw["development_exclusions"]["seeds"]) == set(DEVELOPMENT_SEEDS)
    assert set(raw["development_exclusions"]["tick_offsets"]) == set(DEVELOPMENT_TICK_OFFSETS)
    assert set(raw["arms"]) == set(ARMS)
    assert raw["source_independence"]["required_unique_sources"] == 8


def test_exact_write_bridge_has_no_delayed_consequence_or_scorer_parameter() -> None:
    params = set(inspect.signature(prepare_exact_historical_write).parameters)
    forbidden = {
        "consequence", "signed_consequence", "requester_damage", "failure_reason",
        "conditioning_event_id", "reward", "value", "fitness", "selection", "score",
    }
    assert not (params & forbidden)
    raw = json.loads(TARGET.read_text())
    contract = raw["frozen_write_contract"]
    assert contract["signed_consequence_controls_update_sign_or_magnitude"] is False
    assert contract["sg11b_panel_scorer_used"] is False


def test_r11_development_source_exercises_selected_locus_write_and_cuts(tmp_path: Path) -> None:
    p = Parameters(); p.validate()
    result = _source(
        source_index=0,
        seed=DEVELOPMENT_SEEDS[0],
        tick_offset=DEVELOPMENT_TICK_OFFSETS[0],
        runtime_root=tmp_path / "runtime",
        p=p,
    )
    assert result["source_qualified"]
    assert all(result["gates"].values())
    intact = [row for row in result["records"] if row["arm"] == "intact-write"]
    assert len(intact) == 4
    for row in intact:
        assert row["commit"]["committed"]
        assert row["commit"]["ledger_event_id"] == row["a7_selected_event_id"]
        assert row["selected_provenance"]["event_id"] == row["a7_selected_event_id"]
        assert row["selected_bounded_delta"] != row["unselected_bounded_delta"]
        assert row["rollback_ok"]
