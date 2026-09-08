from __future__ import annotations

import json

from studies.knowledge_compositional_donor_bidirectional_function_address_sequential_accumulation_v1.preflight import (
    OUT,
    canonical_sha256,
    validate_preflight,
)


def test_frozen_preflight_artifact() -> None:
    value = json.loads(OUT.read_text(encoding="utf-8"))
    body = dict(value)
    expected = body.pop("canonical_sha256")
    assert canonical_sha256(body) == expected
    validate_preflight(value)
    assert value["aggregate"]["function_first"]["native_write_descendants"] > 0
    assert value["aggregate"]["correspondence_first"]["native_write_descendants"] > 0
