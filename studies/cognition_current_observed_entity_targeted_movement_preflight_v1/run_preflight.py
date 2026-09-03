"""Rebuild the zero-Simulation current-observed targeted movement preflight."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any
import numpy as np

from se.intents import FailureReason
from se.policy import Action
from prototype import (
    plan_current_observed_entity_targeted_move_social,
    validate_mediator_compatibility,
)

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
REPORT = STUDY / "preflight.json"
PARENT_REVIEW = ROOT / "studies/role_neutral_heterotypic_contact_owner_admission_v1/review.json"
PARENT_REVIEW_FILE_SHA = "8b041d383cdacccb343b25c2f5a59376df128eed3dbd532b8510fc23139a2884"
PARENT_REVIEW_CANONICAL = "c5fea4fdafff22aa35c53e16b1a139e776ea78a6442b6aef960a862f29ff4661"

SOURCE_TOKENS = {
    "src/se/intents.py": ("target_entity_id", "candidate_route", "candidate_action != int(policy_intents.action[position])"),
    "src/se/execution.py": ("FailureReason.INVALID_TARGET", "Movement is deliberately left as", "materialize_intent_targets"),
    "src/se/runtime/sim.py": ("movable_rows = np.flatnonzero(movable_actions & resolutions.success)", "moved_now[movers] = True", "movement_cost_with_power"),
    "src/se/information.py": ("partner_entity_id = np.where", "partner_mask", "InformationObservation"),
    "src/se/env/spatial.py": ("offsets = xp.asarray", "NEIGHBOR_SAMPLE", "One deterministic retry when self is sampled"),
    "src/se/runtime/subject_vm_activation.py": ("stable partner identities", "observed_entity_ids", "record_candidate_references"),
    "src/se/subjects/object_movement_mediation.py": ("does not create a new action category", "replace(decision, direction_x=out_x, direction_y=out_y)", "signed_strength"),
    "src/se/cfg.py": ("subject_object_movement_mediation_schema", "movement mediation requires enabled ENV-D object observation"),
    "src/se/gpu_runtime.py": ("need_host_information", "partner_entity_id=self._download", "subject_vm_potential_provider"),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(payload: dict[str, Any]) -> str:
    unsigned = {k:v for k,v in payload.items() if k != "canonical_sha256"}
    raw = json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    return hashlib.sha256(raw).hexdigest()


def _source_contract() -> dict[str, Any]:
    out={}
    for rel,tokens in SOURCE_TOKENS.items():
        p=ROOT/rel; text=p.read_text(encoding="utf-8")
        missing=[token for token in tokens if token not in text]
        if missing:
            raise ValueError(f"source contract drift in {rel}: {missing}")
        out[rel]={"file_sha256":sha(p),"required_tokens":list(tokens)}
    return out


def _mechanical_cases() -> dict[str, Any]:
    active=np.asarray([0,1,2],dtype=np.int32)
    common=dict(
        active_indices=active,
        carrier_indices=active.copy(),
        actions=np.asarray([Action.MOVE_SOCIAL,Action.MOVE_SOCIAL,Action.MOVE_RESOURCE],dtype=np.int16),
        candidate_route=np.asarray([True,False,True]),
        target_entity_ids=np.asarray([202,0,201],dtype=np.uint64),
        target_indices=np.asarray([1,-1,0],dtype=np.int32),
        partner_entity_ids=np.asarray([[202,202,0],[101,0,0],[101,0,0]],dtype=np.uint64),
        partner_mask=np.asarray([[True,True,False],[True,False,False],[True,False,False]]),
        world_entity_ids=np.asarray([101,202,303,0],dtype=np.uint64),
        world_alive=np.asarray([True,True,True,False]),
        world_x=np.asarray([0.5,99.5,50.0,0.0]),world_y=np.asarray([10.0,10.0,50.0,0.0]),
        base_direction_x=np.asarray([0.25,0.5,0.75],dtype=np.float32),base_direction_y=np.asarray([0.75,0.5,0.25],dtype=np.float32),
        world_width=100.0,world_height=100.0,periodic=True,
    )
    good=plan_current_observed_entity_targeted_move_social(**common)
    hidden=dict(common); hidden["partner_mask"]=common["partner_mask"].copy(); hidden["partner_mask"][0]=False
    unseen=plan_current_observed_entity_targeted_move_social(**hidden)
    coloc=dict(common); coloc["world_x"]=common["world_x"].copy(); coloc["world_y"]=common["world_y"].copy(); coloc["world_x"][1]=coloc["world_x"][0]; coloc["world_y"][1]=coloc["world_y"][0]
    at=plan_current_observed_entity_targeted_move_social(**coloc)
    return {
        "periodic_wrap":{"requested":bool(good.requested[0]),"valid":bool(good.valid[0]),"direction":[float(good.direction_x[0]),float(good.direction_y[0])]},
        "not_current":{"requested":bool(unseen.requested[0]),"valid":bool(unseen.valid[0]),"success":bool(unseen.success[0]),"failure_reason":int(unseen.failure_reason[0])},
        "colocated":{"valid":bool(at.valid[0]),"success":bool(at.success[0]),"at_target":bool(at.at_target[0]),"direction":[float(at.direction_x[0]),float(at.direction_y[0])]},
        "duplicate_detected_slots_membership":bool(good.current_observed[0]),
        "unparameterized_direction_exact":bool(np.array_equal(good.direction_x[1:],common["base_direction_x"][1:]) and np.array_equal(good.direction_y[1:],common["base_direction_y"][1:])),
    }


def build_preflight() -> dict[str, Any]:
    if sha(PARENT_REVIEW) != PARENT_REVIEW_FILE_SHA:
        raise ValueError("parent review file drift")
    parent=json.loads(PARENT_REVIEW.read_text())
    if parent.get("review_canonical_sha256") != PARENT_REVIEW_CANONICAL:
        raise ValueError("parent review canonical drift")
    validate_mediator_compatibility(entity_target_schema="current-observed-entity-targeted-move-social-v1",object_movement_schema="disabled")
    cases=_mechanical_cases()
    if cases["periodic_wrap"] != {"requested":True,"valid":True,"direction":[-1.0,0.0]}:
        raise ValueError("periodic bearing preflight failed")
    if cases["not_current"]["success"] or cases["not_current"]["failure_reason"] != int(FailureReason.INVALID_TARGET):
        raise ValueError("not-current target did not fail closed")
    payload={
        "schema":"subjectevolution-current-observed-entity-targeted-movement-preflight-v1",
        "study_id":"PREFLIGHT_SUBJECT_GRAPH_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_MEDIATION",
        "evidence_class":"MECHANICAL_PREFLIGHT",
        "parent_review":{"path":str(PARENT_REVIEW.relative_to(ROOT)),"canonical_sha256":PARENT_REVIEW_CANONICAL,"file_sha256":PARENT_REVIEW_FILE_SHA},
        "source_contract":_source_contract(),
        "mechanical_cases":cases,
        "admitted_engineering_contract":{
            "config_schema":"current-observed-entity-targeted-move-social-v1",
            "default_off":True,
            "canonical_action":"MOVE_SOCIAL",
            "candidate_route_required":True,
            "nonzero_stable_target_required":True,
            "ordinary_action_resampled":False,
            "current_detected_partner_exact_identity_membership_required":True,
            "duplicate_detected_slots_allowed":True,
            "retained_but_not_current_target":"INVALID_TARGET_FAIL_CLOSED_NO_GPS",
            "missing_dead_remapped_self_target":"INVALID_TARGET_FAIL_CLOSED",
            "alternate_target_fallback":False,
            "group_direction_fallback_for_targeted_invalid":False,
            "periodic_geometry":"minimum-image-delta-v1",
            "colocated_target":"SUCCESSFUL_ZERO_TRANSLATION_PAID_MOVEMENT_ATTEMPT",
            "unparameterized_move_social_exact":True,
            "ordinary_movement_cost_owner_reused":True,
            "new_target_search_or_sensing_radius":False,
            "hidden_structure_genotype_lineage_fitness_input":False,
            "preferred_runtime_seam":"post-resolver-pre-world-commit-common-host-movement-plan-v1",
            "action_resolution_snapshot_extension_required":False,
            "separate_gpu_algorithm_required":False,
            "global_all_pairs_required":False,
            "subject_object_movement_mediation_v1_coenable":"REJECT_CONFIG_MUTUALLY_EXCLUSIVE_NO_DOUBLE_STEERING",
            "shared_runtime_implementation_in_this_preflight":False,
        },
        "engineering_impact_expectation":{
            "shared_runtime_change_required":True,
            "config_change_required":True,
            "version_advance_required":True,
            "full_validation_required":True,
            "expected_next_version":"0.279.0",
            "checkpoint_schema_change_expected":False,
            "new_persistent_state_expected":False,
            "gpu_host_transfer_expansion_expected":False,
        },
        "claim_boundary":{
            "simulation_runs":0,"simulation_step_calls":0,"fresh_scientific_sources":0,"shared_runtime_changes":0,
            "heterotypic_contact_effect_qualified":False,"reproduction_effect_qualified":False,"fitness_effect_qualified":False,
            "selection_qualification":False,"V7_authorized":False,
            "mate_search_admitted":False,"nonlocal_tracking_admitted":False,
        },
        "classification":"MECHANICAL_PREFLIGHT_QUALIFIED_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_DEFAULT_OFF_ENGINEERING_ADMITTED_SELECTION_HOLD",
        "next_p0":"ENGINEER_DEFAULT_OFF_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_MEDIATION",
    }
    payload["canonical_sha256"]=canonical(payload)
    return payload


def main() -> None:
    payload=build_preflight()
    REPORT.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":"PASS","classification":payload["classification"],"canonical_sha256":payload["canonical_sha256"],"next_p0":payload["next_p0"],"simulation_step_calls":0},ensure_ascii=False))

if __name__ == "__main__": main()
