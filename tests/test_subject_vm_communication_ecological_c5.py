from __future__ import annotations

import json
from pathlib import Path
import warnings

from se.analysis.subject_vm_communication_ecological_c5 import assess
from se.experiments.subject_vm_communication_causal_c4 import CONDITIONS
from se.experiments.subject_vm_communication_causal_c4b import ARMS
from se.experiments.subject_vm_communication_ecological_c5 import (
    BRANCH_SCHEMA,
    SEEDS,
    SOURCE_SCHEMA,
    STUDY_SCHEMA,
    Parameters,
    _build_pair_reservoirs,
    _canonical_sha256,
    _sha256_file,
    _stable_hash,
    assemble_study,
    expected_shards,
    load_target,
    run_smoke,
    shard_status,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols" / "targets" / "subject_vm_communication_ecological_c5_v1.json"


def test_c5_target_is_frozen_local_only_and_does_not_claim_language() -> None:
    payload = load_target(TARGET)
    assert payload["registry_sha256"] == "960d4471b4addc0f95b8afc88aa2c13892732067b64823341a48547d5e6a57f6"
    assert payload["seed_panel"] == list(SEEDS)
    assert payload["source_contract"]["initial_population"] == 256
    assert payload["source_contract"]["minimum_common_pair_support"] == 8
    assert payload["execution"]["large_or_long_panel_run_location"] == "user-local"
    assert payload["execution"]["remote_formal_run_authorized"] is False
    assert payload["formal_result_available"] is False
    assert payload["forbidden"]["language_claim"] is True
    assert payload["forbidden"]["structured_ingress_or_st0"] is True


def test_c5_pair_reservoir_partition_is_result_independent_and_warning_free() -> None:
    p = Parameters()
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        assert _stable_hash(15101, 17) == _stable_hash(15101, 17)
        reservoirs, background = _build_pair_reservoirs(
            __import__("numpy").arange(1, 257, dtype=__import__("numpy").uint64), 15101, p
        )
    assert len(reservoirs) == 24
    assert all(len(item["lineage_ids"]) == 10 for item in reservoirs)
    registered = [lineage for item in reservoirs for lineage in item["lineage_ids"]]
    assert len(registered) == 240
    assert len(set(registered)) == 240
    assert len(background) == 16
    assert set(registered).isdisjoint(background)
    assert sorted(item["pair_slot"] for item in reservoirs if item["role"] == "sender") == list(range(12))
    assert sorted(item["pair_slot"] for item in reservoirs if item["role"] == "receiver") == list(range(12))


def test_c5_smoke_uses_256_founder_source_and_is_nonformal(tmp_path: Path) -> None:
    result = run_smoke(TARGET, tmp_path / "smoke", overwrite=True)
    assert result["formal_evidence"] is False
    assert result["source_initial_alive"] == 256
    assert result["registered_pair_slots"] == 12
    assert result["completed_pair_counts"] == [12, 12]
    assert result["correct_counts"] == [12, 12]
    assert result["task_sender_energy_debit_total"] > 0.0
    assert result["task_receiver_integrity_damage_total"] == 0.0


def _metrics(*, damage: float, energy: float) -> dict:
    return {
        "tick": 481,
        "alive": 256,
        "alive_fraction_to_initial": 1.0,
        "births_total": 256,
        "deaths_total": 256,
        "cumulative_births_per_initial": 1.0,
        "living_descendants_per_initial": 0.8,
        "mean_generation": 1.2,
        "max_generation": 3,
        "founder_alive_fraction": 0.2,
        "descendant_alive_fraction": 0.8,
        "energy_mean": 0.8,
        "energy_min": 0.2,
        "structure_cost_counts": {"0": 256},
        "integrity_sum": 240.0,
        "integrity_mean": 0.9375,
        "energy_sum": 204.8,
        "harvested_resources": [1.0, 2.0, 3.0, 4.0],
        "requested_harvest_resources": [2.0, 3.0, 4.0, 5.0],
        "task_completed_total": 84,
        "task_correct_total": int(84 - damage / 0.75),
        "task_receiver_integrity_damage_total": damage,
        "task_sender_energy_debit_total": energy,
    }


def _checkpoint(relative_tick: int) -> dict:
    absolute = relative_tick + 1
    # Values satisfy every frozen T14 checkpoint threshold.
    return {
        **_metrics(damage=0.0, energy=0.0),
        "tick": absolute,
        "relative_tick": relative_tick,
        "task_completed_total": 0,
        "task_correct_total": 0,
    }


def _source(seed: int, target_sha: str | None = None) -> dict:
    reservoirs = []
    lineage = 1
    for slot in range(24):
        role = "sender" if slot < 12 else "receiver"
        pair_slot = slot if role == "sender" else slot - 12
        ids = list(range(lineage, lineage + 10))
        lineage += 10
        reservoirs.append({"slot": slot, "role": role, "pair_slot": pair_slot, "lineage_ids": ids})
    source = {
        "schema": SOURCE_SCHEMA,
        "project_version": "0.193.0",
        "target_registry_sha256": target_sha,
        "source_registry_input_verification_sha256": "synthetic",
        "seed": seed,
        "source_tick": 1,
        "initial_alive": 256,
        "initial_births": 0,
        "initial_deaths": 0,
        "initial_harvested_resources": [0.0] * 4,
        "initial_requested_resources": [0.0] * 4,
        "checkpoint": f"sources/seed_{seed}/shared_source.sechk",
        "checkpoint_file_sha256": "synthetic",
        "reservoirs": reservoirs,
        "background_lineages": list(range(241, 257)),
        "reservoir_assignment_result_independent": True,
        "resource_or_lineage_feedback_used": False,
    }
    source["source_record_sha256"] = _canonical_sha256(source)
    return source


def _branch(seed: int, condition: str, arm: str, source_sha: str, target_sha: str | None = None) -> dict:
    if condition == "receiver-current-visible" or arm == "intact-communication":
        correct_slots = set(range(12))
    elif arm == "balanced-opposite-content-equal-cost":
        correct_slots = set()
    else:
        correct_slots = set(range(6))
    debit = 0.02 if arm != "no-direct-communication-no-projection-cost" else 0.01
    episodes = []
    damage_total = 0.0
    energy_total = 0.0
    correct_total = 0
    for task_index, relative_tick in enumerate((64, 128, 192, 256, 320, 384, 448)):
        outcomes = []
        for slot in range(12):
            correct = slot in correct_slots
            damage = 0.0 if correct else 0.75
            outcomes.append({
                "pair_slot": slot,
                "sender_entity_id": 1000 + slot,
                "sender_lineage_id": 1 + slot,
                "sender_generation": 1,
                "receiver_entity_id": 2000 + slot,
                "receiver_lineage_id": 121 + slot,
                "receiver_generation": 1,
                "correct": correct,
                "sender_energy_debit": debit,
                "receiver_integrity_damage": damage,
                "sender_energy_before": 1.0,
                "sender_energy_after": 1.0 - debit,
                "receiver_integrity_before": 1.0,
                "receiver_integrity_after": 1.0 - damage,
            })
            damage_total += damage
            energy_total += debit
            correct_total += int(correct)
        episodes.append({
            "task_index": task_index,
            "relative_tick": relative_tick,
            "task_seed": seed * 100 + task_index + 1,
            "condition": condition,
            "arm": arm,
            "available_pair_slots": list(range(12)),
            "completed_pair_slots": list(range(12)),
            "completed_count": 12,
            "correct_count": len(correct_slots),
            "outcomes": outcomes,
            "instrument_projection_cost_units": 24 if arm != "no-direct-communication-no-projection-cost" else 0,
            "instrument_projection_energy": 0.0001875 if arm != "no-direct-communication-no-projection-cost" else 0.0,
            "instrument_direct_message_count": 0 if arm == "no-direct-communication-no-projection-cost" else 12,
            "instrument_receiver_event_count": 0 if arm in {"transport-cut-equal-sender-cost", "no-direct-communication-no-projection-cost"} else 12,
            "instrument_sha256": "synthetic",
            "fixed_c4b_protocol_is_study_instrument": True,
        })
    final = _metrics(damage=damage_total, energy=energy_total)
    final["task_correct_total"] = correct_total
    branch = {
        "schema": BRANCH_SCHEMA,
        "project_version": "0.193.0",
        "target_registry_sha256": target_sha,
        "seed": seed,
        "condition": condition,
        "arm": arm,
        "source_record_sha256": source_sha,
        "relative_horizon_ticks": 480,
        "checkpoint_records": [_checkpoint(v) for v in (120, 240, 360, 480)],
        "episodes": episodes,
        "final_metrics": final,
        "state_sha256": "synthetic",
        "action_counts": [0] * 8,
        "task_resource_bundle_injected": False,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
        "fixed_sender_receiver_role_inherited": False,
        "language_claim_authorized": False,
    }
    branch["branch_record_sha256"] = _canonical_sha256(branch)
    return branch


def test_c5_assessment_accepts_only_target_bound_common_support_panel(tmp_path: Path) -> None:
    target = load_target(TARGET)
    sources = [_source(seed, target["registry_sha256"]) for seed in SEEDS]
    source_by_seed = {int(item["seed"]): item for item in sources}
    branches = [
        _branch(seed, condition, arm, source_by_seed[seed]["source_record_sha256"], target["registry_sha256"])
        for seed in SEEDS
        for condition in CONDITIONS
        for arm in ARMS
    ]
    study = {
        "schema": STUDY_SCHEMA,
        "project_version": "0.193.0",
        "target_registry_sha256": target["registry_sha256"],
        "parameters": {},
        "conditions": list(CONDITIONS),
        "arms": list(ARMS),
        "source_records": sources,
        "branch_records": branches,
        "c4b_fixed_protocol_used_only_as_study_instrument": True,
        "sender_receiver_roles_are_study_only_reservoir_slots": True,
        "task_resource_bundle_injected": False,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
        "communication_evolved_or_learned_in_study": False,
        "language_claim_authorized": False,
        "fitness_or_natural_selection_claim_authorized": False,
    }
    study["study_sha256"] = _canonical_sha256(study)
    path = tmp_path / "study_report.json"
    path.write_text(json.dumps(study), encoding="utf-8")
    result = assess(path, TARGET)
    assert result["passed"] is True
    assert result["source_contract"]["passed"] is True
    assert result["task_accounting_contract"]["passed"] is True
    assert result["paired_support_contract"]["observed_minimum_common_pair_support"] == 12
    assert result["mechanism_contract"]["correct_fraction_on_common_support"]["sender-only-asymmetric"]["intact-communication"] == 1.0
    assert result["mechanism_contract"]["correct_fraction_on_common_support"]["sender-only-asymmetric"]["balanced-opposite-content-equal-cost"] == 0.0
    assert result["registered_ecological_consequence"]["all_sources_intact_receiver_task_damage_lower_than_zero_transport_no_direct"] is True
    assert result["language_claim_authorized"] is False
    assert result["fitness_or_natural_selection_claim_authorized"] is False



def test_c5_status_and_assemble_require_all_72_canonical_shards(tmp_path: Path) -> None:
    target = load_target(TARGET)
    root = tmp_path / "formal"
    root.mkdir()
    for seed in SEEDS:
        source_dir = root / "sources" / f"seed_{seed}"
        source_dir.mkdir(parents=True)
        checkpoint = source_dir / "shared_source.sechk"
        checkpoint.write_bytes(f"checkpoint-{seed}".encode())
        source = _source(seed, target["registry_sha256"])
        source["checkpoint"] = checkpoint.relative_to(root).as_posix()
        source["checkpoint_file_sha256"] = _sha256_file(checkpoint)
        source.pop("source_record_sha256", None)
        source["source_record_sha256"] = _canonical_sha256(source)
        (source_dir / "source_record.json").write_text(json.dumps(source), encoding="utf-8")
        for condition in CONDITIONS:
            for arm in ARMS:
                branch = _branch(
                    seed, condition, arm, source["source_record_sha256"], target["registry_sha256"]
                )
                path = root / "branches" / f"seed_{seed}" / condition / arm
                path.mkdir(parents=True)
                (path / "branch_record.json").write_text(json.dumps(branch), encoding="utf-8")

    status = shard_status(TARGET, root)
    assert status["expected"] == 72
    assert status["complete"] == 72
    assert status["missing"] == []
    assert status["invalid"] == []
    assert status["ready_to_assemble"] is True
    study = assemble_study(TARGET, root)
    assert len(study["source_records"]) == 6
    assert len(study["branch_records"]) == 72
    assert study["sharded_execution"] is True
    assert study["all_shards_canonical"] is True
    result = assess(root / "study_report.json", TARGET)
    assert result["passed"] is True

    # One tampered shard must prevent formal assembly rather than being ignored.
    key = expected_shards(target)[0]
    path = root / "branches" / key.slug / "branch_record.json"
    payload = json.loads(path.read_text())
    payload["final_metrics"]["alive"] += 1
    path.write_text(json.dumps(payload), encoding="utf-8")
    status = shard_status(TARGET, root)
    assert status["ready_to_assemble"] is False
    assert len(status["invalid"]) == 1

REPLICATION_TARGET = ROOT / "protocols" / "targets" / "subject_vm_communication_ecological_c5_replication_v1.json"


def test_c5r_target_uses_disjoint_seed_panel_and_same_frozen_instrument() -> None:
    original = load_target(TARGET)
    replication = load_target(REPLICATION_TARGET)
    assert replication["seed_panel"] == [15201, 15202, 15203, 15204, 15205, 15206]
    assert set(replication["seed_panel"]).isdisjoint(original["seed_panel"])
    assert replication["source_contract"] == original["source_contract"]
    assert replication["instrument_contract"] == original["instrument_contract"]
    assert replication["formal_panel"] == original["formal_panel"]
    assert replication["validity_contract"] == original["validity_contract"]
    assert replication["mechanism_contract"] == original["mechanism_contract"]
    assert replication["ecological_consequence_contract"] == original["ecological_consequence_contract"]
    assert replication["replication_contract"]["original_observations_used_for_replication_pass_fail"] is False
    assert replication["execution"]["remote_formal_run_authorized"] is False


def test_c5r_smoke_uses_first_replication_seed_and_is_nonformal(tmp_path: Path) -> None:
    result = run_smoke(REPLICATION_TARGET, tmp_path / "c5r-smoke", overwrite=True)
    assert result["formal_evidence"] is False
    assert result["seed"] == 15201
    assert result["source_initial_alive"] == 256
    assert result["registered_pair_slots"] == 12
    assert result["completed_pair_counts"] == [12, 12]
    assert result["correct_counts"] == [12, 12]


def test_c5r_assessment_uses_only_replication_seed_panel(tmp_path: Path) -> None:
    replication = load_target(REPLICATION_TARGET)
    seeds = tuple(int(v) for v in replication["seed_panel"])
    sources = [_source(seed, replication["registry_sha256"]) for seed in seeds]
    source_by_seed = {int(item["seed"]): item for item in sources}
    branches = [
        _branch(seed, condition, arm, source_by_seed[seed]["source_record_sha256"], replication["registry_sha256"])
        for seed in seeds
        for condition in CONDITIONS
        for arm in ARMS
    ]
    study = {
        "schema": STUDY_SCHEMA,
        "project_version": "0.193.0",
        "target_registry_sha256": replication["registry_sha256"],
        "parameters": {},
        "conditions": list(CONDITIONS),
        "arms": list(ARMS),
        "source_records": sources,
        "branch_records": branches,
        "c4b_fixed_protocol_used_only_as_study_instrument": True,
        "sender_receiver_roles_are_study_only_reservoir_slots": True,
        "task_resource_bundle_injected": False,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
        "communication_evolved_or_learned_in_study": False,
        "language_claim_authorized": False,
        "fitness_or_natural_selection_claim_authorized": False,
    }
    study["study_sha256"] = _canonical_sha256(study)
    path = tmp_path / "c5r-study.json"
    path.write_text(json.dumps(study), encoding="utf-8")
    result = assess(path, REPLICATION_TARGET)
    assert result["passed"] is True
    assert result["source_count"] == 6
    assert result["branch_count"] == 72
    assert result["target_registry_sha256"] == replication["registry_sha256"]


def test_c5_formal_fixture_decision_and_epoch_are_frozen() -> None:
    fixture = json.loads((ROOT / "tests" / "fixtures" / "subject_vm_communication_ecological_c5_v1.json").read_text())
    decision_path = ROOT / "protocols" / "decisions" / "subject_vm_communication_ecological_c5_v1.json"
    decision = json.loads(decision_path.read_text())
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["passed"] is True
    assert decision["study_sha256"] == fixture["study_sha256"]
    assert decision["assessment_sha256"] == fixture["assessment_sha256"]
    assert decision["observed_minimum_common_pair_support"] == 12
    assert decision["fixed_instrument_ecological_bridge_qualified"] is True
    assert decision["evolved_communication_claim_authorized"] is False
    assert decision["independent_replication_authorized"] is True

    epoch = json.loads((ROOT / "protocols" / "epochs" / "subject_graph_vm_v1.json").read_text())
    contract = epoch["subject_vm_communication_c5_contract"]
    replication = load_target(REPLICATION_TARGET)
    assert epoch["status"] == "communication-c5r-replicated-c7-target-selection-qualified-c8-preregistration-next"
    assert contract["study_sha256"] == fixture["study_sha256"]
    assert contract["assessment_sha256"] == fixture["assessment_sha256"]
    assert contract["decision_sha256"] == recorded
    assert contract["independent_replication_target_registry_sha256"] == replication["registry_sha256"]
    assert contract["independent_replication_result_available"] is True
    assert contract["evolved_communication_claim_authorized"] is False


def test_c5r_local_commands_freeze_replication_target_not_original_c5() -> None:
    text = (ROOT / "studies" / "d1z_subject_vm_communication_ecological_c5_replication_v1" / "LOCAL_RUN_COMMANDS.md").read_text()
    assignment = 'TARGET="protocols/targets/subject_vm_communication_ecological_c5_replication_v1.json"'
    assert assignment in text
    assert 'TARGET="protocols/targets/subject_vm_communication_ecological_c5_v1.json"' not in text


def test_c5r_independent_replication_result_is_frozen_without_evolved_communication_claim() -> None:
    fixture = json.loads((ROOT / "tests" / "fixtures" / "subject_vm_communication_ecological_c5_replication_v1.json").read_text())
    decision = json.loads((ROOT / "protocols" / "decisions" / "subject_vm_communication_ecological_c5_replication_v1.json").read_text())
    assert fixture["assessment_sha256"] == "b7927fdcba26f9cd850604139b0d958fc94419a65ef3bec7853ee68c88d37d71"
    assert decision["status"] == "qualified-c5r-independent-fixed-instrument-ecological-replication"
    assert decision["fixed_instrument_ecological_bridge_independently_replicated"] is True
    assert decision["evolved_communication_claim_authorized"] is False
    assert decision["execution_provenance"]["user_correction_was_required"] is True
