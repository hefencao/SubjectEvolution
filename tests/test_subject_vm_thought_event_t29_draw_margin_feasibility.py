from pathlib import Path
import json

import numpy as np

from se.policy import Action
from se.experiments.subject_vm_thought_event_t28_dose_exposure_panel import DOSE_PANEL
from se.experiments.subject_vm_thought_event_t29_draw_margin_feasibility import (
    ThoughtEventT29Parameters,
    _action_at_dose,
    _candidate_boundary_dose,
    _crossing_result,
)


def _fixture_logits() -> tuple[np.ndarray, np.ndarray]:
    logits = np.asarray([0.2, -0.1, 0.3, -0.4, 0.0, -0.2, -0.5, 0.1], dtype=np.float64)
    mask = np.ones(8, dtype=bool)
    return logits, mask


def test_t29_freezes_t28_panel_and_horizon() -> None:
    p = ThoughtEventT29Parameters()
    p.validate()
    assert p.branch_ticks == 120
    assert p.frozen_dose_panel == DOSE_PANEL
    assert p.seeds == (13801, 13802, 13803, 13901, 13902, 13903)


def test_t29_closed_form_boundary_matches_same_draw_action_crossing() -> None:
    logits, mask = _fixture_logits()
    draw = 0.55
    action = _action_at_dose(
        logits,
        mask,
        draw=draw,
        temperature=1.0,
        reproduce_logit_slope=1.4,
        dose=0.0,
    )
    root = _candidate_boundary_dose(
        logits,
        mask,
        draw=draw,
        action=action,
        temperature=1.0,
        reproduce_logit_slope=1.4,
    )
    assert root is not None and root > 0.0
    below = _action_at_dose(
        logits,
        mask,
        draw=draw,
        temperature=1.0,
        reproduce_logit_slope=1.4,
        dose=max(0.0, root - 1e-8),
    )
    above = _action_at_dose(
        logits,
        mask,
        draw=draw,
        temperature=1.0,
        reproduce_logit_slope=1.4,
        dose=root + 1e-8,
    )
    assert below == action
    assert above != action


def test_t29_selected_reproduce_interval_expansion_has_no_crossing() -> None:
    logits, mask = _fixture_logits()
    reproduce = int(Action.REPRODUCE)
    # Pick a draw inside the baseline REPRODUCE interval.
    values = np.exp(logits - np.max(logits))
    cdf = np.cumsum(values / values.sum())
    draw = float((cdf[reproduce - 1] + cdf[reproduce]) / 2.0)
    result = _crossing_result(
        logits,
        mask,
        draw=draw,
        action=reproduce,
        temperature=1.0,
        slope=0.8,
        bound=2.0,
    )
    assert result["crossing_feasible_within_gene_bound"] is False
    assert result["classification"] == "selected-reproduce-interval-expands"


def test_t29_study_definition_is_read_only_and_forbids_new_doses() -> None:
    definition = json.loads(Path(
        "studies/d1z_subject_vm_thought_event_t29_draw_margin_feasibility_v1/study.json"
    ).read_text())
    authorization = definition["authorization"]
    assert authorization["world_intervention"] is False
    assert authorization["frozen_t28_dose_panel"] == list(DOSE_PANEL)
    assert authorization["dose_added_after_outcomes"] is False
    assert authorization["natural_selection_claim"] is False


def test_t29_formal_fixture_freezes_direction_specificity_failure() -> None:
    fixture = json.loads(Path(
        "tests/fixtures/thought_event_t29_draw_margin_feasibility.json"
    ).read_text())
    assert fixture["project_version"] == "0.193.0"
    assert fixture["passed"] is False
    assert fixture["status"] == "t29-bounded-crossing-feasible-but-not-donor-direction-specific"
    assert fixture["integrity_contract"]["observer_world_exact_seed_count"] == 6
    assert fixture["integrity_contract"]["t28_crossing_reproduced_seed_count"] == 6
    bounded = fixture["bounded_feasibility_contract"]
    assert bounded["donor_feasible_seed_count"] == 5
    assert bounded["orthogonal_feasible_seed_count"] == 2
    assert bounded["donor_preferred_seed_count"] == 3
    assert bounded["required_donor_preferred_seed_count"] == 4
    assert bounded["bounded_bridge_feasible"] is True
    assert bounded["donor_direction_specific"] is False
    assert fixture["next_stage"].startswith("Close the current donor-direction")
