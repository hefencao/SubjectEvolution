"""Read-only ownership audit for KNOW-CONTROL-01.

The project already contains a legacy KnowledgeSystem.  This audit exists to
prevent a new knowledge middleware/route from being invented merely because
knowledge propagation is being reintroduced as a comparison control after
SG-57.  It checks that the existing transfer, outcome-learning and policy
publication owners are still present and that policy rejects simultaneous
legacy-knowledge and SubjectVM optional action residuals.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, fields
import inspect
from typing import Any

from se.cfg import KnowledgeConfig
from se.knowledge import KnowledgeSystem
from se.knowledge.policy import build_knowledge_policy_plan
from se.policy import ParametricPolicy

SCHEMA = "se-knowledge-control-owner-audit-v1"


@dataclass(frozen=True)
class KnowledgeControlOwnerAudit:
    schema: str
    transfer_plan_owner_present: bool
    transfer_commit_owner_present: bool
    local_outcome_commit_owner_present: bool
    published_observation_owner_present: bool
    knowledge_policy_builder_present: bool
    policy_influence_config_present: bool
    transfer_probability_config_present: bool
    transfer_cost_config_present: bool
    subject_vm_and_legacy_knowledge_residual_mutually_exclusive: bool
    new_runtime_owner_required: bool
    control_mode: str


def audit_knowledge_control_owner() -> dict[str, Any]:
    cfg_fields = {field.name for field in fields(KnowledgeConfig)}
    policy_source = inspect.getsource(ParametricPolicy.decide)
    result = KnowledgeControlOwnerAudit(
        schema=SCHEMA,
        transfer_plan_owner_present=hasattr(KnowledgeSystem, "plan_transfers"),
        transfer_commit_owner_present=hasattr(KnowledgeSystem, "commit_transfers"),
        local_outcome_commit_owner_present=hasattr(KnowledgeSystem, "commit_outcomes"),
        published_observation_owner_present=hasattr(KnowledgeSystem, "publish"),
        knowledge_policy_builder_present=callable(build_knowledge_policy_plan),
        policy_influence_config_present="policy_influence_enabled" in cfg_fields,
        transfer_probability_config_present="transfer_probability" in cfg_fields,
        transfer_cost_config_present={
            "transfer_base_energy_cost",
            "transfer_energy_per_byte",
            "receive_energy_per_byte",
        }.issubset(cfg_fields),
        subject_vm_and_legacy_knowledge_residual_mutually_exclusive=(
            "multiple optional action-routing owners reached policy" in policy_source
        ),
        new_runtime_owner_required=False,
        control_mode="reuse-existing-legacy-knowledge-route-mutually-exclusive-v1",
    )
    return asdict(result)


__all__ = ["KnowledgeControlOwnerAudit", "SCHEMA", "audit_knowledge_control_owner"]
