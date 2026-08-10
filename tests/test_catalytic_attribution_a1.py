from __future__ import annotations

import json
from pathlib import Path

from se.experiments.catalytic_attribution_a1_eligibility_cut import Parameters, _source, verify_target

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/catalytic_attribution_a1_eligibility_cut_v1.json"


def test_cat_a1_target_is_frozen_and_ground_truth_is_not_input() -> None:
    verified = verify_target(TARGET)
    assert verified["valid"], verified
    payload = json.loads(TARGET.read_text(encoding="utf-8"))
    assert payload["objective_provenance_subject_or_graph_input"] is False
    assert payload["graph_output_to_policy"] is False
    assert payload["live_write_authorized"] is False
    assert payload["modulation_authorized"] is False


def test_cat_a1_development_causal_cut_rejects_temporal_only_credit(tmp_path: Path) -> None:
    result = _source(
        source_index=0,
        seed=1991,
        tick_offset=8_500_000,
        runtime_root=tmp_path,
        p=Parameters(),
    )
    assert result["source_qualified"] is True
    endogenous = result["arms"]["endogenous-established"]
    cut = result["arms"]["precontained-noop-cut"]
    assert endogenous["objective_causal_count"] == endogenous["contested_count"]
    assert endogenous["temporal_overlap_count"] == endogenous["contested_count"]
    assert cut["objective_causal_count"] == 0
    assert cut["temporal_false_positive_count"] == cut["contested_count"]
