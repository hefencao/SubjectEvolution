from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_topology_evolution_sg06a_source_health import (
    MECHANISM_COMMIT,
    SEEDS,
    TARGET_SCHEMA,
    verify_target,
)

TARGET = Path("protocols/targets/subject_vm_topology_evolution_sg06a_source_health_v1.json")


def test_sg06a_source_health_target_is_frozen_before_formal_result() -> None:
    verification = verify_target(TARGET)
    target = json.loads(TARGET.read_text())
    assert verification["verified"]
    assert target["schema"] == TARGET_SCHEMA
    assert target["status"] == "PREREGISTERED"
    assert target["mechanism_commit"] == MECHANISM_COMMIT
    assert tuple(target["seeds"]) == SEEDS
    assert target["selection_enabled"] is False
    assert target["founder_graph"] == "exactly-empty"
    assert target["qualification_gate"]["all_3_seeds_qualified"] is True
    assert "fitness selection" in target["not_authorized_even_if_qualified"]
    assert "reinforcement learning" in target["not_authorized_even_if_qualified"]


def test_sg06a_source_health_does_not_preseed_feedback_or_semantic_roles() -> None:
    target = json.loads(TARGET.read_text())
    encoded = json.dumps(target, sort_keys=True).lower()
    assert "feedback" not in target["arms"][0].lower()
    assert "feedback" not in target["arms"][1].lower()
    assert "reward" not in encoded
    assert "value" not in encoded
    assert target["next_if_qualified"].startswith("reassess feedback selection")
