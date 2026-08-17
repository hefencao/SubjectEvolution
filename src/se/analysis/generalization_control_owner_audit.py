"""Machine-readable owner audit for GEN-CONTROL-01.

The audit distinguishes an experiment-only generalization comparison from a
new production/SubjectVM owner.  Existing K3 and latent knowledge routes both
require exact context-key identity; G4 shows same-runtime learning across two
disjoint Action recodings, while SG-51 shows learned SG-38/44 edge state does
not zero-shot transfer across Action recoding.  The missing observation is
therefore unseen-but-structurally-related context reuse, not another exact
lookup route.
"""
from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

from ..knowledge import latent as latent_module
from ..knowledge import policy as policy_module

PROJECT_ROOT = Path(__file__).resolve().parents[3]
G4_ASSESSMENT = PROJECT_ROOT / "studies/d1z_subject_vm_value_action_context_generalization_g4_v1/final/sg11g4_assessment.json"
SG51_REPORT = PROJECT_ROOT / "studies/d1z_subject_vm_original_attribution_cross_recoding_generalization_sg51_v1/frozen/development_report.json"


def audit_generalization_control_owner() -> dict[str, Any]:
    g4 = json.loads(G4_ASSESSMENT.read_text(encoding="utf-8"))
    sg51 = json.loads(SG51_REPORT.read_text(encoding="utf-8"))
    exact_src = inspect.getsource(policy_module.build_knowledge_policy_plan)
    latent_src = inspect.getsource(latent_module.build_latent_router_batch)
    exact_match_token = "observation.context_keys[copy_rows] == contexts[active_rows]"
    latent_match_token = "observation.context_keys[observation_rows] == contexts[active_rows]"
    return {
        "schema": "se-generalization-control-owner-audit-v1",
        "existing_exact_context_k3_requires_identity": exact_match_token in exact_src,
        "existing_latent_route_requires_context_identity": latent_match_token in latent_src,
        "g4_status": str(g4["status"]),
        "g4_source_count": int(g4["source_count"]),
        "g4_forward_qualified_source_count": int(g4["forward_qualified_source_count"]),
        "g4_reversal_qualified_source_count": int(g4["reversal_qualified_source_count"]),
        "sg51_status": str(sg51["status"]),
        "sg51_source_count": int(sg51["source_count"]),
        "sg51_cross_recoding_generalization_supported_source_count": int(
            sg51["cross_recoding_generalization_supported_source_count"]
        ),
        "unseen_structurally_related_context_reuse_already_qualified": False,
        "new_subject_vm_owner_required_for_control": False,
        "shared_runtime_change_required_for_control": False,
        "comparison_side_mechanism_admission": "ADMITTED-EXPERIMENT-ONLY",
        "mechanism_kind": "generalization_route",
        "existing_mechanisms_inadequate_reason": (
            "Both existing legacy knowledge policy builders filter by exact context-key identity; "
            "G4 qualifies learning under separate concrete recodings but not unseen-combination reuse, "
            "and SG-51 shows concrete learned edge state does not zero-shot cross-recoding transfer."
        ),
        "claim_boundary": (
            "Owner audit only. It authorizes a bounded experiment-side factorized generalization "
            "comparison, not a production route, SubjectVM prediction owner, or topology mechanism."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(audit_generalization_control_owner(), indent=2, sort_keys=True))
