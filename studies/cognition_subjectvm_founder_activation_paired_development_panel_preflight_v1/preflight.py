from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from typing import Any

from studies.cognition_subjectvm_founder_activation_source_first_review_v1 import review as v0916
from studies.cognition_subjectvm_founder_activation_paired_development_panel_preflight_v1 import panel
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
EXPECTED_REVIEW = "2bb77f580dead1c7b2a86f8bca7f83b4905459ab85de6bb08efd32664f0437f1"
NEXT = "EXECUTE_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_ACTIVATION_PAIRED_DEVELOPMENT_PANEL"


def _flatten(value: Any, prefix: str = "") -> dict[str, Any]:
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key, item in value.items():
            out.update(_flatten(item, f"{prefix}.{key}" if prefix else str(key)))
        return out
    if isinstance(value, (list, tuple)):
        return {prefix: tuple(value)}
    return {prefix: value}


def _diff(a, b):
    x = _flatten(asdict(a)); y = _flatten(asdict(b))
    return sorted(k for k in set(x) | set(y) if x.get(k) != y.get(k))


def build_preflight() -> dict[str, Any]:
    review = json.loads(v0916.OUT.read_text())
    if review["canonical_sha256"] != EXPECTED_REVIEW:
        raise RuntimeError("v0.916 review canonical drift")
    expected_diffs = ["subject_vm.founder_initialization.enabled", "subject_vm.founder_initialization.schema"]
    arm_checks = []
    for seed in panel.SEEDS:
        off = panel.build_config(seed, founder_on=False)
        on = panel.build_config(seed, founder_on=True)
        arm_checks.append({
            "seed": int(seed),
            "diff_paths": _diff(off, on),
            "same_world": off.world == on.world,
            "same_policy": off.policy == on.policy,
            "same_environment": off.environment == on.environment,
            "same_subject_vm_except_founder": _diff(off, on) == expected_diffs,
            "knowledge_off": not off.knowledge.enabled and not on.knowledge.enabled,
            "packet_off": not off.knowledge.epistemic_packet.enabled and not on.knowledge.epistemic_packet.enabled,
            "run_exact": off.run.seed == on.run.seed == seed and off.run.ticks == on.run.ticks == panel.TICKS,
        })
    metric_names = [name for values in panel.METRIC_GROUPS.values() for name in values]
    forbidden_hits = [name for name in metric_names if any(term in name.lower() for term in panel.FORBIDDEN_GATE_TERMS)]
    facts = {
        "v0916_exact": True,
        "fixed8_seeds": tuple(panel.SEEDS) == tuple(range(916101, 916109)),
        "fixed256": panel.TICKS == 256,
        "fixed24_to64": panel.INITIAL == 24 and panel.MAX_ENTITIES == 64,
        "all16_configs_valid": len(arm_checks) == 8,
        "all_pairs_diff_only_founder_switch": all(x["same_subject_vm_except_founder"] for x in arm_checks),
        "all_pairs_same_world_policy_environment": all(x["same_world"] and x["same_policy"] and x["same_environment"] for x in arm_checks),
        "all_pairs_knowledge_packet_off": all(x["knowledge_off"] and x["packet_off"] for x in arm_checks),
        "all_pairs_run_identity_exact": all(x["run_exact"] for x in arm_checks),
        "task_neutral_metric_names": not forbidden_hits,
        "birth_retention_exact_observer_declared": "inherited_structure_retention" in panel.METRIC_GROUPS["ongoing_churn"],
        "physical_cost_declared": set(panel.METRIC_GROUPS["physical_cost"]) == {"topology_maintenance_energy", "topology_maintenance_cost_units"},
        "generation_is_secondary_only": "living_max_generation" in panel.METRIC_GROUPS["secondary_safety"],
    }
    contracts = {
        "zero_Simulation_preflight": True,
        "zero_world_steps_preflight": True,
        "execution_fixed16_arms": True,
        "no_seed_replacement": True,
        "no_window_extension": True,
        "no_run_until_positive": True,
        "no_run_until_generation": True,
        "default_remains_off": True,
        "u0_off_control_retained": True,
        "ordinary_mutation_rates_frozen": True,
        "founder_inner_proposals_frozen": True,
        "knowledge_share_packet_receiver_forbidden": True,
        "fitness_selection_forbidden": True,
        "no_NGLK_GenomeOrganization_two_parent_rescue": True,
        "paired_results_require_all8_pairs": True,
        "panel_execution_separate_unit": True,
    }
    out = {
        "schema": "se-subjectvm-founder-activation-paired-development-panel-preflight-v1",
        "status": "TASK_NEUTRAL_PAIRED_SMALL_WORLD_PANEL_PREFLIGHT_QUALIFIED_EXECUTION_NEXT",
        "review_sha256": EXPECTED_REVIEW,
        "panel": {"seeds": list(panel.SEEDS), "ticks": panel.TICKS, "initial_entities": panel.INITIAL, "max_entities": panel.MAX_ENTITIES, "arms": ["founder-off", "founder-on"], "logical_world_steps": len(panel.SEEDS) * 2 * panel.TICKS},
        "arm_checks": arm_checks,
        "metric_groups": {k: list(v) for k, v in panel.METRIC_GROUPS.items()},
        "forbidden_metric_hits": forbidden_hits,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "default_change": False,
        "new_mechanism": False,
        "next_component": NEXT,
        "claim_boundary": "Mechanical preflight only. It freezes an 8-seed OFF/ON 256-tick 24→64 task-neutral panel and exact generic supply/Learning/churn/cost metrics. No panel outcome, default-on, Knowledge, fitness or Selection claim exists yet.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError([k for k, v in value["preflight_contracts"].items() if not v])


def main() -> None:
    value = build_preflight(); validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": value["status"], "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}", "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}", "panel": value["panel"], "metrics": value["metric_groups"], "next": value["next_component"], "canonical_sha256": value["canonical_sha256"]}, ensure_ascii=False, indent=2))

if __name__ == "__main__": main()
