from __future__ import annotations

import json
from pathlib import Path

from studies.cognition_structured_operation_field_readout_preflight_v1.preflight import build_preflight, validate_preflight

HERE = Path(__file__).resolve().parent


def test_preflight_reproducible_and_closed() -> None:
    tracked = json.loads((HERE / "preflight.json").read_text(encoding="utf-8"))
    rebuilt = build_preflight()
    validate_preflight(rebuilt)
    assert tracked == rebuilt
    assert tracked["source_fact_passed"] == tracked["source_fact_total"]
    assert tracked["contract_passed"] == tracked["contract_total"]
    assert tracked["reference_preflight"]["selected_stable_id"] == tracked["reference_preflight"]["selected_stable_id_after_permutation"]
    assert tracked["reference_preflight"]["uncanonicalized_inverse_cdf_counterexample"] is not None
    assert tracked["performance"]["full_graph_reruns_per_option"] == 0
    assert tracked["next_component"] == "REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SHARED_MECHANISM_ADMISSION_SOURCE_FIRST"
