from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np

from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config
from se.subject_vm import (
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    SubjectVMRuntime,
    validate_subject_vm_config,
)
from se.subject_vm.lifecycle import _draw, _identity_seed

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-INPUT-BINDING-OPERATION-ECOLOGICAL-SOURCE-HEALTH-V1"
PREREG_EXPERIMENT_ID = "PREREGISTER_GENERIC_SUBJECT_VM_INPUT_BINDING_OPERATION_ECOLOGICAL_SOURCE_HEALTH"
EXECUTE_EXPERIMENT_ID = "EXECUTE_GENERIC_SUBJECT_VM_INPUT_BINDING_OPERATION_ECOLOGICAL_SOURCE_HEALTH"
ASSESS_EXPERIMENT_ID = "ASSESS_GENERIC_SUBJECT_VM_INPUT_BINDING_OPERATION_ECOLOGICAL_SOURCE_HEALTH"
TARGET_SCHEMA = "se-subject-vm-input-binding-operation-ecological-source-health-target-v1"
RAW_SCHEMA = "se-subject-vm-input-binding-operation-ecological-source-health-raw-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-input-binding-operation-ecological-source-health-assessment-v1"
SOURCE_SEEDS = tuple(range(423101, 423133))
SOURCE_COUNT = 32
LINEAGES_PER_SOURCE = 24
SOURCE_BUDGETS = tuple([53] * 12 + [52] * 20)
TOTAL_BIRTHS = sum(SOURCE_BUDGETS)
FOUNDER_ENTITY_BASE = 423400001
FOUNDER_SUBJECT_BASE = 423500001
DESC_ENTITY_BASE = 423600001
DESC_SUBJECT_BASE = 423700001
FIELD_RATE = 0.65
ECOLOGICAL_OWNER = 0.01
PROFILE_REFERENCE_SOURCE_SUPPORT_5PCT_FLOOR = 7
EXTERNAL_CURRENT_PORT_TO_TRACE = {23: 1, 29: 2, 35: 3, 41: 4}
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_input_binding_operation_ecological_source_health_v1')

TOPOLOGY_NODE_ARRAYS = (
    "node_operator_id", "node_activation_phase", "node_input_port", "node_input_gate",
    "node_trace_port", "node_trace_gate", "node_modulation_gate",
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def ecological_config():
    base = _subject_vm_config(Parameters(), plasticity_enabled=True, mutation_profile="ecological")
    cfg = replace(
        base,
        topology_evolution=replace(
            base.topology_evolution,
            node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
            node_input_disable_probability=0.0,
            node_input_presence_probability=FIELD_RATE,
        ),
    )
    validate_subject_vm_config(cfg)
    t = cfg.topology_evolution
    if not (
        float(t.mutation_probability) == ECOLOGICAL_OWNER
        and float(t.node_input_probability) == FIELD_RATE
        and float(t.node_input_presence_probability) == FIELD_RATE
        and cfg.node_local_mutation_linkage.enabled
    ):
        raise RuntimeError("accepted ecological operations profile drift")
    return cfg


def source_index(seed: int) -> int:
    if seed not in SOURCE_SEEDS:
        raise ValueError("source seed outside frozen family")
    return seed - SOURCE_SEEDS[0]


def source_budget(seed: int) -> int:
    return SOURCE_BUDGETS[source_index(seed)]


def founder_identity(seed: int, lineage: int) -> tuple[int, int]:
    if not 0 <= lineage < LINEAGES_PER_SOURCE:
        raise ValueError("lineage out of range")
    ordinal = source_index(seed) * LINEAGES_PER_SOURCE + lineage
    return FOUNDER_ENTITY_BASE + ordinal, FOUNDER_SUBJECT_BASE + ordinal


def source_global_offset(seed: int) -> int:
    return sum(SOURCE_BUDGETS[:source_index(seed)])


def descendant_identity(seed: int, local_opportunity: int) -> tuple[int, int]:
    budget = source_budget(seed)
    if not 0 <= local_opportunity < budget:
        raise ValueError("opportunity outside frozen source budget")
    ordinal = source_global_offset(seed) + local_opportunity
    return DESC_ENTITY_BASE + ordinal, DESC_SUBJECT_BASE + ordinal


def lineage_for_opportunity(local_opportunity: int) -> int:
    return local_opportunity % LINEAGES_PER_SOURCE


def generation_for_opportunity(local_opportunity: int) -> int:
    return local_opportunity // LINEAGES_PER_SOURCE + 1


def _carrier_runtime(*, entity_id: int, subject_id: int) -> SubjectVMRuntime:
    cfg = ecological_config()
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([entity_id, entity_id + 10_000_000], dtype=np.uint64),
        subject_ids=np.asarray([subject_id, subject_id + 10_000_000], dtype=np.uint64),
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, :] = False
    storage.node_expressed[0, :8] = True
    storage.node_operator_id[0, :8] = np.uint16(0)
    storage.node_activation_period[0, :8] = np.uint16(1)
    storage.node_input_port[0, :] = np.int16(-1)
    storage.node_input_gate[0, :] = np.float32(0.0)
    for node in range(0, 8, 2):
        storage.node_input_port[0, node] = np.int16(node % 4)
        storage.node_input_gate[0, node] = np.float32(0.25)
    storage.edge_expressed[0, :] = False
    storage.edge_expressed[0, :8] = True
    for edge in range(8):
        storage.edge_source[0, edge] = np.int32(edge)
        storage.edge_target[0, edge] = np.int32((edge + 1) % 8)
        storage.edge_forward_gate[0, edge] = np.float32(0.5)
        storage.edge_bandwidth[0, edge] = np.float32(1.0)
        storage.edge_delay[0, edge] = np.uint16(1)
    storage.validate_internal()
    return runtime


def founder_runtime(seed: int, lineage: int) -> SubjectVMRuntime:
    eid, sid = founder_identity(seed, lineage)
    return _carrier_runtime(entity_id=eid, subject_id=sid)


def _copy_child_to_new_parent(runtime: SubjectVMRuntime, *, child_entity: int, child_subject: int) -> SubjectVMRuntime:
    storage = runtime.storage
    assert storage is not None
    new = SubjectVMRuntime.initialize(
        ecological_config(),
        entity_capacity=2,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([child_entity, child_entity + 10_000_000], dtype=np.uint64),
        subject_ids=np.asarray([child_subject, child_subject + 10_000_000], dtype=np.uint64),
    )
    out = new.storage
    assert out is not None
    for name in out.structural_array_names():
        getattr(out, name)[0] = getattr(storage, name)[1]
    out.validate_internal()
    return new


def _delta(before: dict[str, Any], after: dict[str, Any]) -> dict[str, int]:
    return {k: int(after[k]) - int(v) for k, v in before.items() if not isinstance(v, float)}


def _changed_node_hosts(runtime: SubjectVMRuntime) -> set[int]:
    storage = runtime.storage
    assert storage is not None
    changed: set[int] = set()
    for name in TOPOLOGY_NODE_ARRAYS:
        a, b = getattr(storage, name)[0], getattr(storage, name)[1]
        changed.update(int(x) for x in np.flatnonzero(a != b).tolist())
    return changed


def birth_record(runtime: SubjectVMRuntime, *, child_entity: int, child_subject: int) -> tuple[dict[str, Any], SubjectVMRuntime]:
    storage = runtime.storage
    assert storage is not None
    parent_ports = storage.node_input_port[0].copy()
    parent_traces = storage.node_trace_port[0].copy()
    parent_entity = int(storage.owner_entity_id[0])
    runtime.release_deaths(np.asarray([1], np.int32), storage.owner_entity_id.copy(), storage.owner_subject_id.copy())
    entity_ids = storage.owner_entity_id.copy(); subject_ids = storage.owner_subject_id.copy()
    entity_ids[1] = np.uint64(child_entity); subject_ids[1] = np.uint64(child_subject)
    before = asdict(runtime.topology_evolution_accounting)
    runtime.inherit_births(np.asarray([0], np.int32), np.asarray([1], np.int32), entity_ids, subject_ids)
    after = asdict(runtime.topology_evolution_accounting)
    delta = _delta(before, after)
    cfg = storage.cfg.topology_evolution
    seed = _identity_seed(parent_entity_id=parent_entity, child_entity_id=child_entity, child_subject_id=child_subject)
    owner_hit = _draw(seed, 80) < float(cfg.mutation_probability)
    operation_activity = sum(delta[k] for k in (
        "node_input_presence_mutations", "node_input_address_mutations",
        "node_input_address_suppressed_by_presence", "node_input_address_unbound_noops",
        "node_input_address_same_noops",
    ))
    hosts = _changed_node_hosts(runtime)
    if len(hosts) > 1:
        raise RuntimeError(f"NGLK host split: {hosts}")
    child_ports = storage.node_input_port[1].copy(); child_traces = storage.node_trace_port[1].copy()
    external_change = False; matching_after = False; direct_matching = False
    input_hosts = np.flatnonzero(parent_ports != child_ports)
    for host in input_hosts.tolist():
        port = int(child_ports[host])
        if port in EXTERNAL_CURRENT_PORT_TO_TRACE:
            external_change = True
            expected_trace = EXTERNAL_CURRENT_PORT_TO_TRACE[port]
            if int(child_traces[host]) == expected_trace:
                matching_after = True
                if delta["node_trace_mutations"] > 0:
                    direct_matching = True
    record = {
        "child_entity_id": child_entity,
        "child_subject_id": child_subject,
        "owner_hit": bool(owner_hit),
        "input_operation_gate_activity": bool(operation_activity),
        "input_operation_activity_count": int(operation_activity),
        "node_input_presence_mutations": delta["node_input_presence_mutations"],
        "node_input_address_mutations": delta["node_input_address_mutations"],
        "node_input_address_suppressed_by_presence": delta["node_input_address_suppressed_by_presence"],
        "node_input_address_unbound_noops": delta["node_input_address_unbound_noops"],
        "node_input_address_same_noops": delta["node_input_address_same_noops"],
        "node_input_mutations": delta["node_input_mutations"],
        "node_trace_mutations": delta["node_trace_mutations"],
        "external_current_input_change": external_change,
        "matching_trace_motif_after_birth": matching_after,
        "direct_same_birth_matching_trace": direct_matching,
        "node_host_count": len(hosts),
        "birth_mutation_cost_units": delta["birth_mutation_cost_units"],
    }
    if record["input_operation_gate_activity"] and not owner_hit:
        raise RuntimeError("input operation activity without topology owner hit")
    if record["node_input_mutations"] > 1:
        raise RuntimeError("more than one realized input mutation per birth")
    return record, _copy_child_to_new_parent(runtime, child_entity=child_entity, child_subject=child_subject)


def execute_source(seed: int) -> dict[str, Any]:
    runtimes = [founder_runtime(seed, lineage) for lineage in range(LINEAGES_PER_SOURCE)]
    records: list[dict[str, Any]] = []
    for i in range(source_budget(seed)):
        lineage = lineage_for_opportunity(i)
        child_entity, child_subject = descendant_identity(seed, i)
        rec, runtimes[lineage] = birth_record(runtimes[lineage], child_entity=child_entity, child_subject=child_subject)
        rec.update({"local_opportunity": i, "lineage": lineage, "generation": generation_for_opportunity(i)})
        records.append(rec)
    digest = canonical_sha256(records)
    return {
        "schema": RAW_SCHEMA,
        "source_seed": seed,
        "opportunity_budget": source_budget(seed),
        "lineages": LINEAGES_PER_SOURCE,
        "all_opportunities_executed": len(records) == source_budget(seed),
        "records": records,
        "records_digest": digest,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
    }


def target_source_paths() -> tuple[str, ...]:
    base = 'studies/cognition_subject_vm_input_binding_operation_ecological_source_health_v1'
    return (
        'docs/迭代/v0.565_generic_subject_vm_input_binding_operation_ecological_source_health预注册.md',
        f'{base}/README.md', f'{base}/LOCAL_RUN_COMMANDS.md', f'{base}/fresh_identity_audit.json',
        f'{base}/contract.py', f'{base}/run_panel.py', f'{base}/assessor.py', f'{base}/test_contract.py',
        'docs/迭代/v0.564_generic_subject_vm_input_binding_operation_source_health_estimand_budget_source-first审查.md',
        'studies/cognition_subject_vm_input_binding_source_health_budget_review_v1/review.json',
        'studies/cognition_subject_vm_input_binding_production_profile_preflight_v1/preflight.json',
        'src/se/subject_vm/lifecycle.py', 'src/se/subject_vm/config.py', 'src/se/subject_vm/topology_evolution.py',
        'src/se/subject_vm/input_address_mutation.py', 'src/se/experiments/catalytic_feedback_network_incubation_f1.py',
        'pyproject.toml',
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit = json.loads((STUDY / 'fresh_identity_audit.json').read_text())
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "REVIEW_GENERIC_SUBJECT_VM_INPUT_BINDING_OPERATION_SOURCE_HEALTH_ESTIMAND_BUDGET",
        "question": "At the exact realistic ordinary-birth opportunity mass, does the accepted ecological operation-factorized SubjectVM input owner show fresh generic source support without using task-motif positives as a gate?",
        "fresh_identity_audit": audit,
        "source_seeds": list(SOURCE_SEEDS),
        "source_count": SOURCE_COUNT,
        "lineages_per_source": LINEAGES_PER_SOURCE,
        "source_budgets": list(SOURCE_BUDGETS),
        "source_budget_53_count": 12,
        "source_budget_52_count": 20,
        "total_fixed_births": TOTAL_BIRTHS,
        "profile": {
            "topology_owner_probability": ECOLOGICAL_OWNER,
            "address_field_probability": FIELD_RATE,
            "presence_field_probability": FIELD_RATE,
            "schema": SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
            "NGLK_enabled": True,
        },
        "lineage_contract": {
            "neutral_fixed_carrier": "v0.563 eight-node/eight-edge carrier",
            "child_replaces_parent_within_same_lineage": True,
            "only_structural_state_carried_between_births": True,
            "world_or_fitness_outcome_used": False,
            "all_opportunities_execute": True,
            "run_until_positive": False,
        },
        "primary_estimand": {
            "name": "source_support_for_any_input_operation_gate_activity",
            "definition": "source has >=1 birth whose production accounting records presence mutation, address mutation, presence-suppressed address, unbound-address noop, or same-address noop",
            "profile_reference_expected_source_support": 11.8314180191023,
            "profile_reference_5pct_lower_quantile_source_count": PROFILE_REFERENCE_SOURCE_SUPPORT_5PCT_FLOOR,
            "classification": {
                "0": "NO_OBSERVED_GENERIC_INPUT_OPERATION_SOURCE_SUPPORT",
                "1..6": "GENERIC_INPUT_OPERATION_SOURCE_SUPPORT_BELOW_PROFILE_REFERENCE_5PCT_TAIL",
                "7..32": "GENERIC_INPUT_OPERATION_SOURCE_HEALTH_WITHIN_OR_ABOVE_PROFILE_REFERENCE",
            },
            "classification_is_profile_consistency_not_fitness_or_task_pass": True,
        },
        "secondary_estimands": {
            "realized_presence_address_suppressed_noop_accounting": True,
            "external_current_input_change": True,
            "matching_trace_motif_after_birth": True,
            "direct_same_birth_matching_trace": True,
            "all_task_adjacent_motifs_non_gating": True,
        },
        "budget_authority": {
            "source": "frozen422 accepted births through exactly logged tick1000",
            "total": TOTAL_BIRTHS,
            "tail_1000_to_1024_inferred": False,
            "inverse_positive_budget_expansion": False,
            "zero_result_expansion": False,
        },
        "execution_contract": {
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "single_use_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": not RESULT_ROOT.exists(),
            "fresh_execution_before_clean_prereg_commit": 0,
            "run_only_after_clean_prereg_commit": True,
            "raw_and_assessment_separate": True,
        },
        "claim_boundary": "Fresh generic ecological input-operation source-health only. External-current/matching-trace motifs are secondary non-gating; no movement/contact/fitness benefit, Selection, V7, rate tuning or budget widening is authorized.",
        "selection_qualification": False,
        "V7_authorized": False,
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()],
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, target: Path, project: Path = PROJECT) -> dict[str, Any]:
    data = json.loads(target.read_text())
    can = data.get("canonical_sha256")
    unsigned = {k: v for k, v in data.items() if k != "canonical_sha256"}
    if canonical_sha256(unsigned) != can:
        raise ValueError("target canonical drift")
    if data["source_seeds"] != list(SOURCE_SEEDS) or data["source_budgets"] != list(SOURCE_BUDGETS):
        raise ValueError("source schedule drift")
    if data["total_fixed_births"] != TOTAL_BIRTHS:
        raise ValueError("birth budget drift")
    if not data["execution_contract"]["raw_and_assessment_separate"]:
        raise ValueError("assessment separation drift")
    for item in data["source_identity"]:
        p = project / item["path"]
        if not p.is_file() or file_sha256(p) != item["sha256"]:
            raise ValueError(f"source drift: {item['path']}")
    return {"canonical_sha256": can, "source_identity_count": len(data["source_identity"]), "source_count": SOURCE_COUNT, "fixed_births": TOTAL_BIRTHS}
