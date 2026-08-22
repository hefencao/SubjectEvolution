"""R5 stage-a trajectory recording (default-off).

One immutable record per emitted candidate step: identity keys (tick,
cognition_ordinal, row), structural fields from the graph output, optional
objective residual facts attached by the caller after pre-mask evaluation,
and the exact E3 carrier key plus a fingerprint of the captured net-support.
Pure bookkeeping: no learning, no reward, no behavior change.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

import numpy as np

SUBJECT_VM_TRAJECTORY_RECORDING_SCHEMA = "se-subject-vm-trajectory-recording-v1"


def _canonical(payload) -> str:
    return hashlib.sha256(
        json_dumps(payload).encode()
    ).hexdigest()


def json_dumps(payload) -> str:
    import json

    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


@dataclass(frozen=True)
class SubjectVMTrajectoryStep:
    tick: int
    row: int
    cognition_ordinal: int
    action_id: int
    entity_reference_slot: int
    entity_reference_entity_id: int
    argument_coordinates: tuple[int, ...]
    structural_token_ports: tuple[int, ...]
    carrier_key: tuple[int, int, int]
    net_support_fingerprint: str
    residual: float | None = None
    feasible: bool | None = None

    def with_residual(self, *, residual: float, feasible: bool) -> "SubjectVMTrajectoryStep":
        return SubjectVMTrajectoryStep(
            tick=self.tick,
            row=self.row,
            cognition_ordinal=self.cognition_ordinal,
            action_id=self.action_id,
            entity_reference_slot=self.entity_reference_slot,
            entity_reference_entity_id=self.entity_reference_entity_id,
            argument_coordinates=self.argument_coordinates,
            structural_token_ports=self.structural_token_ports,
            carrier_key=self.carrier_key,
            net_support_fingerprint=self.net_support_fingerprint,
            residual=float(residual),
            feasible=bool(feasible),
        )


def net_support_fingerprint(net_node: np.ndarray, net_edge: np.ndarray) -> str:
    payload = {
        "node": [round(float(v), 9) for v in np.asarray(net_node).ravel().tolist()],
        "edge": [round(float(v), 9) for v in np.asarray(net_edge).ravel().tolist()],
    }
    return _canonical(payload)


@dataclass
class SubjectVMTrajectoryRecorder:
    """Append-only per-runtime trajectory storage with checkpoint carriage."""

    schema: str = SUBJECT_VM_TRAJECTORY_RECORDING_SCHEMA
    steps: list[SubjectVMTrajectoryStep] = field(default_factory=list)

    def record(self, step: SubjectVMTrajectoryStep) -> None:
        self.steps.append(step)

    def attach_residual(self, *, tick: int, row: int, cognition_ordinal: int, residual: float, feasible: bool) -> bool:
        for i in range(len(self.steps) - 1, -1, -1):
            s = self.steps[i]
            if (s.tick, s.row, s.cognition_ordinal) == (int(tick), int(row), int(cognition_ordinal)):
                self.steps[i] = s.with_residual(residual=residual, feasible=feasible)
                return True
        return False

    def __len__(self) -> int:
        return len(self.steps)

    def snapshot_state(self) -> dict:
        return {
            "schema": self.schema,
            "steps": [
                {
                    "tick": s.tick,
                    "row": s.row,
                    "cognition_ordinal": s.cognition_ordinal,
                    "action_id": s.action_id,
                    "entity_reference_slot": s.entity_reference_slot,
                    "entity_reference_entity_id": s.entity_reference_entity_id,
                    "argument_coordinates": list(s.argument_coordinates),
                    "structural_token_ports": list(s.structural_token_ports),
                    "carrier_key": list(s.carrier_key),
                    "net_support_fingerprint": s.net_support_fingerprint,
                    "residual": s.residual,
                    "feasible": s.feasible,
                }
                for s in self.steps
            ],
        }

    @classmethod
    def from_snapshot(cls, payload: dict) -> "SubjectVMTrajectoryRecorder":
        if payload.get("schema") != cls.schema:
            raise ValueError("unsupported subject_vm trajectory recording schema")
        rec = cls()
        for raw in payload.get("steps", []):
            rec.steps.append(
                SubjectVMTrajectoryStep(
                    tick=int(raw["tick"]),
                    row=int(raw["row"]),
                    cognition_ordinal=int(raw["cognition_ordinal"]),
                    action_id=int(raw["action_id"]),
                    entity_reference_slot=int(raw["entity_reference_slot"]),
                    entity_reference_entity_id=int(raw["entity_reference_entity_id"]),
                    argument_coordinates=tuple(int(v) for v in raw["argument_coordinates"]),
                    structural_token_ports=tuple(int(v) for v in raw["structural_token_ports"]),
                    carrier_key=tuple(int(v) for v in raw["carrier_key"]),
                    net_support_fingerprint=str(raw["net_support_fingerprint"]),
                    residual=None if raw.get("residual") is None else float(raw["residual"]),
                    feasible=None if raw.get("feasible") is None else bool(raw["feasible"]),
                )
            )
        return rec


__all__ = [
    "SUBJECT_VM_TRAJECTORY_RECORDING_SCHEMA",
    "SubjectVMTrajectoryRecorder",
    "SubjectVMTrajectoryStep",
    "net_support_fingerprint",
]
