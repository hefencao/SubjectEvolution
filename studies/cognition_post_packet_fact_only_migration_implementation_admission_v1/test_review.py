from __future__ import annotations
import json
from pathlib import Path
import review

STUDY = Path(__file__).resolve().parent


def test_rebuild_exact_and_all_source_facts_pass() -> None:
    d = review.build_review()
    assert d == json.loads((STUDY / "review.json").read_text(encoding="utf-8"))
    assert d["source_fact_passed"] == d["source_fact_total"] == 16
    assert all(d["source_facts"].values())


def test_version_and_runtime_schema_epoch_are_explicit() -> None:
    d = review.build_review()["admission_contract"]
    assert d["engineering_version_from"] == "0.285.0"
    assert d["engineering_version_to"] == "0.286.0"
    assert d["runtime_schema_from"] == "se-subject-vm-runtime-v28"
    assert d["runtime_schema_to"] == "se-subject-vm-runtime-v29"
    assert d["legacy_runtime_v28_restore_required"] is True
    assert d["legacy_missing_event_address_restores_zero_tick_minus_one"] is True


def test_admitted_profile_is_86d_plus_separate_packet_suffix_and_five_arguments() -> None:
    d = review.build_review()["admission_contract"]
    assert d["production_fact_width"] == 86
    assert d["production_argument_ports"] == [16,17,18,22,23]
    assert d["active_packet_combined_width"] == 111
    assert d["legacy_462_schema_retained_as_explicit_compatibility_surface"] is True


def test_exact_event_address_is_structural_and_no_new_owner_is_admitted() -> None:
    d = review.build_review()["implementation_scope"]
    assert "already-owned ObjectiveItem source ThoughtEvent id/tick" in d["working_set_binding"]
    assert "never neural float or similarity input" in d["recall_request_contract"]
    assert "without cosine ranking or fallback" in d["shared_recall_contract"]


def test_packet_addressability_and_reservoir_stay_out_of_this_epoch() -> None:
    blocked = " ".join(review.build_review()["explicit_exclusions"])
    assert "no epistemic input descriptor/addressability repair" in blocked
    assert "no stored packet reservoir readback" in blocked
    assert "no packet evidence relabeling as Objective-Fact truth" in blocked


def test_acceptance_requires_focused_checkpoint_compat_and_full() -> None:
    d = review.build_review()
    checks = " ".join(d["required_focused_acceptance"])
    assert "v29 round-trip" in checks
    assert "v28/missing-field compatibility" in checks
    assert "legacy462" in checks
    assert "CPU/GPU" in checks
    assert d["admission_contract"]["bounded_full_required"] is True


def test_decision_admits_fresh_from_main_implementation_only() -> None:
    d = review.build_review()["decision"]
    assert d["admitted"] is True
    assert d["next"] == review.NEXT
    assert d["implementation_must_start_from_current_main"] is True
    assert d["dirty_wip_resume_authorized"] is False
    assert d["fresh_science_authorized"] is False
    assert d["selection_V7_authorized"] is False
