"""SG-45A: route audit for attribution learning × inheritance × later selection.

This is observer-only and runs no world.  It freezes the ownership boundary before
opening a multi-generation experiment after SG-44:

- SG-44 qualifies bounded distributed ThoughtEvent attribution in lifetime learning.
- SubjectVM learned deltas are phenotype state and reset at birth.
- generic graph/plasticity participation is heritable.
- legacy knowledge-residual policy is forbidden alongside SubjectVM action residuals.
- F1 already demonstrates a heritable-learning-structure/lifetime-plasticity mechanism,
  but its ecological selection direction is not yet formally qualified.

Therefore the next component must first close a non-Lamarckian birth bridge: inherit
learning capacity, not acquired causal content; then let the child relearn from its own
experience, including a causal-world reversal.  Only after that may the project return
to multi-generation catalytic selection.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

SCHEMA = "se-subject-vm-attribution-learning-inheritance-route-sg45-v1"

SG44_ASSESSMENT = Path("studies/d1z_subject_vm_original_attribution_distributed_boundary_sg44_v1/formal/formal_assessment.json")
F1_V15 = Path("studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V15_CAUSAL_ANCESTRY_SELECTION_REPLICATION_ASSESSMENT.json")
F1_V16 = Path("studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V16_SHARED_WORLD_SELECTION_ASSESSMENT.json")
F1_V17 = Path("studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V17_CONTEXT_REVERSAL_BOUNDED_ASSESSMENT.json")
STORAGE = Path("src/se/subject_vm/storage.py")
RUNTIME = Path("src/se/subject_vm/runtime.py")
PARTITIONED_VM = Path("docs/PARTITIONED_SUBJECT_GRAPH_VM.md")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_audit() -> dict[str, Any]:
    sg44 = json.loads(SG44_ASSESSMENT.read_text(encoding="utf-8"))
    f15 = json.loads(F1_V15.read_text(encoding="utf-8"))
    f16 = json.loads(F1_V16.read_text(encoding="utf-8"))
    f17 = json.loads(F1_V17.read_text(encoding="utf-8"))
    storage_text = STORAGE.read_text(encoding="utf-8")
    runtime_text = RUNTIME.read_text(encoding="utf-8")
    partitioned = PARTITIONED_VM.read_text(encoding="utf-8")

    learned_is_phenotype = "Lifetime plasticity is phenotype state, not inherited graph structure." in storage_text
    birth_owner_exists = "def inherit_births(" in runtime_text and "inherit_birth_rows(" in runtime_text
    legacy_conflict = "legacy knowledge residual" in partitioned and "不得作为竞争 residual owner 同时执行" in partitioned
    sg44_ok = bool(sg44.get("qualified")) and sg44.get("status") == "QUALIFIED-BOUNDED-DISTRIBUTED-THOUGHTEVENT-ATTRIBUTION"
    f1_mechanism_exists = f17.get("status") == "CONTEXT-REVERSAL-MECHANISM-QUALIFIED-FORMAL-SELECTION-PENDING"
    f1_selection_not_qualified = (not bool(f15.get("qualified"))) and (not bool(f16.get("qualified")))

    status = (
        "ROUTE-AUTHORIZED-NONLAMARCKIAN-ATTRIBUTION-LEARNING-INHERITANCE-BRIDGE"
        if all((learned_is_phenotype, birth_owner_exists, legacy_conflict, sg44_ok, f1_mechanism_exists, f1_selection_not_qualified))
        else "ROUTE-HOLD-ATTRIBUTION-LEARNING-INHERITANCE-OWNER-INCOMPLETE"
    )

    return {
        "schema": SCHEMA,
        "status": status,
        "observer_only": True,
        "source_sha256": {str(p): _sha(p) for p in (SG44_ASSESSMENT, F1_V15, F1_V16, F1_V17, STORAGE, RUNTIME, PARTITIONED_VM)},
        "frozen_evidence": {
            "sg44_distributed_attribution_qualified": sg44_ok,
            "sg44_qualified_source_count": int(sg44.get("qualified_source_count", -1)),
            "lifetime_learned_delta_is_non_lamarckian_phenotype_state": learned_is_phenotype,
            "ordinary_subject_vm_birth_inheritance_owner_exists": birth_owner_exists,
            "legacy_knowledge_residual_forbidden_as_parallel_subject_vm_action_owner": legacy_conflict,
            "f1_lifetime_learning_mechanism_available": f1_mechanism_exists,
            "f1_v15_selection_direction_qualified": bool(f15.get("qualified")),
            "f1_v16_shared_world_selection_qualified": bool(f16.get("qualified")),
        },
        "route_decision": {
            "next_component": "non-Lamarckian attribution-learning birth inheritance bridge",
            "inherit": "base Subject Graph structure + plasticity participation / learning capacity",
            "must_reset": "lifetime learned node/edge deltas + dynamic eligibility + ThoughtEvent history",
            "child_requirement": "relearn distributed attribution from the child's own robbery experience, including parent->child causal-world reversal",
            "legacy_knowledge_route_reactivation_allowed": False,
            "learned_content_direct_genetic_copy_allowed": False,
            "catalytic_selection_authorized_after_this_audit_alone": False,
        },
        "claim_boundary": "route audit only; no new world, no new network layer, no prediction/generalization/topology qualification",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="SG-45 attribution-learning inheritance route audit")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = build_audit()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "output": str(args.output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
