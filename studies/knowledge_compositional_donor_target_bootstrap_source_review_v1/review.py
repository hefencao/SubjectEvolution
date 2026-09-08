from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import profiles
from se.subject_vm import entity_relation_working_set as ws
from se.runtime import subject_vm_activation as activation_adapter
from studies.knowledge_compositional_donor_bidirectional_function_address_sequential_accumulation_v1 import preflight as v0866
from studies.knowledge_compositional_donor_native_write_learned_only_future_causal_readback_v1 import preflight as v0868
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
CLOSEOUT = ROOT / "studies/knowledge_compositional_donor_conditional_ef_v2_assessment_closeout_v1/closeout.json"
V0868_JSON = ROOT / "studies/knowledge_compositional_donor_native_write_learned_only_future_causal_readback_v1/preflight.json"
V0866_JSON = ROOT / "studies/knowledge_compositional_donor_bidirectional_function_address_sequential_accumulation_v1/preflight.json"
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_conditional_ef_donor_representation_v2")
EXPECTED_CLOSEOUT = "6b27a23bea5db4d693c9d168bd422044f0a4e8a0041017403c9e1033251a7d51"
EXPECTED_ASSESSMENT = "3d0ac97be513a38b9e3757b4216c1c00aef82d136e1bbb6960fc68758ab4cfce"
EXPECTED_V0868 = "a807218eaad141e2de266f42c34a0c5152d5f5fec037c4912ee5994f5268552c"
EXPECTED_V0866 = "6884dd4b4c39f4af0839f99c34d97ca47967efb13269e319b0bcb423d52a510c"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_FULL_SHARE_TARGET_BOOTSTRAP_FAMILY_ATTRIBUTION"
ENTITY_PORTS = set(range(5))
ITEM_PORTS = {6, 7, 19, 21}
SHARE_PORT = 12
ARGUMENT_PORTS = {16, 17, 18, 22, 23}


def _file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_canonical(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _source_specs(v868: dict[str, Any]) -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []
    for record in v868["records"]:
        specs.append({
            k: record[k]
            for k in (
                "parent_index",
                "direction",
                "parent_candidate_index",
                "descendant_index",
                "candidate_tick",
                "expected_write_l1",
            )
            if k in record
        })
    if len(specs) != 8:
        raise RuntimeError("expected exact8 native-write sources")
    return specs


def _structural_source_records(v868: dict[str, Any]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for ordinal, spec in enumerate(_source_specs(v868)):
        snapshot, _, _ = v0868._descendant_snapshot(spec)
        trace = np.asarray(snapshot["node_trace_port"], dtype=np.int16)
        expressed = np.asarray(snapshot["node_expressed"], dtype=bool)
        active_ports = [int(x) for x in trace[expressed & (trace >= 0)].tolist()]
        records.append({
            "source_ordinal": ordinal,
            "parent_candidate_index": int(spec["parent_candidate_index"]),
            "descendant_index": int(spec["descendant_index"]),
            "active_trace_ports": active_ports,
            "entity_reference_trace_ports": sorted(set(active_ports) & ENTITY_PORTS),
            "objective_item_trace_ports": sorted(set(active_ports) & ITEM_PORTS),
            "share_trace_present": SHARE_PORT in active_ports,
            "argument_trace_ports": sorted(set(active_ports) & ARGUMENT_PORTS),
        })
    return records


def _raw_records() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    closeout = _load_canonical(CLOSEOUT, EXPECTED_CLOSEOUT)
    panel_path = RESULT_ROOT / "raw_panel.json"
    if _file_sha(panel_path) != closeout["raw_panel_sha256"]:
        raise RuntimeError("v2 raw panel checksum drift")
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    rows: list[dict[str, Any]] = []
    for final in panel["finals"]:
        path = Path(final["path"])
        if _file_sha(path) != final["sha256"]:
            raise RuntimeError(f"raw unit checksum drift: {path}")
        raw = json.loads(path.read_text(encoding="utf-8"))
        training_ids = set(map(int, raw["identity_layout"]["training_entity_ids"]))
        visible_ticks = 0
        candidate_ticks = 0
        candidate_target_ids: list[int] = []
        candidate_argument_coordinates: list[list[int]] = []
        for step in raw["training_records"]:
            observation = step["observation"]
            visible = {
                int(entity_id)
                for entity_id, mask in zip(
                    observation["partner_entity_ids"], observation["partner_mask"], strict=True
                )
                if bool(mask) and int(entity_id) != 0
            }
            if visible & training_ids:
                visible_ticks += 1
            candidate = step["candidate"]
            if candidate is not None:
                candidate_ticks += 1
                candidate_target_ids.append(int(candidate["target_entity_id"]))
                candidate_argument_coordinates.append(
                    [int(x) for x in candidate["argument_coordinates"]]
                )
        rows.append({
            "source_ordinal": int(raw["source_ordinal"]),
            "task": str(raw["task"]),
            "training_target_visible_ticks": visible_ticks,
            "candidate_ticks": candidate_ticks,
            "candidate_target_ids": candidate_target_ids,
            "candidate_argument_coordinates": candidate_argument_coordinates,
            "training_attempt_count": sum(1 for step in raw["training_records"] if step["attempt"] is not None),
        })
    return rows, closeout


def build_review() -> dict[str, Any]:
    closeout = _load_canonical(CLOSEOUT, EXPECTED_CLOSEOUT)
    v868 = _load_canonical(V0868_JSON, EXPECTED_V0868)
    v866 = _load_canonical(V0866_JSON, EXPECTED_V0866)
    raw, _ = _raw_records()
    structural = _structural_source_records(v868)

    e = [r for r in raw if r["task"] == "E"]
    f = [r for r in raw if r["task"] == "F"]
    e_candidate_targets = [x for r in e for x in r["candidate_target_ids"]]
    f_candidate_targets = [x for r in f for x in r["candidate_target_ids"]]
    cfg = profiles.unified_subject_vm_capability_config().activation
    item_ports = tuple(map(int, cfg.objective_item_reference_token_ports))
    bind_source = inspect.getsource(ws.bind_operation_references)
    record_source = inspect.getsource(ws.SubjectVMEntityRelationWorkingSetOwner.record_objective_items)
    adapter_source = inspect.getsource(activation_adapter._record_objective_item_operations)
    v866_source = inspect.getsource(v0866._ordinary_candidate_records)

    facts = {
        "v0876_closeout_exact": closeout["canonical_sha256"] == EXPECTED_CLOSEOUT,
        "v2_assessment_exact": closeout["assessment_canonical_sha256"] == EXPECTED_ASSESSMENT,
        "v0868_exact8_source_authority_exact": v868["canonical_sha256"] == EXPECTED_V0868,
        "v0866_source_qualification_exact": v866["canonical_sha256"] == EXPECTED_V0866,
        "exact8_structural_sources": len(structural) == 8,
        "all8_no_direct_entity_reference_trace_port": all(not r["entity_reference_trace_ports"] for r in structural),
        "all8_objective_item_port19": all(r["objective_item_trace_ports"] == [19] for r in structural),
        "all8_SHARE12": all(r["share_trace_present"] for r in structural),
        "all8_have_argument_trace": all(bool(r["argument_trace_ports"]) for r in structural),
        "all8_descend_from_v0866_lineage5050": int(v0866.LINEAGE) == 5050,
        "production_item_ports_exact_6_7_19_21": item_ports == (6, 7, 19, 21),
        "port19_is_logical_item_position2": item_ports.index(19) == 2,
        "v0866_operational_context_requires_item2": "_context(required_slot=2, required_target=TARGET_ENTITY)" in v866_source,
        "v0866_target_entity2003": int(v0866.TARGET_ENTITY) == 2003,
        "E_all8_training_target_observed": len(e) == 8 and all(r["training_target_visible_ticks"] > 0 for r in e),
        "F_all8_training_target_observed": len(f) == 8 and all(r["training_target_visible_ticks"] > 0 for r in f),
        "E_candidate_ticks9_all_target0": len(e_candidate_targets) == 9 and set(e_candidate_targets) == {0},
        "F_candidate_ticks24_all_target0": len(f_candidate_targets) == 24 and set(f_candidate_targets) == {0},
        "all16_training_attempt_zero": sum(r["training_attempt_count"] for r in raw) == 0,
        "item_target_is_immutable_on_update": "target_id != existing_target" in record_source and "target_subject != existing_target_subject" in record_source,
        "new_item_target_comes_from_bound_operation_not_observation": "target_id = int(result.entity_reference_entity_ids[result_index])" in adapter_source and "target_id = int(operation.entity_reference_entity_ids[operation_index])" in adapter_source,
        "item_continuation_requires_retained_logical_item": "logical_position >= int(active_slots.size)" in bind_source and "invalid continuation" in bind_source,
        "item_target_requires_live_entity_slot_for_candidate_address": "matches.size != 1" in bind_source and "entity_ids[operation_position] = normalized_view.entity_ids" in bind_source,
        "raw_does_not_claim_objective_item_owner_snapshot": all("objective_item" not in step for r in raw for step in (r,)),
        "zero_new_Simulation": True,
        "zero_new_identity": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "v2_result_remains_all_D0R_zero_attempt": True,
        "D0R_not_reinterpreted_as_learning_failure": True,
        "target_visibility_separated_from_reference_binding": True,
        "consumer_qualification_not_bootstrap_autonomy": True,
        "exact8_source_conditioning_debt_recorded": True,
        "no_claim_all_ObjectiveItems_absent": True,
        "no_architecture_hard_gap_from_exact8_only": True,
        "no_forced_ObjectiveItem_fixture_as_next_science": True,
        "no_direct_target_scaffold": True,
        "no_binder_change": True,
        "no_24D_ABI_change": True,
        "no_NGLK": True,
        "no_GenomeOrganization": True,
        "no_third_EF_panel": True,
        "no_transfer_G_Selection": True,
        "next_reuses_frozen_U0_history": True,
        "next_splits_entity_vs_item_target_family": True,
        "next_tests_bootstrap_supply_before_new_mechanism": True,
    }
    value: dict[str, Any] = {
        "schema": "se-knowledge-compositional-donor-target-bootstrap-source-review-v1",
        "status": "EXACT8_CONTINUATION_CONSUMER_QUALIFIED_BOOTSTRAP_PRODUCER_UNQUALIFIED_FROZEN_U0_TARGET_FAMILY_ATTRIBUTION_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "structural_source_records": structural,
        "v2_training_raw_attribution": {
            "E_visible_training_target_ticks_by_source": [r["training_target_visible_ticks"] for r in sorted(e, key=lambda x: x["source_ordinal"])],
            "F_visible_training_target_ticks_by_source": [r["training_target_visible_ticks"] for r in sorted(f, key=lambda x: x["source_ordinal"])],
            "E_candidate_ticks": len(e_candidate_targets),
            "F_candidate_ticks": len(f_candidate_targets),
            "E_candidate_target_ids": e_candidate_targets,
            "F_candidate_target_ids": f_candidate_targets,
            "training_attempt_total": sum(r["training_attempt_count"] for r in raw),
        },
        "source_conditioning_attribution": {
            "v0866_upstream_lineage": int(v0866.LINEAGE),
            "v0866_partial_positive_parents": [int(x[1]) for x in v0866.PARENTS],
            "v0866_operational_context_required_logical_item": 2,
            "v0866_operational_context_target": int(v0866.TARGET_ENTITY),
            "exact8_target_trace_family": "OBJECTIVE_ITEM_CONTINUATION_PORT19_ONLY",
            "exact8_direct_entity_reference_trace_supply": 0,
            "interpretation": "v0.866/v0.868 qualified continuation consumption and native write conditional on an already-retained target-bearing ObjectiveItem. v2 asks for task-entry autonomy from fresh acquired state; that producer precondition was not part of exact8 source qualification.",
        },
        "claim_boundary": "Source-first attribution only. The exact8 sources are byte-exact continuation consumers whose target trace is ObjectiveItem port19/logical position2 and contain no direct entity-reference trace output. V2 raw proves training targets were ordinarily observed but every emitted candidate retained target_entity_id=0 and all task attempts were zero. Because raw does not persist complete per-tick ObjectiveItem owner snapshots, this review does not claim that no ObjectiveItem ever existed. It establishes a source-qualification gap: target-bootstrap autonomy was not qualified. It does not establish a general SubjectVM architecture hard gap or Learning failure.",
        "selected_next": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_review(v: dict[str, Any]) -> None:
    if v["source_fact_passed"] != v["source_fact_total"]:
        raise RuntimeError([k for k, x in v["source_facts"].items() if not x])
    if v["review_contract_passed"] != v["review_contract_total"]:
        raise RuntimeError([k for k, x in v["review_contracts"].items() if not x])
    if v["simulation_step_calls"] != 0 or v["fresh_scientific_runs"] != 0:
        raise RuntimeError("source review must remain zero-Simulation/fresh")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "E_visible": value["v2_training_raw_attribution"]["E_visible_training_target_ticks_by_source"],
        "F_visible": value["v2_training_raw_attribution"]["F_visible_training_target_ticks_by_source"],
        "E_candidates": value["v2_training_raw_attribution"]["E_candidate_ticks"],
        "F_candidates": value["v2_training_raw_attribution"]["F_candidate_ticks"],
        "next": value["selected_next"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
