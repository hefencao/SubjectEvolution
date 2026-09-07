from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable

PROJECT = Path(__file__).resolve().parents[2]
TOKEN_WIDTH = 24
PHASE_STEPS_PER_SOURCE = 192
DEVELOPMENT_SEED = 755001
EXPECTED_DEVELOPMENT_F1_SHA256 = (
    "1cf3810b89621be5432a03406308b29c373744102bbac252c089f629fd1c219c"
)
BREADTH_FLOOR = 8
FUTURE_FORMAL_SOURCE_COUNT = 32
MAX_WORKERS_ALLOWED = (0, 16)

TARGET_SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-target-v1"
EVENT_SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-event-v1"
SEED_SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-seed-v1"
RAW_SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-raw-v1"
EXECUTION_SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-execution-v1"

NATURAL_FIXTURE_KIND = "NATURAL_F1"
CONTROLLED_FIXTURE_KIND = "CONTROLLED_SERIALIZATION_ONLY"
HISTORICAL_IDENTITY_KIND = "HISTORICAL_NONFRESH_DEVELOPMENT"
FRESH_IDENTITY_KIND = "FRESH_FORMAL"
CONTROLLED_IDENTITY_KIND = "CONTROLLED_SERIALIZATION_ONLY"
IDENTITY_KINDS = (
    HISTORICAL_IDENTITY_KIND,
    FRESH_IDENTITY_KIND,
    CONTROLLED_IDENTITY_KIND,
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_mask(values: Iterable[int]) -> list[int]:
    result = [int(value) for value in values]
    if result != sorted(set(result)):
        raise ValueError("token coordinate mask must be sorted and unique")
    if len(result) > TOKEN_WIDTH or any(value < 0 or value >= TOKEN_WIDTH for value in result):
        raise ValueError("token coordinate mask must stay inside the24D token block")
    return result


def _intersection(left: list[int], right: list[int]) -> list[int]:
    return sorted(set(left).intersection(right))


def _difference(left: list[int], right: list[int]) -> list[int]:
    return sorted(set(left).difference(right))


def build_event(
    *,
    seed: int,
    fixture_kind: str,
    physical_signal_event_id: int,
    source_action_event_id: int,
    tick: int,
    receiver_entity_id: int,
    receiver_subject_id: int,
    source_subject_id: int,
    sender_float_nonzero_mask: Iterable[int],
    quantized_payload_nonzero_mask: Iterable[int],
    receiver_token_address_mask: Iterable[int],
) -> dict[str, Any]:
    sender = normalize_mask(sender_float_nonzero_mask)
    quantized = normalize_mask(quantized_payload_nonzero_mask)
    address = normalize_mask(receiver_token_address_mask)
    if not set(quantized).issubset(sender):
        raise ValueError("quantization cannot create support outside sender float support")
    sender_overlap = _intersection(sender, address)
    quantized_overlap = _intersection(quantized, address)
    quantization_lost_at_address = _difference(sender_overlap, quantized_overlap)
    if int(physical_signal_event_id) <= 0 or int(source_action_event_id) <= 0:
        raise ValueError("overlap event requires physical and source-Action identities")
    if int(receiver_entity_id) <= 0 or int(receiver_subject_id) <= 0 or int(source_subject_id) <= 0:
        raise ValueError("overlap event requires stable positive subject/entity identities")
    event: dict[str, Any] = {
        "schema": EVENT_SCHEMA,
        "fixture_kind": str(fixture_kind),
        "seed": int(seed),
        "physical_signal_event_id": int(physical_signal_event_id),
        "source_action_event_id": int(source_action_event_id),
        "tick": int(tick),
        "receiver_entity_id": int(receiver_entity_id),
        "receiver_subject_id": int(receiver_subject_id),
        "source_subject_id": int(source_subject_id),
        "sender_float_nonzero_mask": sender,
        "quantized_payload_nonzero_mask": quantized,
        "receiver_token_address_mask": address,
        "sender_float_address_overlap_mask": sender_overlap,
        "quantized_payload_address_overlap_mask": quantized_overlap,
        "quantization_lost_address_overlap_mask": quantization_lost_at_address,
    }
    event["event_sha256"] = canonical_sha256(event)
    return event


def validate_event(event: dict[str, Any]) -> None:
    if event.get("schema") != EVENT_SCHEMA:
        raise ValueError("overlap event schema drift")
    frozen = str(event.get("event_sha256", ""))
    unsigned = dict(event)
    unsigned.pop("event_sha256", None)
    if canonical_sha256(unsigned) != frozen:
        raise ValueError("overlap event canonical drift")
    rebuilt = build_event(
        seed=int(event["seed"]),
        fixture_kind=str(event["fixture_kind"]),
        physical_signal_event_id=int(event["physical_signal_event_id"]),
        source_action_event_id=int(event["source_action_event_id"]),
        tick=int(event["tick"]),
        receiver_entity_id=int(event["receiver_entity_id"]),
        receiver_subject_id=int(event["receiver_subject_id"]),
        source_subject_id=int(event["source_subject_id"]),
        sender_float_nonzero_mask=event["sender_float_nonzero_mask"],
        quantized_payload_nonzero_mask=event["quantized_payload_nonzero_mask"],
        receiver_token_address_mask=event["receiver_token_address_mask"],
    )
    if rebuilt != event:
        raise ValueError("overlap event derived masks drift")


def aggregate_seed(
    *,
    seed: int,
    fixture_kind: str,
    events: list[dict[str, Any]],
    stage_summary: dict[str, Any] | None = None,
) -> dict[str, Any]:
    for event in events:
        validate_event(event)
        if int(event["seed"]) != int(seed) or event["fixture_kind"] != fixture_kind:
            raise ValueError("overlap seed/event identity mismatch")
    physical_ids = [int(event["physical_signal_event_id"]) for event in events]
    if len(physical_ids) != len(set(physical_ids)):
        raise ValueError("overlap seed physical signal identities must be unique")
    source_events = [event for event in events if event["receiver_token_address_mask"]]
    record: dict[str, Any] = {
        "schema": SEED_SCHEMA,
        "fixture_kind": str(fixture_kind),
        "seed": int(seed),
        "independent_unit_count": 1,
        "ingress_event_count": len(events),
        "token_address_source_event_count": len(source_events),
        "token_address_ingress_any": bool(source_events),
        "same_packet_sender_float_nonzero_any": any(
            bool(event["sender_float_nonzero_mask"]) for event in source_events
        ),
        "same_packet_sender_float_address_overlap_any": any(
            bool(event["sender_float_address_overlap_mask"]) for event in source_events
        ),
        "same_packet_quantized_payload_nonzero_any": any(
            bool(event["quantized_payload_nonzero_mask"]) for event in source_events
        ),
        "same_packet_quantized_payload_address_overlap_any": any(
            bool(event["quantized_payload_address_overlap_mask"]) for event in source_events
        ),
        "same_packet_quantization_erased_address_overlap_any": any(
            bool(event["quantization_lost_address_overlap_mask"]) for event in source_events
        ),
        "sender_float_address_overlap_event_count": sum(
            bool(event["sender_float_address_overlap_mask"]) for event in source_events
        ),
        "quantized_payload_address_overlap_event_count": sum(
            bool(event["quantized_payload_address_overlap_mask"]) for event in source_events
        ),
        "quantization_erased_address_overlap_event_count": sum(
            bool(event["quantization_lost_address_overlap_mask"]) for event in source_events
        ),
        "stage_summary": {} if stage_summary is None else dict(stage_summary),
        "events": events,
        "scientific_assessment_performed": False,
        "zero_sparse_broad_classification_performed": False,
    }
    record["record_sha256"] = canonical_sha256(record)
    return record


def validate_seed_record(record: dict[str, Any]) -> None:
    if record.get("schema") != SEED_SCHEMA:
        raise ValueError("overlap seed schema drift")
    frozen = str(record.get("record_sha256", ""))
    unsigned = dict(record)
    unsigned.pop("record_sha256", None)
    if canonical_sha256(unsigned) != frozen:
        raise ValueError("overlap seed canonical drift")
    rebuilt = aggregate_seed(
        seed=int(record["seed"]),
        fixture_kind=str(record["fixture_kind"]),
        events=list(record["events"]),
        stage_summary=dict(record.get("stage_summary", {})),
    )
    if rebuilt != record:
        raise ValueError("overlap seed aggregate drift")


def aggregate_raw(target: dict[str, Any], seed_records: list[dict[str, Any]]) -> dict[str, Any]:
    seeds = [int(value) for value in target["seeds"]]
    if [int(record["seed"]) for record in seed_records] != seeds:
        raise ValueError("overlap raw seed order/identity drift")
    fixture_kind = str(target["fixture_kind"])
    for record in seed_records:
        validate_seed_record(record)
        if record["fixture_kind"] != fixture_kind:
            raise ValueError("overlap raw fixture-kind drift")
    raw: dict[str, Any] = {
        "schema": RAW_SCHEMA,
        "target_sha256": str(target["canonical_sha256"]),
        "identity_kind": str(target["identity_kind"]),
        "fixture_kind": fixture_kind,
        "source_count": len(seed_records),
        "world_steps_per_source": int(target["phase_steps_per_source"]),
        "total_world_steps": len(seed_records) * int(target["phase_steps_per_source"]),
        "independent_unit_count": sum(int(record["independent_unit_count"]) for record in seed_records),
        "token_address_source_seed_count": sum(bool(record["token_address_ingress_any"]) for record in seed_records),
        "sender_float_nonzero_source_seed_count": sum(
            bool(record["same_packet_sender_float_nonzero_any"]) for record in seed_records
        ),
        "sender_float_address_overlap_seed_count": sum(
            bool(record["same_packet_sender_float_address_overlap_any"]) for record in seed_records
        ),
        "quantized_payload_nonzero_source_seed_count": sum(
            bool(record["same_packet_quantized_payload_nonzero_any"]) for record in seed_records
        ),
        "quantized_payload_address_overlap_seed_count": sum(
            bool(record["same_packet_quantized_payload_address_overlap_any"]) for record in seed_records
        ),
        "quantization_erased_address_overlap_seed_count": sum(
            bool(record["same_packet_quantization_erased_address_overlap_any"]) for record in seed_records
        ),
        "ingress_event_count": sum(int(record["ingress_event_count"]) for record in seed_records),
        "token_address_source_event_count": sum(
            int(record["token_address_source_event_count"]) for record in seed_records
        ),
        "seed_records": seed_records,
        "scientific_assessment_performed": False,
        "zero_sparse_broad_classification_performed": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    if raw["independent_unit_count"] != len(seed_records):
        raise ValueError("overlap raw independent-unit count drift")
    if raw["total_world_steps"] != int(target["maximum_total_world_steps"]):
        raise ValueError("overlap raw world-step budget drift")
    raw["canonical_sha256"] = canonical_sha256(raw)
    return raw


def build_target(
    *,
    identity_kind: str,
    fixture_kind: str,
    seeds: Iterable[int],
    result_root: Path,
    log_root: Path,
    source_paths: Iterable[Path],
    fresh_identity_selected: bool,
) -> dict[str, Any]:
    normalized_seeds = [int(seed) for seed in seeds]
    if not normalized_seeds or len(normalized_seeds) != len(set(normalized_seeds)):
        raise ValueError("overlap target seeds must be nonempty and unique")
    if identity_kind not in IDENTITY_KINDS:
        raise ValueError("overlap target identity kind invalid")
    if identity_kind == HISTORICAL_IDENTITY_KIND:
        if normalized_seeds != [DEVELOPMENT_SEED] or fresh_identity_selected:
            raise ValueError("historical development target identity drift")
    if identity_kind == FRESH_IDENTITY_KIND:
        if len(normalized_seeds) != FUTURE_FORMAL_SOURCE_COUNT or not fresh_identity_selected:
            raise ValueError("fresh formal target must freeze32 selected identities")
    if identity_kind == CONTROLLED_IDENTITY_KIND and fixture_kind != CONTROLLED_FIXTURE_KIND:
        raise ValueError("controlled target requires controlled fixture kind")
    sources = []
    for path in source_paths:
        resolved = Path(path).resolve()
        try:
            relative = resolved.relative_to(PROJECT).as_posix()
        except ValueError as exc:
            raise ValueError("overlap frozen source must stay inside project root") from exc
        sources.append({"path": relative, "sha256": file_sha256(resolved)})
    unsigned: dict[str, Any] = {
        "schema": TARGET_SCHEMA,
        "identity_kind": identity_kind,
        "fixture_kind": fixture_kind,
        "seeds": normalized_seeds,
        "source_count": len(normalized_seeds),
        "phase_steps_per_source": PHASE_STEPS_PER_SOURCE,
        "maximum_total_world_steps": len(normalized_seeds) * PHASE_STEPS_PER_SOURCE,
        "independent_unit": "FULL_EXACT_F1_WORLD_SEED_TRAJECTORY",
        "breadth_floor": BREADTH_FLOOR,
        "result_root": str(Path(result_root).resolve()),
        "log_root": str(Path(log_root).resolve()),
        "fresh_identity_selected": bool(fresh_identity_selected),
        "raw_runner_classifies_zero_sparse_broad": False,
        "source_identity": sources,
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(path: Path, *, require_output_absent: bool) -> dict[str, Any]:
    target = json.loads(Path(path).read_text())
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("overlap target schema drift")
    frozen = str(target.get("canonical_sha256", ""))
    unsigned = dict(target)
    unsigned.pop("canonical_sha256", None)
    if canonical_sha256(unsigned) != frozen:
        raise ValueError("overlap target canonical drift")
    if int(target["source_count"]) != len(target["seeds"]):
        raise ValueError("overlap target source count drift")
    if int(target["phase_steps_per_source"]) != PHASE_STEPS_PER_SOURCE:
        raise ValueError("overlap target exact192 horizon drift")
    if int(target["maximum_total_world_steps"]) != len(target["seeds"]) * PHASE_STEPS_PER_SOURCE:
        raise ValueError("overlap target world-step budget drift")
    if int(target["breadth_floor"]) != BREADTH_FLOOR:
        raise ValueError("overlap target breadth floor drift")
    if bool(target.get("raw_runner_classifies_zero_sparse_broad")):
        raise ValueError("overlap raw runner cannot own scientific classification")
    identity_kind = str(target["identity_kind"])
    if identity_kind not in IDENTITY_KINDS:
        raise ValueError("overlap target identity kind drift")
    if identity_kind == HISTORICAL_IDENTITY_KIND and (
        [int(seed) for seed in target["seeds"]] != [DEVELOPMENT_SEED]
        or bool(target["fresh_identity_selected"])
    ):
        raise ValueError("overlap historical target drift")
    if identity_kind == FRESH_IDENTITY_KIND and (
        len(target["seeds"]) != FUTURE_FORMAL_SOURCE_COUNT
        or not bool(target["fresh_identity_selected"])
    ):
        raise ValueError("overlap fresh target identity drift")
    for entry in target["source_identity"]:
        raw = Path(entry["path"])
        if raw.is_absolute():
            raise ValueError("overlap frozen source path must be project-relative")
        source = (PROJECT / raw).resolve()
        try:
            source.relative_to(PROJECT)
        except ValueError as exc:
            raise ValueError("overlap frozen source escapes project root") from exc
        if not source.is_file() or file_sha256(source) != entry["sha256"]:
            raise ValueError(f"overlap frozen source drift: {raw}")
    result_root = Path(target["result_root"]).resolve()
    log_root = Path(target["log_root"]).resolve()
    if require_output_absent and (result_root.exists() or log_root.exists()):
        raise FileExistsError("overlap single-use result/log root already exists")
    return target
