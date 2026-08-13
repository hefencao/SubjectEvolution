from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_short_paired_study import _canonical_sha256

ROOT = Path(__file__).resolve().parents[1]


def _load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_formal_receiver_assessment_is_qualified_and_bounded() -> None:
    value = _load("tests/fixtures/subject_vm_communication_receiver_c1_v1.json")
    assert value["passed"] is True
    assert value["status"] == (
        "qualified-neutral-signal-receiver-event-seam-and-legacy-adapter"
    )
    assert value["identity_contract"]["passed"] is True
    assert value["transport_provenance_contract"]["passed"] is True
    assert value["legacy_adapter_contract"]["passed"] is True
    assert value["subject_graph_emission_mapping_qualified"] is False
    assert value["sender_energy_cost_qualified"] is False
    assert value["communication_factorial_authorized"] is False


def test_receiver_target_and_decision_are_canonical() -> None:
    target = _load("protocols/targets/subject_vm_communication_receiver_c1_v1.json")
    unsigned = dict(target)
    recorded = unsigned.pop("registry_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert target["layers"]["C1_neutral_receiver_event_seam"] == "qualified"
    assert target["layers"]["C2_legacy_three_channel_adapter"] == "qualified"
    assert target["layers"]["C3_evolvable_sender_projection"] == "not-implemented"
    assert target["communication_factorial_authorized"] is False
    fixture = _load("tests/fixtures/subject_vm_communication_receiver_c1_v1.json")
    assert target["evidence_identity"]["study_sha256"] == fixture["study_sha256"]
    assert target["evidence_identity"]["assessment_sha256"] == fixture["assessment_sha256"]

    decision = _load("protocols/decisions/subject_vm_communication_receiver_c1_v1.json")
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["neutral_receiver_event_seam_qualified"] is True
    assert decision["legacy_adapter_qualified"] is True
    assert decision["subject_graph_emission_mapping_qualified"] is False
    assert decision["structured_sensory_ingress_authorized"] is False
    assert decision["target_registry_sha256"] == target["registry_sha256"]
    assert decision["assessment_sha256"] == fixture["assessment_sha256"]


def test_epoch_freezes_receiver_seam_without_promoting_communication_factorial() -> None:
    epoch = _load("protocols/epochs/subject_graph_vm_v1.json")
    contract = epoch["subject_vm_communication_receiver_c1_contract"]
    assert contract["neutral_receiver_event_seam_qualified"] is True
    assert contract["legacy_three_channel_adapter_qualified"] is True
    assert contract["legacy_subject_vm_input_port_schema_changed"] is False
    assert contract["event_metadata_action_owner"] is False
    assert contract["subject_graph_emission_mapping_qualified"] is False
    assert contract["communication_factorial_authorized"] is False
    assert contract["structured_sensory_ingress_authorized"] is False


def test_receiver_docs_keep_structural_transfer_as_future_adapter_only() -> None:
    arch = (ROOT / "docs/ARCHITECTURE.md").read_text(encoding="utf-8")
    thought = (ROOT / "docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md").read_text(
        encoding="utf-8"
    )
    assert "physical direct message → ReceivedSignalEventBatch → legacy 3-channel adapter" in arch
    assert "未来 ST-0/structured sensory ingress" in thought
    # Current sender/receiver implementation belongs to architecture/VM; research contract does not duplicate COMM result history.
    assert "历史 COMM-Cx 资格只在 `docs/results/`" in thought
    assert "COMM-C3 已在统一 Subject Graph 节点上增加" not in thought
