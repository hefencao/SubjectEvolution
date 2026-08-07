from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from se.cfg import load_config
from se.experiments.subject_vm_communication_causal_c4b import (
    Parameters,
    _balanced_opposite_donor_indices,
    _cue_values,
    _run_arm,
)
from se.experiments.subject_vm_short_paired_study import _canonical_sha256


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs" / "mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
TARGET = ROOT / "protocols" / "targets" / "subject_vm_communication_causal_c4b_v1.json"


def test_balanced_opposite_control_preserves_multiset_and_breaks_every_sender() -> None:
    p = Parameters()
    cues = _cue_values(15041, p.pairs, p)
    donor = _balanced_opposite_donor_indices(cues, p)
    roots = cues[donor]
    assert np.array_equal(np.sort(donor), np.arange(p.pairs))
    assert np.all((roots > p.receiver_threshold) != (cues > p.receiver_threshold))
    assert np.array_equal(np.sort(roots), np.sort(cues))


def test_c4b_control_preserves_sender_projection_cost_and_uses_identity_recall(tmp_path: Path) -> None:
    base = load_config(CONFIG)
    p = Parameters()
    intact = _run_arm(base, 15041, "sender-only-asymmetric", "intact-communication", p, tmp_path)
    opposite = _run_arm(base, 15041, "sender-only-asymmetric", "balanced-opposite-content-equal-cost", p, tmp_path)
    assert intact["projection_cost_units"] == opposite["projection_cost_units"] == p.pairs * p.active_path_cost_units
    assert np.isclose(intact["projection_energy"], opposite["projection_energy"])
    assert all(mode == "identity" for mode in opposite["recall_content_modes"])
    own = np.asarray(opposite["own_cues"])
    roots = np.asarray(opposite["root_content_values"])
    assert np.array_equal(np.sort(roots), np.sort(own))
    assert np.all((roots > p.receiver_threshold) != (own > p.receiver_threshold))


def test_c4b_target_is_frozen_and_does_not_use_c4_v1_for_pass_fail() -> None:
    payload = json.loads(TARGET.read_text())
    recorded = payload.pop("registry_sha256")
    assert recorded == _canonical_sha256(payload)
    assert payload["seed_panel"] == [15041, 15042, 15043, 15044, 15045, 15046]
    assert payload["predecessor_c4_v1"]["observations_used_for_c4b_pass_fail"] is False
    assert payload["balanced_opposite_control_contract"]["content_multiset_preserved_exactly"] is True
    assert payload["balanced_opposite_control_contract"]["sender_own_cue_mapping_broken_for_every_pair"] is True
    assert payload["forbidden"]["outcome_driven_threshold_or_carrier_tuning"] is True


def test_c4_v1_failure_and_c4b_formal_result_are_frozen() -> None:
    v1 = json.loads((ROOT / "tests/fixtures/subject_vm_communication_causal_c4_v1.json").read_text())
    v2 = json.loads((ROOT / "tests/fixtures/subject_vm_communication_causal_c4b_v1.json").read_text())
    d1 = json.loads((ROOT / "protocols/decisions/subject_vm_communication_causal_c4_v1.json").read_text())
    d2 = json.loads((ROOT / "protocols/decisions/subject_vm_communication_causal_c4b_v1.json").read_text())
    for decision in (d1, d2):
        unsigned = dict(decision)
        recorded = unsigned.pop("decision_sha256")
        assert recorded == _canonical_sha256(unsigned)
    assert d1["study_sha256"] == v1["study_sha256"]
    assert d1["assessment_sha256"] == v1["assessment_sha256"]
    assert d2["study_sha256"] == v2["study_sha256"]
    assert d2["assessment_sha256"] == v2["assessment_sha256"]
    assert v1["passed"] is False
    assert v1["authorized_claims"] == []
    assert v1["observed_evidence_not_qualified"]["generic_shuffle_manipulation_sufficient"] is False
    assert v2["passed"] is True
    assert v2["controlled_communication_mechanism_qualified"] is True
    assert v2["ecological_communication_factorial_authorized"] is True
    assert v2["language_claim_authorized"] is False

    epoch = json.loads((ROOT / "protocols/epochs/subject_graph_vm_v1.json").read_text())
    assert epoch["status"] == "communication-c5r-replicated-c7-target-selection-qualified-c8-preregistration-next"
    c4 = epoch["subject_vm_communication_c4_v1_failure_contract"]
    c4b = epoch["subject_vm_communication_c4b_contract"]
    assert c4["controlled_communication_mechanism_qualified"] is False
    assert c4["generic_shuffle_manipulation_sufficient"] is False
    assert c4b["controlled_communication_mechanism_qualified"] is True
    assert c4b["ecological_communication_factorial_authorized"] is True
    assert c4b["language_claim_authorized"] is False
