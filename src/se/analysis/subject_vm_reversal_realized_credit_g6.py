"""Assessment for SG-11G6 reversal exposure / realized-credit audit."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any
from se.experiments.subject_vm_short_paired_study import _sha256_file, _write_json

SCHEMA = "se-subject-vm-reversal-realized-credit-g6-assessment-v1"


def assess(report: dict[str, Any], target: dict[str, Any], g4: dict[str, Any]) -> dict[str, Any]:
    q = target["qualification"]
    g4_rows = {(int(r["seed"]), name): arms["intact"] for r in g4["records"] for name, arms in r["schemes"].items()}
    rows=[]; trajectory_diffs=[]
    for record in report["records"]:
        source_exposure=True; source_history=True; source_realization=True; schemes={}
        for name,p in record["schemes"].items():
            d=p["phase2_diagnostic"]; frozen=g4_rows[(int(record["seed"]),name)]
            diffs=[
                abs(float(p["forward_gain"])-float(frozen["forward_gain"])),
                abs(float(p["reversal_gain"])-float(frozen["reversal_gain"])),
                abs(float(p["post_reversed"]["correct_probability_mean"])-float(frozen["post_reversed"]["correct_probability_mean"])),
                abs(float(d["terminal_correct_fraction"])-float(frozen["phase2"]["correct_fraction"])),
            ]
            trajectory_diffs.extend(diffs)
            exposure=bool(
                float(p["pre_reversed"]["correct_probability_mean"]) <= float(q["maximum_pre_reversal_correct_probability"])
                and float(d["terminal_correct_fraction"]) <= float(q["maximum_reversal_terminal_correct_fraction"])
                and float(d["old_mapping_probability_mean"]) >= float(q["minimum_old_mapping_probability"])
            )
            gap=float(d["terminal_linear_reversal_signal_positive_fraction"])-float(d["combined_linear_reversal_signal_positive_fraction"])
            history=bool(
                float(d["terminal_linear_reversal_signal_positive_fraction"]) >= float(q["minimum_terminal_positive_signal_fraction"])
                and gap >= float(q["minimum_history_interference_positive_fraction_gap"])
                and float(d["history_flips_positive_terminal_signal_fraction"]) >= float(q["minimum_history_flip_fraction"])
            )
            realization=bool(
                float(d["actual_matches_combined_signal_sign_fraction"]) >= float(q["minimum_actual_combined_sign_agreement"])
                and float(d["zero_actual_update_with_nonzero_combined_signal_fraction"]) <= float(q["maximum_zero_actual_with_signal_fraction"])
                and float(d["parameter_bound_row_fraction_before_feedback"]) <= float(q["maximum_parameter_bound_fraction"])
            )
            source_exposure &= exposure; source_history &= history; source_realization &= realization
            schemes[name]={
                "trajectory_max_abs_diff": max(diffs), "exposure_confidence_bottleneck": exposure,
                "hidden_history_interference": history, "downstream_realization_clean": realization,
                "pre_reversal_correct_probability": float(p["pre_reversed"]["correct_probability_mean"]),
                "terminal_correct_fraction": float(d["terminal_correct_fraction"]),
                "old_mapping_probability_mean": float(d["old_mapping_probability_mean"]),
                "terminal_positive_signal_fraction": float(d["terminal_linear_reversal_signal_positive_fraction"]),
                "combined_positive_signal_fraction": float(d["combined_linear_reversal_signal_positive_fraction"]),
                "history_interference_gap": gap,
                "history_flip_fraction": float(d["history_flips_positive_terminal_signal_fraction"]),
                "actual_combined_sign_agreement": float(d["actual_matches_combined_signal_sign_fraction"]),
                "parameter_bound_fraction": float(d["parameter_bound_row_fraction_before_feedback"]),
                "zero_actual_with_signal_fraction": float(d["zero_actual_update_with_nonzero_combined_signal_fraction"]),
                "gate_reversal_margin_change_mean": float(d["gate_reversal_margin_change_mean"]),
                "reversal_gain": float(p["reversal_gain"]),
            }
        isolation=bool(not record["subject_path_changed"] and not record["observer_writes_back"] and not record["terminal_or_latest_selector"] and not record["outcome_identity_credit"] and not record["response_window_credit_owner"] and record["replays_g4_intact_rng_identity"])
        rows.append({"seed":int(record["seed"]),"trajectory_match":max(s["trajectory_max_abs_diff"] for s in schemes.values()) <= 1e-12,"exposure_confidence_source":bool(source_exposure and isolation),"history_interference_source":bool(source_history and isolation),"downstream_realization_clean_source":bool(source_realization and isolation),"subject_path_isolation":isolation,"schemes":schemes})
    required=int(q["required_qualified_sources"]); exposure=sum(int(r["exposure_confidence_source"]) for r in rows); history=sum(int(r["history_interference_source"]) for r in rows); realization=sum(int(r["downstream_realization_clean_source"]) for r in rows); matched=max(trajectory_diffs,default=0.0) <= 1e-12
    if not matched: status="G6-G4-TRAJECTORY-MISMATCH"
    elif exposure>=required and history>=required and realization>=required: status="QUALIFIED-MIXED-REVERSAL-EXPOSURE-CONFIDENCE-AND-HIDDEN-HISTORY-INTERFERENCE"
    elif exposure>=required and realization>=required: status="QUALIFIED-REVERSAL-EXPOSURE-CONFIDENCE-BOTTLENECK-HISTORY-INTERFERENCE-NOT-QUALIFIED"
    elif history>=required and realization>=required: status="QUALIFIED-HIDDEN-HISTORY-INTERFERENCE-EXPOSURE-CONFIDENCE-NOT-QUALIFIED"
    elif realization<required: status="G6-DOWNSTREAM-REALIZATION-OR-BOUNDARY-BOTTLENECK"
    else: status="G6-ROOT-CAUSE-CLASS-NOT-QUALIFIED"
    return {"schema":SCHEMA,"status":status,"source_count":len(rows),"required_qualified_sources":required,"trajectory_match":matched,"max_g4_trajectory_abs_diff":max(trajectory_diffs,default=0.0),"exposure_confidence_source_count":exposure,"history_interference_source_count":history,"downstream_realization_clean_source_count":realization,"source_results":rows,"authorized_claims":["G6 distinguishes low reversed-Action exposure/confidence from hidden-history interference on the exact frozen G4 subject trajectory","G6 can exclude downstream clipping/bounds only when realized-update gates qualify"],"forbidden_claims":["G6 authorizes temperature/exploration rescue","G6 authorizes terminal/latest selection or fixed temporal mix","G6 proves either diagnosed factor is sufficient alone"],"next_stage":"if mixed diagnosis qualifies, design one ordinary graph-owned mechanism that can alter action commitment/exploration dynamics without phase labels or correct-action knowledge; do not combine it with temporal-mix rescue in the same candidate"}


def main()->None:
    pa=argparse.ArgumentParser(); pa.add_argument('--report',required=True); pa.add_argument('--target',required=True); pa.add_argument('--g4-report',required=True); pa.add_argument('--output',required=True); a=pa.parse_args()
    rp=Path(a.report).resolve(); tp=Path(a.target).resolve(); gp=Path(a.g4_report).resolve()
    result=assess(json.loads(rp.read_text()),json.loads(tp.read_text()),json.loads(gp.read_text())); result['study_file_sha256']=_sha256_file(rp); result['target_file_sha256']=_sha256_file(tp); result['g4_file_sha256']=_sha256_file(gp); _write_json(Path(a.output).resolve(),result); print(json.dumps({k:result[k] for k in ('status','exposure_confidence_source_count','history_interference_source_count','downstream_realization_clean_source_count','max_g4_trajectory_abs_diff')},indent=2))
if __name__=='__main__': main()
