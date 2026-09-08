from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0850 = ROOT / "studies/cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1/preflight.json"
V0848 = ROOT / "studies/cognition_subject_vm_post86d_operation_consumer_compatible_functional_replay_v1/preflight.json"
V0847 = ROOT / "studies/cognition_subject_vm_post86d_target_parameter_necessity_review_v1/review.json"
EXPECTED_V0850 = "ad53c097dfaed931fdf4d887c1dd51892f83428d736e73276282bde08ea4663a"
EXPECTED_V0848 = "e4a3504e72c1d36d9a58728220cdfc46474bb6eb7137ad50faf41706f2b772b7"
EXPECTED_V0847 = "29349530c75143bbf7d6d782de427418d11d44ee0a6d724f2babccd6d72177c2"
SCHEMA = "se-post86d-structural-to-functional-cohistory-source-review-v1"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_SHARE_STRUCTURAL_TO_FUNCTIONAL_COHISTORY_ATTRIBUTION"


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def build_review() -> dict[str, Any]:
    v850 = _load_exact(V0850, EXPECTED_V0850)
    v848 = _load_exact(V0848, EXPECTED_V0848)
    v847 = _load_exact(V0847, EXPECTED_V0847)

    witnesses = v850["witness_records"]
    structural_ids = [int(row["lineage_index"]) for row in witnesses]
    structural_target_final = {
        int(row["lineage_index"])
        for row in witnesses
        if bool(row["final_share_target"])
    }
    structural_argument_final = {
        int(row["lineage_index"])
        for row in witnesses
        if bool(row["final_share_argument"])
    }
    structural_triple_final = {
        int(row["lineage_index"])
        for row in witnesses
        if bool(row["final_share_triple"])
    }

    endpoint_records = {
        int(row["endpoint"]): row for row in v848["replay"]["endpoint_records"]
    }
    functional_target = {
        endpoint
        for endpoint, row in endpoint_records.items()
        if bool(row["any_mechanical"]["share_target_pair"])
    }
    functional_argument = {
        endpoint
        for endpoint, row in endpoint_records.items()
        if bool(row["any_mechanical"]["share_argument_pair"])
    }
    functional_triple = {
        endpoint
        for endpoint, row in endpoint_records.items()
        if bool(row["any_mechanical"]["strict_share_triple"])
    }
    functional_share_action_in_structural = {
        endpoint
        for endpoint in structural_ids
        if bool(endpoint_records[endpoint]["any_mechanical"]["strict_share_action"])
    }

    final_join = {
        "structural_witness_lineages": structural_ids,
        "structural_witness_count": len(structural_ids),
        "structural_target_final": sorted(structural_target_final),
        "structural_argument_final": sorted(structural_argument_final),
        "structural_triple_final": sorted(structural_triple_final),
        "functional_target_all1024": sorted(functional_target),
        "functional_argument_all1024": sorted(functional_argument),
        "functional_triple_all1024": sorted(functional_triple),
        "functional_share_action_within_structural_witnesses": sorted(
            functional_share_action_in_structural
        ),
        "target_structural_functional_overlap": sorted(
            structural_target_final & functional_target
        ),
        "argument_structural_functional_overlap": sorted(
            structural_argument_final & functional_argument
        ),
        "triple_structural_functional_overlap": sorted(
            structural_triple_final & functional_triple
        ),
    }

    lineage81 = next(row for row in witnesses if int(row["lineage_index"]) == 81)
    v847_share = v847["standing_SHARE_witness"]
    facts = {
        "v0850_exact": v850["canonical_sha256"] == EXPECTED_V0850,
        "v0848_exact": v848["canonical_sha256"] == EXPECTED_V0848,
        "v0847_exact": v847["canonical_sha256"] == EXPECTED_V0847,
        "structural_witness_count12": len(structural_ids) == 12,
        "structural_target_final5": len(structural_target_final) == 5,
        "structural_argument_final4": len(structural_argument_final) == 4,
        "structural_triple_final_lineage81": structural_triple_final == {81},
        "functional_target_exact_841_859": functional_target == {841, 859},
        "functional_argument_exact_733": functional_argument == {733},
        "functional_triple_zero": not functional_triple,
        "target_structural_functional_overlap_exact": final_join[
            "target_structural_functional_overlap"
        ]
        == [841, 859],
        "argument_structural_functional_overlap_exact": final_join[
            "argument_structural_functional_overlap"
        ]
        == [733],
        "triple_structural_functional_overlap_zero": not final_join[
            "triple_structural_functional_overlap"
        ],
        "lineage81_pair_to_triple_structural_positive": int(
            lineage81["first_share_target_generation"]
        )
        == 211
        and int(lineage81["first_share_triple_generation"]) == 232,
        "lineage81_known_mechanical_functional_zero": not bool(
            endpoint_records[81]["any_mechanical"]["strict_share_triple"]
        )
        and not bool(v847_share["summary"]["strict_SHARE_triple"]),
        "no_new_mechanism_admitted": True,
    }

    options = {
        "new_deeper_structural_grid": {
            "decision": "REJECT_CURRENT_P0",
            "reason": "v0.850 already observes structural full-triple formation and a standing SHARE+target -> full-triple conversion under one ordinary owner mutation; more structural scale does not address the earliest remaining boundary.",
        },
        "sign_or_gate_forcing": {
            "decision": "REJECT_MECHANISM",
            "reason": "Functional target and argument pairs already occur naturally in other structural lineages, so forcing gates/signs would encode a result-shaped repair before measuring frozen-history coactivation.",
        },
        "frozen256_structural_to_functional_cohistory": {
            "decision": "SELECT",
            "reason": "Replay the same v0.844 history and evaluate only contemporaneous structural SHARE pair/triple states under the already-qualified zero/each-active/all-active fixed8 full24D treatments. This preserves the all1024 population denominator while measuring whether functional pairs/triples appear transiently, their structural-to-functional lag, and owner-hit exposure without new births.",
        },
    }

    contracts = {
        "same_v0844_1024x256_history_only_next": True,
        "all1024_population_denominator": True,
        "functional_replay_only_contemporaneous_structural_SHARE_eligible": True,
        "zero_each_and_all_active_treatments": True,
        "fixed8_ticks_full24D": True,
        "track_SHARE_action_target_argument_and_triple": True,
        "track_first_structural_and_first_functional_generation_hits": True,
        "track_structural_to_functional_generation_lag": True,
        "track_additional_owner_hits_before_functional": True,
        "track_functional_retained_lost_reformed": True,
        "track_post_structural_owner_hit_exposure": True,
        "zero_functional_triple_valid": True,
        "no_future_positive_prefilter": True,
        "no_new_identity_or_generation_extension": True,
        "no_world_Simulation_or_Learning": True,
        "no_sign_forcing_or_SHARE_specific_mutation": True,
        "no_NGLK_GenomeOrganization_binder_ABI": True,
        "D_transfer_G_selection_hold": True,
    }

    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "STRUCTURAL_COHISTORY_POSITIVE_FUNCTIONAL_DRIVE_COHISTORY_ATTRIBUTION_SELECTED",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "final_structural_functional_join": final_join,
        "lineage81": {
            "first_share_target_generation": int(
                lineage81["first_share_target_generation"]
            ),
            "first_share_target_owner_hits": int(
                lineage81["first_share_target_owner_hits"]
            ),
            "first_share_triple_generation": int(
                lineage81["first_share_triple_generation"]
            ),
            "first_share_triple_owner_hits": int(
                lineage81["first_share_triple_owner_hits"]
            ),
            "final_functional_triple": bool(
                endpoint_records[81]["any_mechanical"]["strict_share_triple"]
            ),
            "v0847_host_summary": v847_share["summary"],
        },
        "options": options,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "decision": {
            "next_p0": NEXT,
            "reason": "Structural consumer-compatible cohistory and pair-to-triple maturation are already positive, while functional pair supply exists on separate lineages and the only structural full triple remains nonfunctional. Measure the full frozen256 structural-to-functional cohistory before any new scale or mechanism.",
            "new_grid_authorized": False,
            "new_mechanism_admitted": False,
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [key for key, ok in value["source_facts"].items() if not ok]
        raise RuntimeError(f"v0.851 source fact failure: {failed}")
    if value["review_contract_passed"] != value["review_contract_total"]:
        failed = [key for key, ok in value["review_contracts"].items() if not ok]
        raise RuntimeError(f"v0.851 contract failure: {failed}")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": value["status"],
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
                "join": value["final_structural_functional_join"],
                "selected": value["options"]["frozen256_structural_to_functional_cohistory"],
                "next": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
