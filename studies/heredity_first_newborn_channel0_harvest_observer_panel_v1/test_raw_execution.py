import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def test_tracked_raw_closeout_contract() -> None:
    raw = json.loads((HERE / "raw_execution.json").read_text())
    canonical = raw.pop("canonical_sha256")
    encoded = json.dumps(
        raw, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()
    assert hashlib.sha256(encoded).hexdigest() == canonical
    assert canonical == "efa3298b71e0f4135e1e81a113742a21fb0b21f004123d7eb9753ce14e6772f2"
    assert raw["target_sha256"] == "15a1c3f269ab7681ea6d9e4da22e9ed52f3b5e1c1dce30bb9514acdb0ce38901"
    assert raw["execution_sha256"] == "5bc536f385884b852a91d36326f7eb4bff61869c20c28d3b03d7c0d831162769"
    assert raw["source_count"] == raw["final_count"] == 32
    assert raw["partial_count"] == 0
    assert raw["failure_file_present"] is False
    assert raw["single_cli_invocation"] is True
    assert raw["automatic_resume_rerun_overwrite"] is False
    assert raw["all_source_identity_exact"] is True
    assert raw["all_T_frozen_exact"] is True
    assert raw["all_branch_record_count24"] is True
    assert raw["all_raw_unassessed"] is True
    assert raw["harvest_event_total_raw_only"] == 122
    assert raw["scientific_assessment_performed"] is False
