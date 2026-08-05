from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_exact_registered_state import EXACT_OBSERVER_SCHEMA, read_exact_cells
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t19_lineage_frequency import ARMS, SAFE_SCALE
from ..experiments.subject_vm_thought_event_t23_exposure_normalized_hazards import T21_PANEL, T22_PANEL
from ..experiments.subject_vm_thought_event_t25_exact_matched_state import T25_RECORD_SCHEMA, T25_STUDY_SCHEMA
from .subject_vm_thought_event_t14_turnover import _health
from .subject_vm_thought_event_t21_demographic_contributions import HIGH, LOW
from .subject_vm_thought_event_t24_intent_mediation import _observer_exact

T25_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t25-exact-matched-state-assessment-v1"
BROAD_SUPPORT_REFERENCE_FRACTION = 0.25


def _controls(arms: dict[str, Any]) -> tuple[bool, bool]:
    physical = arms["physical-heterogeneous"]
    zero = arms["zero-content-equal-cost-control"]
    no_recall = arms["no-recall-cost-matched-control"]
    equalized = arms["physical-equalized-total-cost-control"]
    content_exact = (
        physical["physical_cost_units_total"]
        == zero["physical_cost_units_total"]
        == no_recall["physical_cost_units_total"]
        and abs(float(physical["physical_energy_total"]) - float(zero["physical_energy_total"])) <= 1e-12
        and abs(float(physical["physical_energy_total"]) - float(no_recall["physical_energy_total"])) <= 1e-12
        and physical["state_sha256"] == zero["state_sha256"] == no_recall["state_sha256"]
        and physical["action_counts"] == zero["action_counts"] == no_recall["action_counts"]
        and int(physical["thought_event_parent_links_total"]) > 0
        and int(no_recall["thought_event_parent_links_total"]) == 0
    )
    audit = equalized["equalized_cost_audit"]
    equal_total_exact = (
        int(equalized["physical_cost_units_total"]) == int(physical["physical_cost_units_total"])
        and abs(float(equalized["physical_energy_total"]) - float(physical["physical_energy_total"])) <= 1e-12
        and int(audit["reference_units_total"])
        == int(audit["settled_units_total"])
        == int(physical["physical_cost_units_total"])
        and int(audit["maximum_per_row_unit_spread"]) <= 1
        and int(audit["ticks"]) == 480
    )
    return content_exact, equal_total_exact


def _observer_ready(o: dict[str, Any]) -> bool:
    if o.get("schema") != EXACT_OBSERVER_SCHEMA: return False
    x=o["exactness"]
    return bool(_observer_exact(o["base_observer"])
        and float(x["maximum_reconstructed_logit_error"]) <= 1e-6
        and float(x["maximum_reconstructed_probability_error"]) <= 1e-12
        and float(x["maximum_within_cell_probability_span"]) <= 1e-12
        and float(x["maximum_within_cell_cdf_span"]) <= 1e-12
        and int(x["eligible_exact_count"]) > 0)


def _observer_controls(arms: dict[str, Any]) -> bool:
    names=("physical-heterogeneous","zero-content-equal-cost-control","no-recall-cost-matched-control")
    values=[arms[n]["exact_registered_state_observer"] for n in names]; ref=values[0]
    return all(v["base_observer"]==ref["base_observer"]
        and v["state_definition"]==ref["state_definition"]
        and v["exactness"]==ref["exactness"]
        and v["exact_cells_uncompressed_sha256"]==ref["exact_cells_uncompressed_sha256"] for v in values[1:])


def _load(root: Path, arm: dict[str, Any]) -> list[dict[str, Any]]:
    meta=arm["exact_registered_state_observer"].get("exact_cells_sidecar")
    if not meta: raise ValueError("T25 sidecar metadata missing")
    records=read_exact_cells(root/meta["relative_path"], expected_sha256=meta["sha256"])
    if len(records)!=int(meta["record_count"]): raise ValueError("T25 sidecar record count mismatch")
    return records


def _map(records: list[dict[str, Any]], names: tuple[str,...], lineage: bool) -> dict[tuple[Any,...],dict[str,Any]]:
    out={}
    for r in records:
        ph=str(r["phenotype"])
        if ph not in names: continue
        key=(ph,int(r["lineage_id"]),str(r["registered_state_sha256"])) if lineage else (ph,str(r["registered_state_sha256"]))
        if key in out: raise ValueError("T25 exact sidecar contains duplicate aggregate key")
        out[key]=r
    return out


def _mean(r: dict[str,Any]) -> float: return float(r["reproduction_probability_sum"])/int(r["count"])


def _decompose(p: dict, e: dict) -> dict[str,Any]:
    np_total=sum(int(v["count"]) for v in p.values()); ne_total=sum(int(v["count"]) for v in e.values())
    if np_total<=0 or ne_total<=0: raise ValueError("T25 exposure missing")
    common=set(p)&set(e); po=set(p)-common; eo=set(e)-common
    comp=within=0.0; maxp=maxcdf=0.0; matched=0
    for k in common:
        pp,ee=p[k],e[k]; npc,nec=int(pp["count"]),int(ee["count"]); qp,qe=_mean(pp),_mean(ee)
        comp+=(npc/np_total-nec/ne_total)*qe; within+=(npc/np_total)*(qp-qe); matched+=min(npc,nec)
        maxp=max(maxp,abs(qp-qe))
        pl=(float(pp["reproduction_cdf_lower_min"])+float(pp["reproduction_cdf_lower_max"]))/2
        el=(float(ee["reproduction_cdf_lower_min"])+float(ee["reproduction_cdf_lower_max"]))/2
        pu=(float(pp["reproduction_cdf_upper_min"])+float(pp["reproduction_cdf_upper_max"]))/2
        eu=(float(ee["reproduction_cdf_upper_min"])+float(ee["reproduction_cdf_upper_max"]))/2
        maxcdf=max(maxcdf,abs(pl-el),abs(pu-eu))
    exclusive=sum(float(p[k]["reproduction_probability_sum"])/np_total for k in po)-sum(float(e[k]["reproduction_probability_sum"])/ne_total for k in eo)
    pm=sum(float(v["reproduction_probability_sum"]) for v in p.values())/np_total
    em=sum(float(v["reproduction_probability_sum"]) for v in e.values())/ne_total
    total=pm-em
    return {"physical_eligible_count":np_total,"equalized_eligible_count":ne_total,
        "physical_mean_probability":pm,"equalized_mean_probability":em,"total_probability_difference":total,
        "common_composition_component":comp,"within_exact_registered_state_propensity_component":within,
        "exclusive_support_component":exclusive,"reconstruction_residual":total-comp-within-exclusive,
        "common_exact_cell_count":len(common),"matched_exposure_count":matched,
        "physical_common_support_fraction":sum(int(p[k]["count"]) for k in common)/np_total,
        "equalized_common_support_fraction":sum(int(e[k]["count"]) for k in common)/ne_total,
        "physical_matched_support_fraction":matched/np_total,"equalized_matched_support_fraction":matched/ne_total,
        "physical_only_exact_cell_count":len(po),"equalized_only_exact_cell_count":len(eo),
        "maximum_common_probability_difference":maxp,"maximum_common_reproduction_cdf_difference":maxcdf,
        "exclusive_support_extrapolated":False}


def _u(seed:int, group:str, key:tuple, i:int)->float:
    raw=json.dumps(["t25-common-random-replay-v1",seed,group,list(key),i],separators=(",",":")).encode()
    return ((int.from_bytes(hashlib.sha256(raw).digest()[:8],"big")>>11)/(1<<53))


def _replay(seed:int,group:str,p:dict,e:dict)->dict[str,Any]:
    matched=pr=er=mis=0; ps=es=0.0
    for k in sorted(set(p)&set(e)):
        pp,ee=p[k],e[k]; n=min(int(pp["count"]),int(ee["count"]));
        if n<=0: continue
        pl=(float(pp["reproduction_cdf_lower_min"])+float(pp["reproduction_cdf_lower_max"]))/2
        el=(float(ee["reproduction_cdf_lower_min"])+float(ee["reproduction_cdf_lower_max"]))/2
        pu=(float(pp["reproduction_cdf_upper_min"])+float(pp["reproduction_cdf_upper_max"]))/2
        eu=(float(ee["reproduction_cdf_upper_min"])+float(ee["reproduction_cdf_upper_max"]))/2
        ps+=n*_mean(pp); es+=n*_mean(ee)
        for i in range(n):
            draw=_u(seed,group,k,i); rp=pl<=draw<pu; re=el<=draw<eu
            pr+=int(rp); er+=int(re); mis+=int(rp!=re)
        matched+=n
    if not matched: return {"matched_exposure_count":0,"matched_support_available":False,
        "physical_matched_mean_probability":None,"equalized_matched_mean_probability":None,
        "matched_mean_probability_difference":None,"physical_common_random_reproduce_rate":None,
        "equalized_common_random_reproduce_rate":None,"common_random_reproduce_mismatch_count":None}
    return {"matched_exposure_count":matched,"matched_support_available":True,
        "physical_matched_mean_probability":ps/matched,"equalized_matched_mean_probability":es/matched,
        "matched_mean_probability_difference":(ps-es)/matched,"physical_common_random_reproduce_rate":pr/matched,
        "equalized_common_random_reproduce_rate":er/matched,"common_random_reproduce_mismatch_count":mis}


def _seed(record:dict[str,Any],root:Path)->dict[str,Any]:
    if record.get("schema")!=T25_RECORD_SCHEMA: raise ValueError("T25 record schema")
    unsigned=dict(record); expected=unsigned.pop("record_sha256")
    if expected!=_canonical_sha256(unsigned): raise ValueError("T25 record checksum")
    arms=record["arms"]
    if set(arms)!=set(ARMS): raise ValueError("T25 arm set")
    health={a:_health(v)[0] for a,v in arms.items()}; content,equal=_controls(arms)
    ready=all(_observer_ready(v["exact_registered_state_observer"]) for v in arms.values())
    obs_controls=_observer_controls(arms)
    pr=_load(root,arms["physical-heterogeneous"]); er=_load(root,arms["physical-equalized-total-cost-control"])
    groups={}
    for label,names in (("low",LOW),("high",HIGH)):
        ps=_map(pr,names,False); es=_map(er,names,False); pls=_map(pr,names,True); els=_map(er,names,True)
        groups[label]={"exact_policy_state_decomposition":_decompose(ps,es),
            "exact_lineage_state_decomposition":_decompose(pls,els),
            "matched_lineage_state_common_random_replay":_replay(int(record["seed"]),label,pls,els)}
    return {"seed":int(record["seed"]),"source_panel":record["source_panel"],
        "shared_checkpoint_sha256":record["shared_checkpoint_sha256"],"all_arms_turnover_ready":all(health.values()),
        "health_ready_by_arm":health,"content_and_no_recall_controls_exact":content,
        "equal_total_cost_control_exact":equal,"exact_observer_ready":ready,
        "exact_observer_content_controls_exact":obs_controls,"groups":groups}


def assess(study_report:str|Path,*,output:str|Path,summary_output:str|Path|None=None)->dict[str,Any]:
    path=Path(study_report).resolve(); report=json.loads(path.read_text())
    if report.get("schema")!=T25_STUDY_SCHEMA or report.get("project_version")!=__version__: raise ValueError("T25 study identity")
    unsigned=dict(report); expected=unsigned.pop("study_sha256")
    if expected!=_canonical_sha256(unsigned): raise ValueError("T25 study checksum")
    per=[_seed(r,path.parent) for r in report["seed_records"]]
    if tuple(x["seed"] for x in per)!=T21_PANEL+T22_PANEL: raise ValueError("T25 panel ordering")
    controls=all(x["all_arms_turnover_ready"] and x["content_and_no_recall_controls_exact"] and x["equal_total_cost_control_exact"] for x in per)
    observers=all(x["exact_observer_ready"] and x["exact_observer_content_controls_exact"] for x in per)
    dec=[x["groups"][g]["exact_lineage_state_decomposition"] for x in per for g in ("low","high")]
    replays=[x["groups"][g]["matched_lineage_state_common_random_replay"] for x in per for g in ("low","high")]
    maxres=max(abs(float(x["reconstruction_residual"])) for x in dec); maxp=max(abs(float(x["maximum_common_probability_difference"])) for x in dec); maxcdf=max(abs(float(x["maximum_common_reproduction_cdf_difference"])) for x in dec)
    minmatch=min(int(x["matched_exposure_count"]) for x in replays); mismatches=[int(x["common_random_reproduce_mismatch_count"]) for x in replays if x["common_random_reproduce_mismatch_count"] is not None]; maxmis=max(mismatches,default=0)
    minpf=min(float(x["physical_matched_support_fraction"]) for x in dec); minef=min(float(x["equalized_matched_support_fraction"]) for x in dec)
    broad=minpf>=BROAD_SUPPORT_REFERENCE_FRACTION and minef>=BROAD_SUPPORT_REFERENCE_FRACTION
    passed=controls and observers and minmatch>0 and maxres<=1e-12 and maxp<=1e-12 and maxcdf<=1e-12 and maxmis==0
    status=("qualified-exact-registered-state-matched-replay-broad-support" if passed and broad else
            "qualified-exact-registered-state-matched-replay-support-limited" if passed else
            "t25-exact-registered-state-overlap-failed" if controls and observers and minmatch==0 else
            "t25-exact-registered-state-matched-replay-not-qualified")
    dominant=Counter()
    for x in dec:
        vals={"exact_common_composition":abs(float(x["common_composition_component"])),
              "within_exact_registered_state_propensity":abs(float(x["within_exact_registered_state_propensity_component"])),
              "exclusive_exact_support":abs(float(x["exclusive_support_component"]))}
        dominant[max(vals,key=lambda k:(vals[k],k))]+=1
    result={"schema":T25_ASSESSMENT_SCHEMA,"project_version":__version__,"study_report":path.name,
        "study_sha256":report["study_sha256"],"seed_count":len(per),"seeds":[x["seed"] for x in per],
        "source_panels":report["source_panels"],"passed":passed,"status":status,
        "turnover_and_control_contract":{"all_arms_ready_in_all_sources":controls,
            "content_and_no_recall_controls_exact":all(x["content_and_no_recall_controls_exact"] for x in per),
            "exact_observer_content_controls_exact":all(x["exact_observer_content_controls_exact"] for x in per),
            "equal_total_cost_control_exact":all(x["equal_total_cost_control_exact"] for x in per),
            "replicated_safe_scale":SAFE_SCALE,"branch_mutation_enabled":False},
        "exact_registered_state_contract":{"state_definition":report["registered_state_definition"],
            "entity_tick_and_random_draw_excluded_from_state":True,"lineage_identity_registered_separately":True,
            "observer_exact_in_all_arms":observers,"exclusive_support_extrapolation_authorized":False,
            "maximum_decomposition_reconstruction_residual":maxres,"maximum_common_probability_difference":maxp,
            "maximum_common_reproduction_cdf_difference":maxcdf},
        "matched_replay_contract":{"common_random_draw_replay_changes_world_state":False,
            "minimum_matched_exposure_count_per_seed_group":minmatch,"maximum_common_random_reproduce_mismatch_count":maxmis,
            "minimum_physical_matched_support_fraction":minpf,"minimum_equalized_matched_support_fraction":minef,
            "broad_support_reference_fraction":BROAD_SUPPORT_REFERENCE_FRACTION,"broad_exact_support_observed":broad,"support_limited":not broad},
        "cross_panel_exact_result":{"seed_group_count":len(dec),"dominant_component_counts":dict(sorted(dominant.items())),
            "within_exact_propensity_nonzero_group_count":sum(abs(float(x["within_exact_registered_state_propensity_component"]))>1e-12 for x in dec),
            "exclusive_support_present_group_count":sum(int(x["physical_only_exact_cell_count"])>0 or int(x["equalized_only_exact_cell_count"])>0 for x in dec)},
        "per_seed":per,
        "authorized_claims":(["exact policy state is registered from all probability-determining inputs","common-random matched replay is limited to actual exact overlap","exclusive support is measured without extrapolation"] if passed else ["exact policy-state registration and sidecar integrity are valid","exact physical/equal-total overlap is below the pre-registered gate","exclusive support is reported without imputation"]),
        "forbidden_claims":["limited exact overlap establishes population-wide causal mediation","exclusive states may be imputed after T25","matched replay establishes natural selection, fitness or cognitive intent","recalled content directly controls reproduction logits"],
        "next_stage":("T26 audit first divergence of exact registered-state support under paired entity trajectories" if passed and not broad else "T26 replicate exact matched replay on new sources" if passed else "T26 perform a pre-registered policy-time state intervention on exclusive-support states without relaxing exact matching" if controls and observers and minmatch==0 else "T26 repair exact registration without changing panels or controls")}
    result["assessment_sha256"]=_canonical_sha256(result); _write_json(Path(output),result)
    if summary_output:
        Path(summary_output).write_text(f"# ThoughtEvent T25 精确注册状态 matched replay\n\n- 状态：`{status}`\n- 最小 matched exposure：`{minmatch}`\n- physical 最小 matched support：`{minpf}`\n- equal-total 最小 matched support：`{minef}`\n- replay mismatch：`{maxmis}`\n\n非共同支持不外推。\n")
    return result


def main()->None:
    ap=argparse.ArgumentParser(); ap.add_argument("--study-report",required=True); ap.add_argument("--output",required=True); ap.add_argument("--summary-output")
    a=ap.parse_args(); r=assess(a.study_report,output=a.output,summary_output=a.summary_output); print(json.dumps({"passed":r["passed"],"status":r["status"]}))
if __name__=="__main__": main()
