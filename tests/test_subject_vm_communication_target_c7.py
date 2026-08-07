from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path

import numpy as np

from se.analysis.subject_vm_communication_target_c7 import assess
from se.cfg import SIGNAL_TARGET_SELECTION_SUBJECT_VM_SCHEMA, load_config, validate_config
from se.experiments.subject_vm_communication_target_c7 import (
    Parameters,
    _configured,
    _load_target,
)
from se.subject_vm.runtime import RUNTIME_SCHEMA_V14, SubjectVMRuntime

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols" / "targets" / "subject_vm_communication_target_c7_v1.json"
STUDY = ROOT / "tests" / "fixtures" / "subject_vm_communication_target_c7_study_v1.json"
ASSESSMENT = ROOT / "tests" / "fixtures" / "subject_vm_communication_target_c7_v1.json"
BASE = ROOT / "configs" / "mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"


def test_c7_target_binds_c5r_and_c6b_without_reusing_c5r_observations() -> None:
    target = _load_target(TARGET)
    assert target["seed_panel"] == [15401, 15402, 15403, 15404, 15405, 15406]
    assert target["dependencies"]["c5r_decision"]["replication_qualified"] is True
    assert target["candidate_contract"]["partner_samples"] == 4
    assert target["candidate_contract"]["candidate_discovery_changed"] is False
    assert target["forbidden"]["claim_evolved_communication_before_ecological_selection_study"] is True


def test_c7_config_uses_independent_target_projection_and_unchanged_candidate_width() -> None:
    base = load_config(BASE)
    cfg = _configured(base, 15401, Parameters())
    validate_config(cfg)
    assert cfg.information.signal_target_selection_schema == SIGNAL_TARGET_SELECTION_SUBJECT_VM_SCHEMA
    assert cfg.subject_vm.signal_target_projection.enabled is True
    assert cfg.subject_vm.signal_target_projection.target_width == base.policy.partner_samples == 4
    assert cfg.subject_vm.signal_target_projection.physical_cost.enabled is True
    assert cfg.subject_vm.signal_projection.carrier_width == 3


def test_c7_formal_study_reassesses_exactly() -> None:
    fixture = json.loads(ASSESSMENT.read_text())
    replay = assess(STUDY, TARGET)
    assert replay == fixture
    assert fixture["passed"] is True
    assert fixture["passed_seed_count"] == 6
    assert fixture["ownership_contract"]["receiver_target_selection_subject_owned"] is True
    assert fixture["ownership_contract"]["carrier_projection_independent_from_target_projection"] is True
    assert fixture["evolved_communication_ecological_experiment_authorized"] is True


def test_c7_runtime_checkpoint_restores_pre_target_projection_v14_with_disabled_defaults() -> None:
    base = load_config(BASE)
    cfg = base.subject_vm
    active = np.arange(4, dtype=np.int32)
    entity_ids = np.arange(1001, 1009, dtype=np.uint64)
    subject_ids = np.arange(2001, 2009, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg, entity_capacity=8, active_rows=active, entity_ids=entity_ids, subject_ids=subject_ids
    )
    payload = runtime.snapshot_state()
    assert payload is not None
    payload["schema"] = RUNTIME_SCHEMA_V14
    payload.pop("signal_target_projection_accounting", None)
    payload["storage"]["schema"] = "se-subject-vm-storage-v6"
    payload["storage"].pop("node_target_port", None)
    payload["storage"].pop("node_target_gate", None)
    alive = np.zeros(8, dtype=bool); alive[active] = True
    restored = SubjectVMRuntime.restore(
        cfg, entity_capacity=8, payload=payload, alive=alive,
        entity_ids=entity_ids, subject_ids=subject_ids,
    )
    assert restored.signal_target_projection_enabled is False
    assert restored.signal_target_projection_accounting.projection_calls == 0
    assert restored.storage is not None
    assert np.all(restored.storage.node_target_port[active] == -1)
    assert np.all(restored.storage.node_target_gate[active] == 0.0)


def test_c7_decision_does_not_claim_evolved_communication() -> None:
    decision = json.loads((ROOT / "protocols" / "decisions" / "subject_vm_communication_target_c7_v1.json").read_text())
    assert decision["receiver_target_selection_subject_owned"] is True
    assert decision["evolved_communication_claim_authorized"] is False
    assert decision["evolved_communication_ecological_experiment_preregistration_authorized"] is True


def test_epoch_advances_only_to_c8_preregistration_not_evolved_communication_claim() -> None:
    epoch = json.loads((ROOT / "protocols" / "epochs" / "subject_graph_vm_v1.json").read_text())
    status = "communication-c5r-replicated-c7-target-selection-qualified-c8-preregistration-next"
    assert epoch["status"] == status
    assert epoch["current_stage"] == status
    c5 = epoch["subject_vm_communication_c5_contract"]
    assert c5["independent_replication_result_available"] is True
    assert c5["fixed_instrument_ecological_bridge_independently_replicated"] is True
    c7 = epoch["subject_vm_communication_c7_contract"]
    assert c7["receiver_target_selection_subject_owned"] is True
    assert c7["evolved_communication_claim_authorized"] is False
    assert c7["evolved_communication_ecological_experiment_preregistration_authorized"] is True
