"""SG-11D exact-target behavioral readout for matched next-episode studies.

This module does not choose causal credit and does not mutate the graph.  It
reads one already-qualified SG-11C historical target from the live Subject VM
and converts its current parameter value into a deterministic binary actuator
readout.  The actuator semantics belong to the experiment protocol, not to the
world or Subject VM: this boundary only proves that an exact guarded write can
change a reproducible downstream behavioral control signal before rollback.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from .attribution_live_write import SubjectVMHistoricalWriteTarget
from .storage import SubjectVMStorage
from .update_safety import PARAMETER_ARRAY_BY_FAMILY, target_is_live

ATTRIBUTION_BEHAVIOR_SCHEMA = "se-subject-vm-attribution-behavior-readout-sg11d-v1"


@dataclass(frozen=True)
class SubjectVMAttributionBehaviorReadout:
    target_id: int
    family: int
    parameter_value: float
    probability: float
    draw: float
    active: bool


def read_binary_behavior_from_target(
    storage: SubjectVMStorage,
    *,
    target: SubjectVMHistoricalWriteTarget,
    draw: float = 0.5,
    gain: float = 8.0,
) -> SubjectVMAttributionBehaviorReadout:
    """Read one exact live graph target as a deterministic binary actuator.

    SG-11D deliberately uses a fixed matched draw before and after the live
    write.  No reward, outcome, world label, object ID, or nominal early/late
    label enters this transfer function.  The experiment protocol decides what
    physical actuator consumes the binary signal.
    """
    if not 0.0 < float(draw) < 1.0:
        raise ValueError("SG-11D behavior draw must lie strictly inside (0,1)")
    if not np.isfinite(gain) or float(gain) <= 0.0:
        raise ValueError("SG-11D behavior gain must be finite and positive")
    if not target_is_live(
        storage,
        row=int(target.row),
        family=int(target.family),
        target_kind=int(target.target_kind),
        target_index=int(target.target_index),
        target_id=int(target.target_id),
    ):
        raise ValueError("SG-11D behavior target is stale")
    array = getattr(storage, PARAMETER_ARRAY_BY_FAMILY[int(target.family)])
    value = float(array[int(target.row), int(target.target_index)])
    if not np.isfinite(value):
        raise ValueError("SG-11D behavior parameter must be finite")
    z = float(np.clip(float(gain) * value, -60.0, 60.0))
    probability = 1.0 / (1.0 + math.exp(-z))
    return SubjectVMAttributionBehaviorReadout(
        target_id=int(target.target_id),
        family=int(target.family),
        parameter_value=value,
        probability=float(probability),
        draw=float(draw),
        active=bool(float(draw) < probability),
    )


def audit_payload() -> dict[str, object]:
    return {
        "schema": ATTRIBUTION_BEHAVIOR_SCHEMA,
        "credit_selection_authority": False,
        "graph_write_authority": False,
        "reward_or_value_input": False,
        "objective_consequence_input": False,
        "nominal_locus_input": False,
        "stable_object_id_input": False,
        "matched_pre_post_draw_required": True,
        "experiment_actuator_semantics_external": True,
        "ordinary_runtime_behavior_owner": False,
    }


__all__ = [
    "ATTRIBUTION_BEHAVIOR_SCHEMA",
    "SubjectVMAttributionBehaviorReadout",
    "audit_payload",
    "read_binary_behavior_from_target",
]
