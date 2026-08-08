"""Assess COMM-C8a clean-source communication reachability."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any
from .. import __version__
from ..experiments.subject_vm_communication_c8a_reachability import SEEDS, STUDY_SCHEMA, load_target
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

ASSESSMENT_SCHEMA = "se-subject-vm-communication-c8a-reachability-assessment-v1"


def assess(study_report: str | Path, target: str | Path) -> dict[str, Any]:
    study = json.loads(Path(study_report).resolve().read_text(encoding="utf-8"))
    registered = load_target(target)
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported C8a study schema")
    unsigned = dict(study); recorded = str(unsigned.pop("study_sha256", ""))
    if recorded != _canonical_sha256(unsigned):
        raise ValueError("C8a study checksum mismatch")
    if study.get("target_registry_sha256") != registered["registry_sha256"]:
        raise ValueError("C8a study/target identity mismatch")
    if tuple(int(x["seed"]) for x in study["records"]) != SEEDS:
        raise ValueError("C8a study seed panel changed")
    gates=[]
    for item in study["records"]:
        initial=item["initial"]; inherited=item["after_one_inherited_birth_generation"]
        gates.append({
            "seed":item["seed"],
            "initial_graph_empty": initial["expressed_nodes"]==0,
            "initial_signal_path_absent": initial["signal_paths"]==0 and item["initial_carrier_active_paths"]==0,
            "initial_target_path_absent": initial["target_paths"]==0 and item["initial_target_active_paths"]==0,
            "initial_action_output_path_absent": initial["action_output_paths"]==0,
            "birth_mutation_cannot_create_from_empty": inherited["expressed_nodes"]==0 and inherited["signal_paths"]==0 and inherited["target_paths"]==0 and inherited["action_output_paths"]==0,
        })
    all_blocked=all(all(v for k,v in g.items() if k!="seed") for g in gates)
    boundary=not study["bootstrap_added"] and not study["sender_receiver_roles_assigned"] and not study["communication_reward_or_value_added"] and not study["resource_or_lineage_feedback_added"] and not study["c8_ecological_selection_run"]
    passed=bool(all_blocked and boundary)
    result={
        "schema":ASSESSMENT_SCHEMA,"project_version":__version__,"passed":passed,
        "status":"qualified-c8a-clean-source-communication-reachability-blocked" if passed else "c8a-reachability-audit-not-qualified",
        "target_registry_sha256":registered["registry_sha256"],"study_sha256":recorded,
        "seed_count":len(SEEDS),"per_seed":gates,
        "clean_source_can_reach_communication_structure":False if passed else None,
        "cause":"Subject VM initialize_rows starts with node_expressed=false. Existing signal/target birth mutations require an already expressed node and therefore cannot create carrier/target/action paths from the clean empty graph." if passed else "unresolved",
        "authorized_claims":["the current clean Subject VM source is structurally unable to generate C6/C7 communication projection paths de novo through the already-qualified signal/target birth mutation rules"] if passed else [],
        "forbidden_claims":["communication is evolutionarily impossible in general","a standing-variation bootstrap is itself evolved communication","role-free ecological selection is already qualified","language or fitness"],
        "c8b_standing_variation_substrate_authorized":passed,
        "c8_long_ecological_selection_authorized":False,
        "next_stage":"COMM-C8b role-free standing-variation substrate qualification" if passed else "repair C8a audit without adding bootstrap or ecological feedback",
    }
    result["assessment_sha256"]=_canonical_sha256(result)
    return result


def main()->None:
    p=argparse.ArgumentParser(); p.add_argument("--study-report",required=True); p.add_argument("--target",required=True); p.add_argument("--output",required=True); p.add_argument("--summary-output")
    a=p.parse_args(); r=assess(a.study_report,a.target); _write_json(Path(a.output),r)
    if a.summary_output:
        Path(a.summary_output).write_text(f"# COMM-C8a reachability audit\n\n- status: `{r['status']}`\n- passed: `{str(r['passed']).lower()}`\n",encoding="utf-8")
    print(json.dumps({"passed":r["passed"],"status":r["status"],"assessment_sha256":r["assessment_sha256"]},ensure_ascii=False))
if __name__=="__main__": main()
