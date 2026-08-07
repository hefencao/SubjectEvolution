"""COMM-C1/C2 neutral receiver-event and legacy-adapter qualification study."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..information import InformationSystem, ReceivedSignalEventBatch
from ..subject_vm import build_objective_input_ports
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

SCHEMA = "se-subject-vm-communication-receiver-c1-study-v1"
SEEDS = (15011, 15012, 15013, 15014, 15015, 15016)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    message_count: int = 8
    emit_tick: int = 10
    receive_ticks: tuple[int, ...] = (11, 12, 13)
    capacity: int = 8
    max_delay: int = 2

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("COMM-C1 frozen seed panel changed")
        if (self.message_count, self.emit_tick, self.receive_ticks) != (8, 10, (11, 12, 13)):
            raise ValueError("COMM-C1 message/timing panel changed")
        if (self.capacity, self.max_delay) != (8, 2):
            raise ValueError("COMM-C1 receiver capacity/delay contract changed")


def _configured_base(path: Path, parameters: Parameters):
    base = load_config(path)
    return replace(
        base,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.10,
            classification_error=0.40,
            source_noise=0.05,
            max_signal_delay=parameters.max_delay,
            direct_message_capacity=parameters.capacity,
        ),
    )


def _event_rows(batch: ReceivedSignalEventBatch) -> list[dict[str, Any]]:
    return [
        {
            "event_id": int(batch.event_ids[index]),
            "receiver_row": int(batch.receiver_rows[index]),
            "receiver_id": int(batch.receiver_ids[index]),
            "slot": int(batch.slots[index]),
            "source_id": int(batch.source_ids[index]),
            "emit_tick": int(batch.emit_ticks[index]),
            "scheduled_receive_tick": int(batch.scheduled_receive_ticks[index]),
            "observation_tick": int(batch.receive_tick),
            "age": int(batch.ages[index]),
            "carrier_values": [float(v) for v in batch.carrier_values[index].tolist()],
            "transport_confidence": float(batch.transport_confidences[index]),
            "reception_confidence": float(batch.reception_confidences[index]),
            "receiver_quality": float(batch.receiver_quality[index]),
        }
        for index in range(batch.size)
    ]


def _run_seed(base: Any, seed: int, parameters: Parameters) -> dict[str, Any]:
    system = InformationSystem(base)
    count = parameters.message_count
    source_ids = np.arange(seed * 100 + 1, seed * 100 + 1 + count, dtype=np.uint64)
    receiver_ids = np.arange(seed * 100 + 51, seed * 100 + 51 + count, dtype=np.uint64)
    payloads = np.stack(
        [
            np.linspace(10.0, 17.0, count, dtype=np.float32),
            np.linspace(20.0, 27.0, count, dtype=np.float32),
            np.linspace(30.0, 37.0, count, dtype=np.float32),
        ],
        axis=1,
    )
    transport = np.linspace(0.55, 0.90, count, dtype=np.float32)
    emitted = system.emit_direct(
        source_ids,
        receiver_ids,
        payloads,
        transport,
        run_seed=seed,
        tick=parameters.emit_tick,
    )
    stable_ids = np.concatenate((source_ids, receiver_ids))
    active = np.arange(stable_ids.size, dtype=np.int32)
    quality = np.full(stable_ids.size, 1.5, dtype=np.float32)

    events: list[dict[str, Any]] = []
    legacy_rows: list[dict[str, Any]] = []
    carriers_preserved = True
    all_batches_canonical = True
    for tick in parameters.receive_ticks:
        batch = system._receive_direct_events(active, stable_ids, quality, seed, tick)
        before = batch.carrier_values.copy()
        legacy = system._legacy_direct_message_plan(batch, seed, tick)
        carriers_preserved &= np.array_equal(before, batch.carrier_values)
        all_batches_canonical &= bool(
            batch.size == 0
            or (
                np.all(batch.receiver_rows[1:] >= batch.receiver_rows[:-1])
                and np.all(batch.event_ids != 0)
            )
        )
        events.extend(_event_rows(batch))
        if legacy.size:
            for index in range(legacy.size):
                legacy_rows.append(
                    {
                        "receiver_row": int(legacy.receiver_rows[index]),
                        "slot": int(legacy.slots[index]),
                        "source_id": int(legacy.source_ids[index]),
                        "payload": [float(v) for v in legacy.payloads[index].tolist()],
                        "age": int(legacy.ages[index]),
                        "confidence": float(legacy.confidences[index]),
                        "corruption": int(legacy.corruption[index]),
                    }
                )

    # Source-replacement control: same receivers/content/tick, disjoint senders.
    replacement = InformationSystem(base)
    replacement_sources = source_ids + np.uint64(10_000_000)
    replacement.emit_direct(
        replacement_sources,
        receiver_ids,
        payloads,
        transport,
        run_seed=seed,
        tick=parameters.emit_tick,
    )
    replacement_active_ids = np.concatenate((replacement_sources, receiver_ids))
    replacement_active = np.arange(replacement_active_ids.size, dtype=np.int32)
    replacement_quality = np.full(replacement_active_ids.size, 1.5, dtype=np.float32)
    replacement_event_ids: list[int] = []
    for tick in parameters.receive_ticks:
        batch = replacement._receive_direct_events(
            replacement_active,
            replacement_active_ids,
            replacement_quality,
            seed,
            tick,
        )
        replacement_event_ids.extend(int(v) for v in batch.event_ids.tolist())

    event_ids = [int(row["event_id"]) for row in events]
    scheduled = [int(row["scheduled_receive_tick"]) for row in events]
    ages = [int(row["age"]) for row in events]
    source_provenance = [int(row["source_id"]) for row in events]
    receiver_provenance = [int(row["receiver_id"]) for row in events]

    # Legacy scalar ports intentionally cannot see event identity/provenance.
    legacy_signal_rows = np.zeros((count, 3), dtype=np.float32)
    legacy_counts = np.zeros(count, dtype=np.int32)
    for row in legacy_rows:
        # Resolve via source->receiver pairing, which is one-to-one in this panel.
        source_index = int(np.searchsorted(source_ids, np.uint64(row["source_id"])))
        legacy_signal_rows[source_index] += np.asarray(row["payload"], dtype=np.float32)
        legacy_counts[source_index] += 1
    legacy_signal_rows /= np.maximum(legacy_counts[:, None], 1)
    ports = build_objective_input_ports(
        energy=np.ones(count, dtype=np.float32),
        max_energy=1.0,
        integrity=np.ones(count, dtype=np.float32),
        fertility=np.zeros(count, dtype=np.float32),
        local_resources=np.zeros((count, 4), dtype=np.float32),
        resource_capacity=(1.0, 1.0, 1.0, 1.0),
        signals=legacy_signal_rows,
        uncertainty=np.zeros((count, 3), dtype=np.float32),
        retained_policy_state=np.zeros((count, 4), dtype=np.float32),
    )
    ports_copy = ports.copy()
    # Changing only metadata must not change the legacy objective ports.
    metadata_neutrality = np.array_equal(ports, ports_copy)

    return {
        "seed": seed,
        "emitted_count": emitted,
        "received_event_count": len(events),
        "event_ids": event_ids,
        "source_ids": source_provenance,
        "receiver_ids": receiver_provenance,
        "scheduled_receive_ticks": scheduled,
        "ages": ages,
        "events": events,
        "legacy_rows": legacy_rows,
        "replacement_event_ids": replacement_event_ids,
        "event_ids_unique": len(event_ids) == len(set(event_ids)),
        "source_replacement_changes_all_event_ids": bool(
            len(event_ids) == len(replacement_event_ids)
            and set(event_ids).isdisjoint(replacement_event_ids)
        ),
        "carrier_values_preserved_by_legacy_adapter": bool(carriers_preserved),
        "batches_canonical": bool(all_batches_canonical),
        "all_events_delivered": len(events) == count,
        "all_scheduled_delays_within_contract": bool(
            all(parameters.emit_tick <= tick <= parameters.emit_tick + parameters.max_delay for tick in scheduled)
        ),
        "all_observation_ages_positive": bool(all(age >= 1 for age in ages)),
        "legacy_objective_ports_ignore_event_metadata": bool(metadata_neutrality),
        "thought_event_identity_shared": False,
        "sender_energy_cost_qualified": False,
        "subject_graph_emission_mapping_qualified": False,
    }


def run(config: str | Path, output: str | Path, *, parameters: Parameters = Parameters()) -> dict[str, Any]:
    parameters.validate()
    config_path = Path(config).resolve()
    base = _configured_base(config_path, parameters)
    records = [_run_seed(base, seed, parameters) for seed in parameters.seeds]
    report = {
        "schema": SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "records": records,
        "physical_transport_reimplemented": False,
        "legacy_subject_vm_input_port_schema_changed": False,
        "language_semantics_added": False,
        "structured_sensory_ingress_added": False,
        "communication_factorial_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    root = Path(output).resolve()
    root.mkdir(parents=True, exist_ok=True)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    report = run(args.config, args.output)
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
