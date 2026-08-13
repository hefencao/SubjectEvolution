"""Assessment for SG-11G2 controlled catalytic value->lifecycle bridge."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any
from ..experiments.subject_vm_short_paired_study import _sha256_file, _write_json
from ..experiments.subject_vm_catalytic_value_lifecycle_bridge_g2 import TARGET_SCHEMA

ASSESSMENT_SCHEMA = "se-subject-vm-catalytic-value-lifecycle-bridge-g2-assessment-v1"


def assess(target_path: str | Path, study_path: str | Path) -> dict[str, Any]:
    target_path=Path(target_path).resolve(); study_path=Path(study_path).resolve()
    target=json.loads(target_path.read_text()); study=json.loads(study_path.read_text())
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("invalid SG-11G2 target")
    gates=target["qualification_gates"]
    results=[]
    for rec in study["records"]:
        f=rec["final"]; pos=f["positive-intact"]; cut=f["positive-write-cut"]; neg=f["negative-intact"]
        checks={
            "fixed_budget": bool(rec["resource_budget_exact_every_tick"] and not rec["fixed_global_budget_reads_population"]),
            "structure_only_value_sign": bool(rec["initial_structure_exactness"]["positive-write-cut"] and rec["initial_structure_exactness"]["negative-intact"] and rec["initial_structure_exactness"]["feedback_gate_only_difference"]),
            "no_oracle_subject_path": not any(rec[k] for k in ("subject_path_uses_scalar_reward","subject_path_uses_attribution_selector","subject_path_uses_a7_or_causal_resolver","subject_path_uses_candidate_credit_field","subject_path_uses_bespoke_write")),
            "positive_alive": int(pos["alive"]) >= int(gates["positive_min_final_alive"]),
            "positive_births": int(pos["births"]) >= int(gates["positive_min_births"]),
            "negative_alive": int(neg["alive"]) <= int(gates["negative_max_final_alive"]),
            "write_cut_alive": int(cut["alive"]) <= int(gates["write_cut_max_final_alive"]),
            "alive_gap": int(pos["alive"]) - max(int(cut["alive"]),int(neg["alive"])) >= int(gates["positive_min_alive_gap"]),
            "harvest_ratio_over_cut": int(pos["harvest_attempts"]) >= float(gates["positive_min_harvest_multiple_over_write_cut"]) * max(1,int(cut["harvest_attempts"])),
            "positive_learning": float(pos["mean_harvest_node_learned_bias"]) >= float(gates["positive_min_learned_bias"]),
            "write_cut_zero": abs(float(cut["mean_harvest_node_learned_bias"])) <= float(gates["write_cut_max_abs_learned_bias"]),
        }
        results.append({"seed":rec["seed"],"qualified":all(checks.values()),"checks":checks,"final":f,"fingerprint":rec["action_trajectory_fingerprint"]})
    qualified=sum(int(r["qualified"]) for r in results)
    fingerprints=[r["fingerprint"] for r in results]
    independence=len(set(fingerprints)) == len(fingerprints)
    panel_qualified=qualified >= int(gates["required_qualified_sources"]) and independence
    status="QUALIFIED-CONTROLLED-CATALYTIC-VALUE-LIFECYCLE-SELECTION-BRIDGE" if panel_qualified else "NOT-QUALIFIED-CONTROLLED-CATALYTIC-VALUE-LIFECYCLE-SELECTION-BRIDGE"
    return {
        "schema":ASSESSMENT_SCHEMA,"status":status,"qualified_source_count":qualified,
        "source_count":len(results),"action_trajectory_fingerprints_unique":independence,
        "source_results":results,"target_file_sha256":_sha256_file(target_path),"study_file_sha256":_sha256_file(study_path),
        "interpretation": "Qualifies only a controlled inherited value-sign -> ordinary lifetime graph learning -> objective lifecycle selection bridge; it does not qualify de-novo evolved value or context generalization." if panel_qualified else "The controlled inherited value-sign lifecycle bridge did not meet its frozen source gate.",
    }


def main():
    p=argparse.ArgumentParser();p.add_argument('--target',required=True);p.add_argument('--study',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    r=assess(a.target,a.study);_write_json(Path(a.output),r);print(json.dumps({"status":r["status"],"qualified_source_count":r["qualified_source_count"]},indent=2))
if __name__=='__main__':main()
