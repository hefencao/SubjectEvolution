from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("v0569_preflight", HERE / "preflight.py")
assert _spec and _spec.loader
m = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = m
_spec.loader.exec_module(m)
REPORT = m.build_preflight()


def test_zero_simulation_and_no_shared_change() -> None:
    assert REPORT["simulation_runs"] == 0
    assert REPORT["simulation_step_calls"] == 0
    assert REPORT["fresh_scientific_runs"] == 0
    assert REPORT["shared_runtime_change"] is False


def test_same_node_and_wrong_input_controls() -> None:
    assert REPORT["contract"]["same_node_transfer"]
    assert REPORT["contract"]["wrong_input_exact_zero"]


def test_cross_node_zero_delay_is_functionally_visible() -> None:
    assert REPORT["contract"]["cross_node_zero_delay_transfer"]


def test_delay_one_moves_effect_to_next_tick() -> None:
    assert REPORT["contract"]["delay_one_has_no_same_tick_target_effect"]
    assert REPORT["contract"]["delay_one_has_next_tick_transfer"]


def test_slot_permutation_is_equivariant() -> None:
    assert REPORT["contract"]["slot_permutation_equivariant"]


def test_assay_does_not_require_structural_colocation() -> None:
    s = REPORT["assay_semantics"]
    assert s["classification_uses_functional_token_delta_not_structural_colocation"]
    assert s["arbitrary_legal_graph_path_allowed"] and s["same_node_not_required"]
