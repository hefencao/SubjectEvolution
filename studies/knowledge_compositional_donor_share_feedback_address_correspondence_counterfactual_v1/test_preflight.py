from __future__ import annotations

import json

from studies.knowledge_compositional_donor_share_feedback_address_correspondence_counterfactual_v1.preflight import (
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
    assert value["aggregate"]["native_write_children"] == 0
    assert value["aggregate"]["remap_write_children"] == 2
