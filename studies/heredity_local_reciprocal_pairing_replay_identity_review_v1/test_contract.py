from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
V1 = ROOT / "studies/heredity_local_reciprocal_pairing_ancestry_fitness_v1"


def test_review_preserves_v1_frozen_target_and_runner_identity() -> None:
    target = json.loads((V1 / "target.json").read_text(encoding="utf-8"))
    assert target["canonical_sha256"] == "8ae409936a838918e96ffeb5fe718676c1410e1deb3274050678100a9c76a7c2"
    assert hashlib.sha256((V1 / "target.json").read_bytes()).hexdigest() == "ffd1b2fe12eb68a3f0559a5b525e68496589a684f91d0010aac056e00130ecbe"
    identities = {item["path"]: item["sha256"] for item in target["source_identity"]}
    assert identities["studies/heredity_local_reciprocal_pairing_ancestry_fitness_v1/run_panel.py"] == hashlib.sha256((V1 / "run_panel.py").read_bytes()).hexdigest()
    assert len(identities) == 25


def test_review_routes_only_to_v2_repair_without_fresh_execution() -> None:
    review = json.loads((STUDY / "review.json").read_text(encoding="utf-8"))
    assert review["fresh_406_scientific_sources_executed"] == 0
    assert review["v1_formal_result_root_created"] is False
    assert review["mechanical_checks"]["v1_raw_pickle_full_state_sha_exact"] is False
    parity = review["checkpoint_authoritative_comparator"]
    assert parity["owner"] == "src/se/analysis/parity.py::_semantic_leaves"
    assert parity["scout_leaf_count"] == parity["replay_leaf_count"] == 6577
    assert parity["mismatch_count"] == 0
    disposition = review["disposition"]
    assert disposition["v1_target"] == "RETIRED_UNEXECUTED_INVALID_FOR_EXECUTION"
    assert disposition["shared_runtime_repair_required"] is False
    assert disposition["v2_study_local_comparator_repair_admitted"] is True
    assert disposition["unexecuted_406_panel_carry_forward_admitted"] is True
    assert disposition["science_contract_changed"] is False
    assert disposition["selection_qualification"] is False
    assert disposition["V7_authorized"] is False
