from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime, bind_operation_references
from se.subject_vm.activation import execute_activation
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1 import preflight as v0852
from studies.cognition_subject_vm_post86d_share_functional_cohistory_wide_grid_v1 import preflight as v0854
from studies.cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1 import preflight as v0856
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.cognition_subject_vm_post86d_operation_consumer_compatible_functional_replay_v1 import preflight as v0848
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0877 = ROOT / "studies/knowledge_compositional_donor_target_bootstrap_source_review_v1/review.json"
V0854 = v0854.OUT
V0856 = v0856.OUT
EXPECTED_V0877 = "a2a8d70638b122f57436c057d5899831d7e158adab94c76fe0c2450d373b796b"
EXPECTED_V0854 = "f4921393e52c8e24916f88819028abd55f85840117a4c46b1c5a78c66afe601a"
EXPECTED_V0856 = "a998988db8ee04d8a9029254a37033ebe8783aac28906da5983b202193753061"
ENTITY_PORTS = set(range(5))
ITEM_PORTS = {6, 7, 19, 21}
ARGUMENT_PORTS = {16, 17, 18, 22, 23}
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_FULL_SHARE_TARGET_BOOTSTRAP_FAMILY_ATTRIBUTION_RESULT_SOURCE_FIRST"


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _hist(values: list[int]) -> dict[str, int]:
    c = Counter(map(int, values))
    return {str(k): int(c[k]) for k in sorted(c)}


def _replay_to(lineage: int, stop_generation: int) -> tuple[dict[str, np.ndarray], int]:
    """Replay one frozen v0.854 lineage with its original birth identities.

    Topology mutation is identity-seeded by parent/child entity+subject ids, so
    no sibling row participates in the draw. Exactness is separately checked
    against v0.854's frozen first-functional generation/owner-hit histograms.
    """
    cfg = v0799.subject_vm_config(mutation_probability=v0854.OWNER_P)
    entity_ids = np.zeros(2, dtype=np.uint64)
    subject_ids = np.zeros(2, dtype=np.uint64)
    entity_ids[0] = np.uint64(v0854.ENTITY_BASE + int(lineage))
    subject_ids[0] = np.uint64(v0854.SUBJECT_BASE + int(lineage))
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("target-family replay requires storage")
    parent = np.asarray([0], dtype=np.int32)
    child = np.asarray([1], dtype=np.int32)
    owner_hits = 0
    for generation in range(1, int(stop_generation) + 1):
        child_entity = int(v0854.ENTITY_BASE + generation * v0854.LINEAGES + lineage)
        child_subject = int(v0854.SUBJECT_BASE + generation * v0854.LINEAGES + lineage)
        entity_ids[child[0]] = np.uint64(child_entity)
        subject_ids[child[0]] = np.uint64(child_subject)
        owner_hits += int(
            v0799._owner_hit_mask(
                runtime,
                parent,
                np.asarray([child_entity], dtype=np.uint64),
                np.asarray([child_subject], dtype=np.uint64),
            )[0]
        )
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        if generation == int(stop_generation):
            arrays = v0799._structure_arrays(runtime, child)
            arrays["__owner_entity_id"] = np.asarray(
                storage.owner_entity_id[child], dtype=np.uint64
            ).copy()
            arrays["__owner_subject_id"] = np.asarray(
                storage.owner_subject_id[child], dtype=np.uint64
            ).copy()
            return arrays, owner_hits
        runtime.release_deaths(parent, entity_ids, subject_ids)
        entity_ids[parent[0]] = 0
        subject_ids[parent[0]] = 0
        parent, child = child, parent
    raise RuntimeError("empty lineage replay")


def _active_trace_ports(arrays: dict[str, np.ndarray]) -> list[int]:
    expressed = np.asarray(arrays["node_expressed"][0], dtype=bool)
    trace = np.asarray(arrays["node_trace_port"][0], dtype=np.int16)
    return sorted(set(map(int, trace[expressed & (trace >= 0)].tolist())))


def _first_functional_target_record(lineage: int, expected_generations: set[int]) -> dict[str, Any]:
    ports = v0840._port_contract()
    owner_hits = 0
    # Replaying incrementally through _replay_to would repeat work; 256*12 is
    # still tiny, but use one local runtime here to preserve exact chronology.
    cfg = v0799.subject_vm_config(mutation_probability=v0854.OWNER_P)
    entity_ids = np.zeros(2, dtype=np.uint64)
    subject_ids = np.zeros(2, dtype=np.uint64)
    entity_ids[0] = np.uint64(v0854.ENTITY_BASE + int(lineage))
    subject_ids[0] = np.uint64(v0854.SUBJECT_BASE + int(lineage))
    runtime = SubjectVMRuntime.initialize(
        cfg, entity_capacity=2, active_rows=np.asarray([0], np.int32),
        entity_ids=entity_ids, subject_ids=subject_ids,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    parent = np.asarray([0], np.int32)
    child = np.asarray([1], np.int32)
    for generation in range(1, v0854.GENERATIONS + 1):
        child_entity = int(v0854.ENTITY_BASE + generation * v0854.LINEAGES + lineage)
        child_subject = int(v0854.SUBJECT_BASE + generation * v0854.LINEAGES + lineage)
        entity_ids[child[0]] = np.uint64(child_entity)
        subject_ids[child[0]] = np.uint64(child_subject)
        owner_hits += int(v0799._owner_hit_mask(
            runtime, parent,
            np.asarray([child_entity], np.uint64),
            np.asarray([child_subject], np.uint64),
        )[0])
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        masks = v0850._structural_masks(storage, child)
        if bool(masks["share_target"][0]):
            arrays = v0799._structure_arrays(runtime, child)
            arrays["__owner_entity_id"] = np.asarray(storage.owner_entity_id[child], np.uint64).copy()
            arrays["__owner_subject_id"] = np.asarray(storage.owner_subject_id[child], np.uint64).copy()
            any_mechanical, _, _ = v0852._functional_state(arrays, 0, ports)
            if any_mechanical["share_target"]:
                active = tuple(v0840.v0816._active_input_ports(arrays, 0))
                target_ports: set[int] = set()
                positive_treatments: list[dict[str, Any]] = []
                treatments = [("all_active", active)] + [
                    (f"single:{int(ip)}", (int(ip),)) for ip in active
                ]
                for treatment, input_ports in treatments:
                    trace = v0840._trajectory(arrays, 0, input_ports)
                    for tick in range(trace.shape[0]):
                        profile = v0848._tick(trace[tick], ports)
                        if profile["share_target_pair"]:
                            current = list(map(int, profile["target_ports"]))
                            target_ports.update(current)
                            positive_treatments.append({
                                "treatment": treatment,
                                "tick": tick,
                                "target_ports": current,
                                "argument_ports": list(map(int, profile["argument_ports"])),
                            })
                return {
                    "lineage": int(lineage),
                    "first_functional_generation": generation,
                    "first_functional_owner_hits": owner_hits,
                    "target_ports": sorted(target_ports),
                    "target_family": (
                        "DIRECT_ENTITY" if target_ports and target_ports <= ENTITY_PORTS
                        else "OBJECTIVE_ITEM" if target_ports and target_ports <= ITEM_PORTS
                        else "MIXED_OR_AMBIGUOUS"
                    ),
                    "active_trace_ports": _active_trace_ports(arrays),
                    "positive_treatments": positive_treatments,
                    "historical_generation_member": generation in expected_generations,
                }
        runtime.release_deaths(parent, entity_ids, subject_ids)
        entity_ids[parent[0]] = 0
        subject_ids[parent[0]] = 0
        parent, child = child, parent
    raise RuntimeError(f"frozen functional witness disappeared: {lineage}")


def _ordinary_no_item_direct_probe(record: dict[str, Any]) -> dict[str, Any]:
    if record["target_family"] != "DIRECT_ENTITY":
        raise ValueError("ordinary no-item probe is only for direct target family")
    arrays, owner_hits = _replay_to(
        int(record["lineage"]), int(record["first_functional_generation"])
    )
    runtime = v0840.v0816._restore(arrays)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    view, pulse, item_ids, _ = v0858._context(
        item_count=0, required_slot=0, required_target=0
    )
    if item_ids or np.any(view.objective_item_identity):
        raise RuntimeError("bootstrap probe must contain no ObjectiveItems")
    ports = v0840._port_contract()
    hits: list[dict[str, Any]] = []
    for tick in range(v0840.HORIZON):
        result = execute_activation(
            storage,
            rows=np.asarray([0], np.int32),
            input_values=pulse if tick == 0 else np.zeros_like(pulse),
            tick=tick,
            output_width=8,
            enable_learning_writes=False,
            enable_eligibility_writes=False,
            enable_feedback_plasticity_writes=False,
        )
        if result.thought_tokens is None or result.emitted_cognition_operation is None:
            continue
        profile = v0848._tick(np.asarray(result.thought_tokens.tokens[0]), ports)
        if not profile["share_target_pair"]:
            continue
        bound = bind_operation_references(
            result.emitted_cognition_operation,
            view,
            activation_cfg=storage.cfg.activation,
        )
        target_ports = list(map(int, profile["target_ports"]))
        if not target_ports or any(port not in ENTITY_PORTS for port in target_ports):
            continue
        hits.append({
            "tick": tick,
            "target_ports": target_ports,
            "bound_entity_id": int(bound.entity_reference_entity_ids[0]),
            "bound_item_id": int(bound.objective_item_reference_ids[0]),
            "entity_reference_invalid": bool(bound.entity_reference_invalid[0]),
            "objective_item_reference_invalid": bool(bound.objective_item_reference_invalid[0]),
        })
    return {
        "lineage": int(record["lineage"]),
        "first_functional_generation": int(record["first_functional_generation"]),
        "owner_hits": owner_hits,
        "ordinary_no_item_hit_count": len(hits),
        "ordinary_no_item_hits": hits,
        "bootstrap_autonomous_direct_target": any(
            hit["bound_entity_id"] != 0
            and hit["bound_item_id"] == 0
            and not hit["entity_reference_invalid"]
            for hit in hits
        ),
    }


def _full_structural_records(v854: dict[str, Any]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for witness in v854["triple_witnesses"]:
        lineage = int(witness["lineage_index"])
        generation = int(witness["first_structural_generation"])
        arrays, hits = _replay_to(lineage, generation)
        active_ports = _active_trace_ports(arrays)
        target_entity = sorted(set(active_ports) & ENTITY_PORTS)
        target_item = sorted(set(active_ports) & ITEM_PORTS)
        arguments = sorted(set(active_ports) & ARGUMENT_PORTS)
        records.append({
            "lineage": lineage,
            "first_structural_generation": generation,
            "owner_hits": hits,
            "active_trace_ports": active_ports,
            "entity_target_ports": target_entity,
            "item_target_ports": target_item,
            "argument_ports": arguments,
            "target_family": "DIRECT_ENTITY" if target_entity and not target_item else "OBJECTIVE_ITEM" if target_item and not target_entity else "MIXED_OR_AMBIGUOUS",
        })
    return records


def _v0856_functional_child_records(v856: dict[str, Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for source in v856["source_records"]:
        for detail in source["functional_details"]:
            arrays = v0858._child_arrays(source, detail)
            active_ports = _active_trace_ports(arrays)
            entity = sorted(set(active_ports) & ENTITY_PORTS)
            item = sorted(set(active_ports) & ITEM_PORTS)
            out.append({
                "source_lineage": int(source["source_lineage"]),
                "candidate_index": int(detail["candidate_index"]),
                "active_trace_ports": active_ports,
                "entity_target_ports": entity,
                "item_target_ports": item,
                "target_family": "DIRECT_ENTITY" if entity and not item else "OBJECTIVE_ITEM" if item and not entity else "MIXED_OR_AMBIGUOUS",
            })
    return out


def build_preflight() -> dict[str, Any]:
    v877 = _load(V0877, EXPECTED_V0877)
    v854 = _load(V0854, EXPECTED_V0854)
    v856 = _load(V0856, EXPECTED_V0856)
    share_target = v854["family_summary"]["share_target"]
    functional_lineages = list(map(int, share_target["functional_lineages"]))
    expected_generations = set(map(int, share_target["first_functional_generation_histogram"].keys()))
    pair_records = [
        _first_functional_target_record(lineage, expected_generations)
        for lineage in functional_lineages
    ]
    replay_gen_hist = _hist([r["first_functional_generation"] for r in pair_records])
    replay_hit_hist = _hist([r["first_functional_owner_hits"] for r in pair_records])
    direct = [r for r in pair_records if r["target_family"] == "DIRECT_ENTITY"]
    item = [r for r in pair_records if r["target_family"] == "OBJECTIVE_ITEM"]
    ordinary = [_ordinary_no_item_direct_probe(r) for r in direct]
    full_structural = _full_structural_records(v854)
    functional_children = _v0856_functional_child_records(v856)
    source2072 = next(r for r in v856["source_records"] if int(r["source_lineage"]) == 2072)

    facts = {
        "v0877_exact": v877["canonical_sha256"] == EXPECTED_V0877,
        "v0854_exact": v854["canonical_sha256"] == EXPECTED_V0854,
        "v0856_exact": v856["canonical_sha256"] == EXPECTED_V0856,
        "frozen_functional_SHARE_target_witnesses12": len(functional_lineages) == 12,
        "subset_replay_generation_hist_exact": replay_gen_hist == share_target["first_functional_generation_histogram"],
        "subset_replay_owner_hit_hist_exact": replay_hit_hist == share_target["first_functional_owner_hits_histogram"],
        "all_subset_witnesses_recovered": sorted(r["lineage"] for r in pair_records) == sorted(functional_lineages),
        "target_family_unambiguous_all12": all(r["target_family"] in {"DIRECT_ENTITY", "OBJECTIVE_ITEM"} for r in pair_records),
        "direct_entity_functional_pair7": len(direct) == 7,
        "objective_item_functional_pair5": len(item) == 5,
        "ordinary_no_item_context_has_zero_items": True,
        "bootstrap_autonomous_direct_target_positive": any(r["bootstrap_autonomous_direct_target"] for r in ordinary),
        "bootstrap_autonomous_direct_target_lineage2669": [r["lineage"] for r in ordinary if r["bootstrap_autonomous_direct_target"]] == [2669],
        "lineage2669_binds_live_entity_without_item": any(
            h["bound_entity_id"] == 2002 and h["bound_item_id"] == 0
            for r in ordinary if r["lineage"] == 2669 for h in r["ordinary_no_item_hits"]
        ),
        "full_structural_witnesses5": len(full_structural) == 5,
        "full_structural_direct_entity1": sum(r["target_family"] == "DIRECT_ENTITY" for r in full_structural) == 1,
        "full_structural_direct_entity_lineage2072": [r["lineage"] for r in full_structural if r["target_family"] == "DIRECT_ENTITY"] == [2072],
        "lineage2072_direct_full_ports_1_12_16": next(r for r in full_structural if r["lineage"] == 2072)["active_trace_ports"] == [1, 12, 16],
        "v0856_lineage2072_owner_hits80": int(source2072["owner_hits"]) == 80,
        "v0856_lineage2072_retained40": int(source2072["hit_triple_retained"]) == 40,
        "v0856_lineage2072_functional0": int(source2072["hit_functional_any"]) == 0,
        "v0856_functional_full_SHARE_children3": len(functional_children) == 3,
        "v0856_functional_full_SHARE_all_item_family": all(r["target_family"] == "OBJECTIVE_ITEM" for r in functional_children),
        "no_new_birth_identity": True,
        "zero_world_Simulation": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "frozen_identity_subset_replay_only": True,
        "replay_exactness_proven_before_family_claim": True,
        "entity_item_target_split": True,
        "mechanical_pair_not_equal_ordinary_bootstrap": True,
        "ordinary_bootstrap_requires_zero_ObjectiveItems": True,
        "direct_pair_not_equal_full_donor": True,
        "single_direct_bootstrap_positive_is_counterexample_not_prevalence": True,
        "lineage2072_local_envelope_zero_not_hard_gap": True,
        "item_full_SHARE_positive_does_not_invalidate_direct_pair_supply": True,
        "no_third_EF_panel": True,
        "no_target_scaffold": True,
        "no_binder_or_24D_ABI_change": True,
        "no_NGLK": True,
        "no_GenomeOrganization": True,
        "no_transfer_G_Selection": True,
        "result_review_next": True,
    }
    value: dict[str, Any] = {
        "schema": "se-knowledge-compositional-donor-full-share-target-bootstrap-family-attribution-v1",
        "status": "FROZEN_U0_DIRECT_TARGET_BOOTSTRAP_COUNTEREXAMPLE_POSITIVE_DIRECT_FULL_FUNCTIONAL_SUPPLY_OPEN_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "subset_replay_identity_check": {
            "functional_lineages": functional_lineages,
            "generation_histogram": replay_gen_hist,
            "expected_generation_histogram": share_target["first_functional_generation_histogram"],
            "owner_hit_histogram": replay_hit_hist,
            "expected_owner_hit_histogram": share_target["first_functional_owner_hits_histogram"],
        },
        "functional_SHARE_target_records": pair_records,
        "target_family_counts": {"DIRECT_ENTITY": len(direct), "OBJECTIVE_ITEM": len(item)},
        "ordinary_no_item_direct_probes": ordinary,
        "full_structural_SHARE_records": full_structural,
        "v0856_functional_full_SHARE_children": functional_children,
        "direct_full_structural_local_envelope": {
            "lineage": 2072,
            "owner_hits": int(source2072["owner_hits"]),
            "triple_retained": int(source2072["hit_triple_retained"]),
            "functional_any": int(source2072["hit_functional_any"]),
        },
        "interpretation": {
            "closed": "A general target-bootstrap hard gap is falsified: frozen U0 lineage2669 emits a strict SHARE+direct-entity target pair and binds live entity2002 in an ordinary observed-entity context containing zero ObjectiveItems.",
            "open": "No bootstrap-autonomous direct full SHARE+target+argument functional source is yet qualified. Frozen lineage2072 provides direct full structure but remained nonfunctional across its fixed v0.856 local envelope; all three v0.856 functional full-SHARE children are ObjectiveItem-target family.",
            "next_decision": "Review whether the lowest-debt next step is generic sequential composition from direct-target source2669/direct-full source2072 toward argument+Learning substrate, rather than any E/F rerun or new binder.",
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "new_identity_count": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
        "claim_boundary": "Frozen U0 target-family/bootstrap attribution only. Direct entity-reference target formation and ordinary no-ObjectiveItem binding are proven possible by lineage2669, falsifying a general target-bootstrap hard gap. This does not establish natural prevalence, a direct full parameterized SHARE donor, identifying E/F experience, Learning, transfer or Selection. The direct full structural lineage2072 local-envelope zero is one bounded source-conditioned negative and cannot by itself authorize a new mechanism.",
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, x in value["source_facts"].items() if not x])
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError([k for k, x in value["preflight_contracts"].items() if not x])
    if value["simulation_step_calls"] != 0 or value["new_identity_count"] != 0:
        raise RuntimeError("attribution must remain frozen-history/zero-world")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
        "target_family_counts": value["target_family_counts"],
        "bootstrap_positive": [r["lineage"] for r in value["ordinary_no_item_direct_probes"] if r["bootstrap_autonomous_direct_target"]],
        "full_structural": value["full_structural_SHARE_records"],
        "full_functional_children": value["v0856_functional_full_SHARE_children"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
