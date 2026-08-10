"""Typed experiment interventions and protocol boundaries.

The registry keeps causal observation interventions separate from direct
action replacement.  The latter remains useful for demos and stress tests,
but is deliberately unavailable to the default scientific protocol.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ExperimentMode(str, Enum):
    SCIENTIFIC = "scientific"
    ENTERTAINMENT = "entertainment"


class InterventionKind(str, Enum):
    INTRODUCE_EXISTENCE = "introduce-existence"
    MODIFY_EXISTENCE = "modify-existence"
    MODIFY_ENVIRONMENT = "modify-environment"
    MODIFY_RULES = "modify-rules"
    DIRECT_ACTION = "direct-action"


@dataclass(frozen=True)
class InterventionSpec:
    name: str
    kind: InterventionKind
    target_scope: str
    aliases: tuple[str, ...] = ()
    direct_action_control: bool = False
    scientific_allowed: bool = True

    def require_mode(self, mode: ExperimentMode) -> None:
        if mode is ExperimentMode.SCIENTIFIC and not self.scientific_allowed:
            raise ValueError(
                f"Intervention '{self.name}' directly replaces actions and is not "
                "valid in scientific mode; explicitly use entertainment mode."
            )


INTERVENTIONS = (
    InterventionSpec(
        "disable-social-control",
        InterventionKind.MODIFY_EXISTENCE,
        "social-controller-output",
        aliases=("social-control-off",),
    ),
    InterventionSpec(
        "cut-social-connections",
        InterventionKind.MODIFY_EXISTENCE,
        "social-relations-and-direct-messages",
        aliases=("cut-social",),
    ),
    InterventionSpec(
        "shuffle-memory",
        InterventionKind.MODIFY_EXISTENCE,
        "entity-memory-state",
    ),
    InterventionSpec(
        "ablate-working-memory",
        InterventionKind.MODIFY_EXISTENCE,
        "quantized-working-memory-state-and-updates",
        aliases=("working-memory-off",),
    ),
    InterventionSpec(
        "bypass-sparse-selection",
        InterventionKind.MODIFY_RULES,
        "ephemeral-knowledge-topk-selector",
        aliases=("selection-off", "topk-off"),
    ),
    InterventionSpec(
        "neutralize-elastic-capacities",
        InterventionKind.MODIFY_RULES,
        "inherited-effective-memory-knowledge-relation-attention-capacities",
        aliases=("elastic-capacities-off", "capacity-expression-neutral"),
    ),
    InterventionSpec(
        "neutralize-functional-module-coupling-output",
        InterventionKind.MODIFY_RULES,
        "feed-forward-functional-module-signal-coupling-output",
        aliases=("functional-module-coupling-off", "module-coupling-off"),
    ),
    InterventionSpec(
        "neutralize-functional-module-embodied-output",
        InterventionKind.MODIFY_RULES,
        "locomotion-signal-repair-functional-module-output",
        aliases=("functional-module-embodied-off", "module-embodied-off"),
    ),
    InterventionSpec(
        "neutralize-functional-module-physiology-output",
        InterventionKind.MODIFY_RULES,
        "physiology-regulatory-functional-module-output",
        aliases=("functional-module-physiology-off", "module-physiology-off"),
    ),
    InterventionSpec(
        "block-physiology-messenger-receptors",
        InterventionKind.MODIFY_RULES,
        "whole-body-regulatory-messenger-receptors",
        aliases=("physiology-receptor-blockade", "messenger-receptors-off"),
    ),
    InterventionSpec(
        "neutralize-functional-modules",
        InterventionKind.MODIFY_RULES,
        "expression-gated-contextual-harvest-module-output",
        aliases=("functional-modules-off", "module-expression-neutral"),
    ),
    InterventionSpec(
        "neutralize-functional-module-0",
        InterventionKind.MODIFY_RULES,
        "expression-gated-contextual-harvest-module-0-output",
        aliases=("functional-module-0-off", "module-0-expression-neutral"),
    ),
    InterventionSpec(
        "neutralize-functional-module-1",
        InterventionKind.MODIFY_RULES,
        "expression-gated-contextual-harvest-module-1-output",
        aliases=("functional-module-1-off", "module-1-expression-neutral"),
    ),
    InterventionSpec(
        "neutralize-functional-module-2",
        InterventionKind.MODIFY_RULES,
        "expression-gated-contextual-harvest-module-2-output",
        aliases=("functional-module-2-off", "module-2-expression-neutral"),
    ),
    InterventionSpec(
        "neutralize-functional-module-3",
        InterventionKind.MODIFY_RULES,
        "expression-gated-contextual-harvest-module-3-output",
        aliases=("functional-module-3-off", "module-3-expression-neutral"),
    ),
    InterventionSpec(
        "neutralize-resource-affinity",
        InterventionKind.MODIFY_RULES,
        "inherited-four-resource-affinity-expression",
        aliases=("resource-affinity-off", "affinity-off"),
    ),
    InterventionSpec(
        "neutralize-resource-sensing-radius",
        InterventionKind.MODIFY_RULES,
        "inherited-resource-gradient-sensing-radius",
        aliases=("resource-sensing-radius-one", "sensing-radius-neutral"),
    ),
    InterventionSpec(
        "neutralize-resource-conversion-allocation",
        InterventionKind.MODIFY_RULES,
        "inherited-fixed-total-four-resource-conversion-allocation",
        aliases=("resource-conversion-uniform", "conversion-allocation-neutral"),
    ),
    InterventionSpec(
        "neutralize-resource-store-allocation",
        InterventionKind.MODIFY_RULES,
        "inherited-fixed-total-four-resource-store-allocation",
        aliases=("resource-store-uniform", "store-allocation-neutral"),
    ),
    InterventionSpec(
        "neutralize-conservative-offspring-endowment",
        InterventionKind.MODIFY_RULES,
        "inherited-parent-to-offspring-energy-transfer-return",
        aliases=("offspring-endowment-off", "reproduction-investment-return-off"),
    ),
    InterventionSpec(
        "neutralize-external-resource-recycling",
        InterventionKind.MODIFY_RULES,
        "future-same-channel-residue-deposition-diffusion-and-release",
        aliases=("external-recycling-off", "resource-recycling-off"),
    ),
    InterventionSpec(
        "neutralize-spatial-processing-support",
        InterventionKind.MODIFY_RULES,
        "phase-shifted-four-channel-processing-support",
        aliases=("processing-support-off", "spatial-processing-off"),
    ),
    InterventionSpec(
        "reverse-spatial-processing-support",
        InterventionKind.MODIFY_RULES,
        "phase-shifted-four-channel-processing-support-orientation",
        aliases=("processing-support-reversed", "reverse-processing-support"),
    ),
    InterventionSpec(
        "neutralize-danger-evidence",
        InterventionKind.MODIFY_RULES,
        "inherited-direct-vs-mortality-trace-evidence-expression",
        aliases=("danger-evidence-off", "danger-mix-off"),
    ),
    InterventionSpec(
        "disable-knowledge-policy",
        InterventionKind.MODIFY_RULES,
        "knowledge-policy-residual-publication",
        aliases=("knowledge-residual-off", "knowledge-policy-off"),
    ),
    InterventionSpec(
        "shuffle-knowledge-feedback-correspondence",
        InterventionKind.MODIFY_RULES,
        "knowledge-action-context-to-objective-consequence-correspondence",
        aliases=("shuffle-knowledge-feedback", "feedback-correspondence-shuffle"),
    ),
    InterventionSpec(
        "shuffle-subject-vm-feedback-correspondence",
        InterventionKind.MODIFY_RULES,
        "subject-vm-holder-to-settled-feedback-event-correspondence",
        aliases=("shuffle-subject-vm-feedback", "subject-vm-feedback-correspondence-shuffle"),
    ),
    InterventionSpec(
        "shuffle-subject-vm-feedback-consequence-correspondence",
        InterventionKind.MODIFY_RULES,
        "subject-vm-own-action-to-objective-consequence-correspondence",
        aliases=(
            "shuffle-subject-vm-feedback-consequence",
            "subject-vm-feedback-consequence-correspondence-shuffle",
        ),
    ),
    InterventionSpec(
        "disable-knowledge-transfer",
        InterventionKind.MODIFY_RULES,
        "future-knowledge-copy-transfer",
        aliases=("knowledge-transfer-off", "transfer-off"),
    ),
    InterventionSpec(
        "freeze-group-refresh",
        InterventionKind.MODIFY_RULES,
        "social-group-label-refresh",
        aliases=("group-refresh-off", "freeze-groups"),
    ),
    InterventionSpec(
        "freeze-genotype",
        InterventionKind.MODIFY_RULES,
        "inheritance-mutation-rule",
        aliases=("freeze-genetic-expression",),
    ),
    InterventionSpec(
        "reverse-resource-geography",
        InterventionKind.MODIFY_ENVIRONMENT,
        "resource-spatial-fields-and-future-seasonal-template",
        aliases=("resource-geography-reversal", "resource-spatial-reversal"),
    ),
    InterventionSpec(
        "reverse-environment",
        InterventionKind.MODIFY_ENVIRONMENT,
        "resource-and-danger-spatial-fields",
        aliases=("environment-reversal",),
    ),
    InterventionSpec(
        "independent-foraging-override",
        InterventionKind.DIRECT_ACTION,
        "carrier-action-decision",
        aliases=("restore-autonomy", "restore-foraging-autonomy"),
        direct_action_control=True,
        scientific_allowed=False,
    ),
)

_BY_NAME = {
    alias: spec
    for spec in INTERVENTIONS
    for alias in (spec.name, *spec.aliases)
}


def normalize_intervention_name(name: str) -> str:
    return name.strip().lower().replace("_", "-")


def resolve_intervention(name: str) -> InterventionSpec:
    normalized = normalize_intervention_name(name)
    try:
        return _BY_NAME[normalized]
    except KeyError as exc:
        choices = ", ".join(spec.name for spec in INTERVENTIONS)
        raise ValueError(f"Unknown intervention. Expected one of: {choices}.") from exc


def intervention_names(*, mode: ExperimentMode | None = None) -> tuple[str, ...]:
    return tuple(
        spec.name
        for spec in INTERVENTIONS
        if mode is None or mode is ExperimentMode.ENTERTAINMENT or spec.scientific_allowed
    )


__all__ = [
    "ExperimentMode",
    "INTERVENTIONS",
    "InterventionKind",
    "InterventionSpec",
    "intervention_names",
    "normalize_intervention_name",
    "resolve_intervention",
]
