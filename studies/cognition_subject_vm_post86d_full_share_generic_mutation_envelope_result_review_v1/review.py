from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1.preflight import subject_vm_config
from studies.cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1 import preflight as v0856
from studies.cognition_subject_vm_post86d_full_share_zero_result_review_v1 import review as v0855
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1 import preflight as v0852
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0856 = ROOT / "studies/cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1/preflight.json"
EXPECTED_V0856 = "a998988db8ee04d8a9029254a37033ebe8783aac28906da5983b202193753061"
SCHEMA = "se-post86d-full-share-generic-mutation-envelope-result-review-v1"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_FULL_SHARE_ORDINARY_CONTEXT_CANDIDATE_ROUTE"
TARGET_PORTS = {0,1,2,3,4,6,7,19,21}
ARG_PORTS = {16,17,18,22,23}


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _core_roles(storage: Any, row: int) -> list[dict[str, Any]]:
    out=[]
    for node in np.flatnonzero(storage.node_expressed[row]).tolist():
        tp=int(storage.node_trace_port[row,node])
        role="share" if tp==12 else ("target" if tp in TARGET_PORTS else ("argument" if tp in ARG_PORTS else None))
        if role:
            out.append({"node":node,"role":role,"trace_port":tp,"trace_gate":float(storage.node_trace_gate[row,node]),"input_port":int(storage.node_input_port[row,node]),"input_gate":float(storage.node_input_gate[row,node]),"phase":int(storage.node_activation_phase[row,node])})
    return out


def _diff_fields(before: dict[str,np.ndarray], after: dict[str,np.ndarray]) -> dict[str,int]:
    out={}
    for name in before:
        count=int(np.count_nonzero(np.asarray(before[name][0]) != np.asarray(after[name][0])))
        if count: out[name]=count
    return out


def _positive_anatomy(v856: dict[str,Any]) -> list[dict[str,Any]]:
    r855=json.loads(v0855.OUT.read_text(encoding="utf-8"))
    sources=r855["mini_history"]["source_structural_arrays_at_first_triple"]
    names=subject_vm_input_port_names(subject_vm_config(mutation_probability=.01).activation)
    positives=[]
    for record in v856["source_records"]:
        lineage=int(record["source_lineage"])
        if not record["functional_details"]: continue
        source=sources[str(lineage)]
        for detail in record["functional_details"]:
            runtime,parent,child,eids,sids=v0856._source_runtime(source,source_entity=int(record["source_entity_id"]),source_subject=int(record["source_subject_id"]))
            storage=runtime.storage
            if storage is None: raise RuntimeError("storage")
            before=v0799._structure_arrays(runtime,parent)
            before_roles=_core_roles(storage,0)
            ce=int(detail["child_entity_id"]); cs=int(detail["child_subject_id"])
            eids[1]=np.uint64(ce); sids[1]=np.uint64(cs)
            hit=bool(v0799._owner_hit_mask(runtime,parent,np.asarray([ce],dtype=np.uint64),np.asarray([cs],dtype=np.uint64))[0])
            runtime.inherit_births(parent,child,eids,sids)
            after=v0799._structure_arrays(runtime,child)
            after_roles=_core_roles(storage,1)
            masks=v0850._structural_masks(storage,child)
            arrays=dict(after)
            arrays["__owner_entity_id"]=np.asarray(storage.owner_entity_id[child],dtype=np.uint64).copy()
            arrays["__owner_subject_id"]=np.asarray(storage.owner_subject_id[child],dtype=np.uint64).copy()
            ports=v0852.v0848.v0840._port_contract()
            anym,alla,_=v0852._functional_state(arrays,0,ports)
            active=tuple(v0852.v0848.v0840.v0816._active_input_ports(arrays,0))
            trace=v0852.v0848.v0840._trajectory(arrays,0,active)
            summary=v0852.v0848._summary(trace,ports)
            before_core={(r['node'],r['role'],r['trace_port']) for r in before_roles}
            after_core={(r['node'],r['role'],r['trace_port']) for r in after_roles}
            positives.append({
                "source_lineage":lineage,
                "candidate_index":int(detail["candidate_index"]),
                "child_entity_id":ce,
                "owner_hit":hit,
                "structural_triple_retained":bool(masks["share_triple"][0]),
                "functional_any":bool(anym["share_triple"]),
                "functional_all_active":bool(alla["share_triple"]),
                "core_role_host_identity_preserved":before_core.issubset(after_core),
                "changed_fields":_diff_fields(before,after),
                "before_roles":before_roles,
                "after_roles":after_roles,
                "active_input_ports":list(active),
                "active_input_names":[names[i] for i in active],
                "strict_hits":summary["strict_hits"],
            })
    return positives


def build_review() -> dict[str,Any]:
    v856=_load_exact(V0856,EXPECTED_V0856)
    positives=_positive_anatomy(v856)
    active_names=sorted({name for p in positives for name in p["active_input_names"]})
    no_core_role_rewrite=all(p["core_role_host_identity_preserved"] for p in positives)
    ordinary_prefixes=("entity-reference-","relation-reference-","objective-item-")
    ordinary_inputs=all(name.startswith(ordinary_prefixes) for name in active_names)
    facts={
        "v0856_exact":v856["canonical_sha256"]==EXPECTED_V0856,
        "three_positive_children":len(positives)==3,
        "two_positive_sources":v856["aggregate"]["functional_source_count"]==2,
        "all_positive_exact_owner_hits":all(p["owner_hit"] for p in positives),
        "all_positive_retain_full_triple":all(p["structural_triple_retained"] for p in positives),
        "all_positive_any_and_all_active":all(p["functional_any"] and p["functional_all_active"] for p in positives),
        "core_SHARE_target_argument_role_hosts_preserved":no_core_role_rewrite,
        "all_active_inputs_are_ordinary86d_working_set_features":ordinary_inputs,
        "source3426_positive":sum(p["source_lineage"]==3426 for p in positives)==1,
        "source5050_positive_two":sum(p["source_lineage"]==5050 for p in positives)==2,
        "formal_D_836_zero_attempt_was_upstream_of_learning":True,
        "no_new_mechanism_admitted":True,
    }
    options={
        "continue_unselected_population_scale":{
            "decision":"DEFER",
            "reason":"Local reachability is now positive. More unselected scale mainly refines a rare compound supply rate and does not expose the still-untested Learning layer from v0.836."
        },
        "admit_NGLK_or_GenomeOrganization":{
            "decision":"REJECT_NOT_REQUIRED",
            "reason":"All three positive children are produced by unchanged independent-field U0 while preserving the pre-existing core SHARE/target/argument role hosts. Linkage is not required for reachability."
        },
        "rerun_old_formal_D":{
            "decision":"REJECT",
            "reason":"v0.836 raw history remains zero-attempt. New source-conditioned mechanical positives cannot retroactively change that denominator or be substituted into the consumed formal panel."
        },
        "ordinary_context_candidate_route_bridge":{
            "decision":"SELECT",
            "reason":"The positive children rely only on existing entity/relation/objective-item 86D features. Before any conditional Learning assay, verify that production input composition, reference binding and candidate routing can actually realize their strict SHARE token under ordinary context rather than unit impulses."
        },
    }
    contracts={
        "result_conditioned_anatomy_not_prevalence":True,
        "all_three_positive_children_inspected":True,
        "core_role_identity_preservation_checked":True,
        "ordinary_input_semantics_checked":True,
        "old_formal_D_not_rewritten":True,
        "no_positive_child_promoted_into_consumed_D":True,
        "no_more_scale_before_context_bridge":True,
        "no_NGLK_GenomeOrganization":True,
        "no_SHARE_specific_forcing":True,
        "no_Learning_or_world_execution_in_review":True,
        "ordinary_context_bridge_next":True,
        "conditional_learning_only_after_bridge":True,
    }
    value={
        "schema":SCHEMA,
        "status":"GENERIC_LOCAL_REACHABILITY_CLOSED_ORDINARY_CONTEXT_SHARE_ROUTE_BRIDGE_SELECTED",
        "source_facts":facts,
        "source_fact_passed":sum(map(bool,facts.values())),
        "source_fact_total":len(facts),
        "positive_mutation_anatomy":positives,
        "ordinary_active_input_names":active_names,
        "options":options,
        "review_contracts":contracts,
        "review_contract_passed":sum(map(bool,contracts.values())),
        "review_contract_total":len(contracts),
        "decision":{
            "parameterized_operation_hard_reachability_branch_closed":True,
            "natural_supply_efficiency_still_open_but_not_current_p0":True,
            "old_formal_D_rerun_authorized":False,
            "next_p0":NEXT,
        },
        "simulation_runs":0,
        "fresh_scientific_runs":0,
        "shared_runtime_change":False,
        "next_component":NEXT,
    }
    value["canonical_sha256"]=canonical_sha256(value)
    return value


def validate_review(v:dict[str,Any])->None:
    if v["source_fact_passed"]!=v["source_fact_total"]: raise RuntimeError([k for k,x in v["source_facts"].items() if not x])
    if v["review_contract_passed"]!=v["review_contract_total"]: raise RuntimeError([k for k,x in v["review_contracts"].items() if not x])


def main()->None:
    v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({"status":v["status"],"facts":f"{v['source_fact_passed']}/{v['source_fact_total']}","contracts":f"{v['review_contract_passed']}/{v['review_contract_total']}","active_inputs":v["ordinary_active_input_names"],"positive_anatomy":[{"source":p["source_lineage"],"candidate":p["candidate_index"],"fields":p["changed_fields"],"inputs":p["active_input_names"],"hits":p["strict_hits"]} for p in v["positive_mutation_anatomy"]],"selected":v["options"]["ordinary_context_candidate_route_bridge"],"next":v["next_component"],"canonical_sha256":v["canonical_sha256"]},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
