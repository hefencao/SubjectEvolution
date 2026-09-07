from __future__ import annotations

import hashlib
import json
from typing import Any

DEVELOPMENT_SEED = 755001
PHASE_STEPS = 192
NATURAL_FIXTURE_KIND = "NATURAL_F1"
CONTROLLED_FIXTURE_KIND = "CONTROLLED_SERIALIZATION_FIXTURE"
EVENT_SCHEMA = "se-natural-horizontal-token-content-effect-event-v1"
SEED_SCHEMA = "se-natural-horizontal-token-content-effect-seed-v1"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def normalize_event(value: dict[str, Any]) -> dict[str, Any]:
    event = dict(value)
    if event.get("schema") != EVENT_SCHEMA:
        raise ValueError("token-content effect event schema mismatch")
    if event.get("fixture_kind") not in {NATURAL_FIXTURE_KIND, CONTROLLED_FIXTURE_KIND}:
        raise ValueError("unknown effect event fixture kind")
    if not bool(event.get("token_address", False)):
        raise ValueError("token-content effect event requires token-address source")
    followup = str(event.get("followup_status"))
    if followup not in {"AVAILABLE", "RIGHT_CENSORED"}:
        raise ValueError("invalid followup status")
    positive = event.get("primary_effect_positive")
    if followup == "RIGHT_CENSORED":
        if positive is not None:
            raise ValueError("right-censored event cannot carry an effect outcome")
        if event.get("followup_tick") is not None:
            raise ValueError("right-censored event cannot carry a followup tick")
    else:
        if not isinstance(positive, bool):
            raise ValueError("available followup requires boolean effect outcome")
        if event.get("followup_tick") is None:
            raise ValueError("available followup requires followup tick")
        if int(event["followup_tick"]) != int(event["source_tick"]) + 1:
            raise ValueError("effect followup must be immediate next world tick")
    event["source_id"] = int(event["source_id"])
    event["source_tick"] = int(event["source_tick"])
    event["entity_id"] = int(event["entity_id"])
    event["content_active"] = bool(event.get("content_active", False))
    event["right_censored"] = followup == "RIGHT_CENSORED"
    return event


def aggregate_seed(*, seed: int, events: list[dict[str, Any]], fixture_kind: str) -> dict[str, Any]:
    normalized = [normalize_event(event) for event in events]
    if any(event["fixture_kind"] != fixture_kind for event in normalized):
        raise ValueError("seed fixture kind differs from event fixture kind")
    evaluable = [event for event in normalized if event["followup_status"] == "AVAILABLE"]
    positive = [event for event in evaluable if event["primary_effect_positive"] is True]
    if not normalized:
        status = "SOURCE_ABSENT"
    elif not evaluable:
        status = "SOURCE_PRESENT_RIGHT_CENSORED_ONLY"
    elif positive:
        status = "EVALUABLE_EFFECT_PRESENT"
    else:
        status = "EVALUABLE_NO_EFFECT"
    record: dict[str, Any] = {
        "schema": SEED_SCHEMA,
        "fixture_kind": fixture_kind,
        "seed": int(seed),
        "independent_unit_count": 1,
        "source_event_count": len(normalized),
        "evaluable_event_count": len(evaluable),
        "right_censored_event_count": len(normalized) - len(evaluable),
        "positive_event_count": len(positive),
        "seed_source_support": bool(normalized),
        "seed_evaluable_support": bool(evaluable),
        "seed_effect_support": bool(positive),
        "seed_status": status,
        "events": normalized,
    }
    record["record_sha256"] = canonical_sha256(record)
    return record


def controlled_event(
    *,
    source_id: int,
    source_tick: int,
    entity_id: int,
    followup: bool,
    positive: bool | None,
    content_active: bool = True,
) -> dict[str, Any]:
    return normalize_event({
        "schema": EVENT_SCHEMA,
        "fixture_kind": CONTROLLED_FIXTURE_KIND,
        "source_id": int(source_id),
        "source_tick": int(source_tick),
        "entity_id": int(entity_id),
        "token_address": True,
        "content_active": bool(content_active),
        "followup_status": "AVAILABLE" if followup else "RIGHT_CENSORED",
        "followup_tick": int(source_tick) + 1 if followup else None,
        "primary_effect_positive": positive if followup else None,
        "primary_non_direct_max_delta": 0.125 if (followup and positive) else (0.0 if followup else None),
        "action_potential_max_delta": 0.25 if followup else None,
    })
