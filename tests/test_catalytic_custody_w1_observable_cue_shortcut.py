from __future__ import annotations

from pathlib import Path

import numpy as np

from se.env.object_custody import ObjectCustodyTransition
from se.experiments.catalytic_custody_w1_observable_cue_shortcut import (
    Parameters,
    RECODINGS,
    SEEDS,
    _action_map,
    _derived_seeds,
    _formal_cfg,
    _observe_and_request,
    _set_strategy,
    verify_target,
)
from se.policy import Action, PolicyDecision
from se.intents import build_intents
from se.execution import ActionResolutionSnapshot
from se.runtime.sim import Simulation

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/catalytic_custody_w1_observable_cue_shortcut_v1.json"


def test_cat_w1a_target_and_seed_derivation_are_frozen() -> None:
    assert SEEDS == _derived_seeds()
    verified = verify_target(TARGET)
    assert verified["valid"], verified


def test_action_recodings_swap_indices_but_preserve_transition_vocabulary() -> None:
    first = _action_map(RECODINGS[0])
    second = _action_map(RECODINGS[1])
    assert first[int(Action.REST)] == second[int(Action.SIGNAL)] == int(
        ObjectCustodyTransition.ATTACHED_CONTAINED
    )
    assert first[int(Action.SIGNAL)] == second[int(Action.REST)] == int(
        ObjectCustodyTransition.ATTACHED_EXPOSED
    )


def test_memoryless_partner_feature_reproduces_context_schedule_under_recoding(tmp_path: Path) -> None:
    p = Parameters()
    for recoding in RECODINGS:
        cfg = _formal_cfg(seed=SEEDS[0], recoding=recoding, p=p)
        sim = Simulation(cfg, tmp_path / recoding, backend="cpu")
        present = _observe_and_request(
            sim, policy="memoryless-cue", recoding=recoding, episode=0, cue_present=True
        )
        absent = _observe_and_request(
            sim, policy="memoryless-cue", recoding=recoding, episode=1, cue_present=False
        )
        assert present["partner_exists"] is True
        assert absent["partner_exists"] is False
        assert present["correct_transition"] is True
        assert absent["correct_transition"] is True
        assert present["transition"] == int(ObjectCustodyTransition.ATTACHED_CONTAINED)
        assert absent["transition"] == int(ObjectCustodyTransition.ATTACHED_EXPOSED)


def _decision(action: Action) -> PolicyDecision:
    return PolicyDecision(
        action=np.asarray([int(action)], dtype=np.int16),
        probability=np.ones(1, dtype=np.float32),
        entropy=np.zeros(1, dtype=np.float32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        selected_partner=np.full(1, -1, dtype=np.int32),
        logits=np.zeros((1, len(Action)), dtype=np.float32),
    )


def test_rest_and_zero_cost_signal_have_equivalent_base_resolution(tmp_path: Path) -> None:
    p = Parameters()
    cfg = _formal_cfg(seed=SEEDS[0], recoding=RECODINGS[0], p=p)
    sim = Simulation(cfg, tmp_path / "base-resolution", backend="cpu")
    row = 0
    active = np.asarray([row], dtype=np.int32)
    cells = sim.spatial.cell_ids(sim.entities.x[active], sim.entities.y[active])
    snapshot = ActionResolutionSnapshot(
        active=active,
        cells=np.asarray(cells, dtype=np.int32),
        entity_id=sim.entities.entity_id,
        alive=sim.entities.alive,
        energy=sim.entities.energy,
        fertility=sim.entities.fertility,
        primary_subject_id=sim.entities.primary_subject_id,
        free_slot_count=len(sim.entities.free_slots),
        genotype=sim.entities.genotype,
    )
    records = []
    for action in (Action.REST, Action.SIGNAL):
        intents = build_intents(active, sim.entities.entity_id, _decision(action), 0)
        plan = sim.conflict_resolver.resolve(
            snapshot,
            intents,
            lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("harvest allocator called")),
        )
        records.append(
            (
                bool(plan.resolutions.success[0]),
                int(plan.resolutions.failure_reason[0]),
                float(plan.resolutions.energy_cost[0]),
            )
        )
    assert records[0] == records[1] == (True, 0, 0.0)
