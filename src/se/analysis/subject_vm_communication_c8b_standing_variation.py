"""Assess COMM-C8b role-free standing-variation substrate."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from typing import Any
from .. import __version__
from ..experiments.subject_vm_communication_c8b_standing_variation import SEEDS,C8B2_SEEDS,STUDY_SCHEMA,load_target
from ..experiments.subject_vm_short_paired_study import _canonical_sha256,_write_json
ASSESSMENT_SCHEMA="se-subject-vm-communication-c8b-standing-variation-assessment-v1"

def assess(study_report:str|Path,target:str|Path)->dict[str,Any]:
    study=json.loads(Path(study_report).resolve().read_text(encoding="utf-8")); registered=load_target(target)
    if study.get("schema")!=STUDY_SCHEMA: raise ValueError("unsupported C8b study schema")
    unsigned=dict(study); sha=str(unsigned.pop("study_sha256",""))
    if sha!=_canonical_sha256(unsigned): raise ValueError("C8b study checksum mismatch")
    if study.get("target_registry_sha256")!=registered["registry_sha256"]: raise ValueError("C8b study/target identity mismatch")
    expected=tuple(int(v) for v in registered["seed_panel"])
    if expected not in (SEEDS,C8B2_SEEDS): raise ValueError("unsupported C8b seed panel")
    if tuple(int(r["seed"]) for r in study["records"])!=expected: raise ValueError("C8b seed panel changed")
    per=[]
    for r in study["records"]:
        gates={
          "all_founders_expressed":r["expressed_founders"]==study["parameters"]["founders"],
          "carrier_has_active_and_disabled_variation":r["signal_active_founders"]>0 and r["signal_disabled_founders"]>0,
          "target_has_active_and_disabled_variation":r["target_active_founders"]>0 and r["target_disabled_founders"]>0,
          "action_output_has_active_and_disabled_variation":r["action_output_active_founders"]>0 and r["action_output_disabled_founders"]>0,
          "signal_and_non_signal_inputs_present":r["signal_input_founders"]>0 and r["non_signal_input_founders"]>0,
          "all_action_ports_present":r["output_ports_present"]==list(range(8)),
          "stable_id_permutation_invariant":r["permutation_invariant_by_stable_id"],
          "projection_costs_match_active_paths":r["carrier_cost_units"]==r["carrier_active_paths"]*int(r.get("carrier_cost_units_per_path",1)) and r["target_cost_units"]==r["target_active_paths"]*int(r.get("target_cost_units_per_path",1)),
          "birth_inherits_expression":r["child_expressed"]==study["parameters"]["founders"],
          "birth_mutations_bounded":r["child_signal_ports_in_bounds"] and r["child_target_ports_in_bounds"],
          "all_births_accounted":r["signal_inherited_births"]==study["parameters"]["founders"] and r["target_inherited_births"]==study["parameters"]["founders"],
          "no_roles_or_outcome":not r["sender_receiver_roles_assigned"] and not r["environment_outcome_used"],
        }
        per.append({"seed":r["seed"],"passed":all(gates.values()),"gates":gates})
    boundary=study["bootstrap_is_study_only"] and not study["bootstrap_is_evolved_result"] and not study["sender_receiver_roles_assigned"] and not study["communication_reward_or_value_added"] and not study["resource_or_lineage_feedback_added"] and not study["ecological_selection_run"]
    passed=all(x["passed"] for x in per) and boundary
    result={"schema":ASSESSMENT_SCHEMA,"project_version":__version__,"passed":passed,"status":"qualified-c8b-role-free-standing-variation-substrate" if passed else "c8b-standing-variation-substrate-not-qualified","target_registry_sha256":registered["registry_sha256"],"study_sha256":sha,"seed_count":len(expected),"per_seed":per,
      "bootstrap_is_study_only":True,"bootstrap_is_evolved_result":False,"sender_receiver_roles_assigned":False,
      "selection_from_standing_variation_claim_possible_after_ecological_test":passed,"de_novo_origin_of_communication_claim_authorized":False,
      "authorized_claims":["a role-free, outcome-independent, bounded standing-variation substrate can make the existing Subject Graph input/output/carrier/target fields reachable for every founder"] if passed else [],
      "forbidden_claims":["the standing-variation bootstrap is evolved communication","de novo origin of communication","ecological selection has occurred","communication fitness","language"],
      "c8c_short_ecological_exposure_authorized":passed,"c8_long_ecological_selection_authorized":False,
      "next_stage":"COMM-C8c short role-free ecological exposure qualification" if passed else "repair C8b substrate without using ecological outcomes or sender/receiver roles"}
    result["assessment_sha256"]=_canonical_sha256(result); return result

def main()->None:
 p=argparse.ArgumentParser();p.add_argument("--study-report",required=True);p.add_argument("--target",required=True);p.add_argument("--output",required=True);p.add_argument("--summary-output");a=p.parse_args();r=assess(a.study_report,a.target);_write_json(Path(a.output),r)
 if a.summary_output: Path(a.summary_output).write_text(f"# COMM-C8b standing variation\n\n- status: `{r['status']}`\n- passed: `{str(r['passed']).lower()}`\n",encoding="utf-8")
 print(json.dumps({"passed":r["passed"],"status":r["status"],"assessment_sha256":r["assessment_sha256"]},ensure_ascii=False))
if __name__=="__main__":main()
