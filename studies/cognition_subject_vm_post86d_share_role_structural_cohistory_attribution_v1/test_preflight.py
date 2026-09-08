from __future__ import annotations

import json
from pathlib import Path

from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight


def test_v0850_frozen_structural_cohistory_attribution_is_exact() -> None:
    actual = preflight.build_preflight()
    preflight.validate_preflight(actual)
    frozen = json.loads((Path(__file__).resolve().parent / "preflight.json").read_text(encoding="utf-8"))
    assert actual == frozen
