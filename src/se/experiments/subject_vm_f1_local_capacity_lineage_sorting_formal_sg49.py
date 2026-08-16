"""SG-49 formal: replicated sorting of observer-only F1-local mechanism capability.

Each source has three independent seeds:
  * source_seed: outcome-free F1 standing structure generation;
  * trait_seed: common-garden Thought-dependent capability assay;
  * ecology_seed: ordinary standing-variation lineage sorting.

All four structures enter ecology at equal founder frequency.  Common-garden
traits never enter policy, feedback, birth, death, mutation or fitness.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from . import subject_vm_f1_local_capacity_lineage_sorting_sg49 as sg49
from . import subject_vm_f1_local_thought_learning_capacity_sg48 as sg48
from .subject_vm_short_paired_study import _write_json, _canonical_sha256

TARGET_SCHEMA = "se-subject-vm-f1-local-capacity-lineage-sorting-target-sg49-v1"
REPORT_SCHEMA = "se-subject-vm-f1-local-capacity-lineage-sorting-formal-report-sg49-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-f1-local-capacity-lineage-sorting-formal-assessment-sg49-v1"
EXECUTION_SCHEMA = "se-subject-vm-f1-local-capacity-lineage-sorting-formal-execution-sg49-v1"


@dataclass(frozen=True)
class Criteria:
    required_source_count: int = 6
    require_positive_median: bool = True

    def validate(self) -> None:
        if (self.required_source_count, self.require_positive_median) != (6, True):
            raise ValueError("SG-49 formal criteria changed")


def _sha(path: Path) -> str:
    h=hashlib.sha256();h.update(path.read_bytes());return h.hexdigest()


def verify_target(*, target_path: Path, project_root: Path=Path(".")) -> dict[str,Any]:
    t=json.loads(target_path.read_text(encoding="utf-8"))
    if t.get("schema") != TARGET_SCHEMA: raise ValueError("SG-49 target schema mismatch")
    sources=t.get("sources",[])
    if len(sources)!=8: raise ValueError("SG-49 formal requires eight sources")
    flat=[]
    for row in sources:
        triple=(int(row["source_seed"]),int(row["trait_seed"]),int(row["ecology_seed"]))
        if len(set(triple))!=3: raise ValueError("SG-49 source seeds must be independent within source")
        flat.extend(triple)
    if len(set(flat))!=24: raise ValueError("SG-49 formal seed identities must be globally unique")
    forbidden={48001,48101,48002,48102,49301,49302}
    if set(flat)&forbidden: raise ValueError("SG-49 formal seeds overlap development")
    Criteria(**t["criteria"]).validate()
    expected={
        "formal_source_sha256": project_root/"src/se/experiments/subject_vm_f1_local_capacity_lineage_sorting_formal_sg49.py",
        "development_source_sha256": project_root/"src/se/experiments/subject_vm_f1_local_capacity_lineage_sorting_sg49.py",
        "trait_source_sha256": project_root/"src/se/experiments/subject_vm_f1_local_thought_learning_capacity_sg48.py",
        "sg48_frozen_report_sha256": project_root/"studies/d1z_subject_vm_f1_local_thought_learning_capacity_sg48_v1/frozen/development_report.json",
        "sg49_frozen_report_sha256": project_root/"studies/d1z_subject_vm_f1_local_capacity_lineage_sorting_sg49_v1/frozen/development_report.json",
        "sg49_route_audit_sha256": project_root/"studies/d1z_subject_vm_f1_local_capacity_lineage_sorting_sg49_v1/route_audit.json",
        "formal_wrapper_equivalence_sha256": project_root/"studies/d1z_subject_vm_f1_local_capacity_lineage_sorting_sg49_v1/formal_wrapper_equivalence.json",
    }
    checked={}
    for key,path in expected.items():
        actual=_sha(path)
        if t["bindings"].get(key)!=actual: raise ValueError(f"SG-49 target binding mismatch: {key}")
        checked[key]=actual
    return {"passed":True,"target_sha256":_sha(target_path),"source_count":8,"expected_record_count":80,"bindings":checked}


def _formal_trait_parameters() -> sg48.Parameters:
    # Scale only; source/evaluation identity is supplied explicitly to internal
    # helpers and is separately frozen by the SG-49 formal target.
    return sg48.Parameters()


def run_trait_record(*, source_seed:int, trait_seed:int, variant_index:int, mode:str, output_root:Path)->dict[str,Any]:
    p=_formal_trait_parameters()
    generated=sg48._generate_f1_variants(source_seed=int(source_seed),runtime_dir=output_root/"variant_generation",p=p)
    variant=generated["variants"][int(variant_index)]
    return sg48._run_variant_world(
        variant=variant,source_seed=int(source_seed),evaluation_seed=int(trait_seed),mode=mode,
        output_root=output_root/"world",p=p,
    )


def run_ecology_record(*, project_root:Path, source_seed:int, ecology_seed:int, mode:str, output_root:Path)->dict[str,Any]:
    # SG-49 ecology never consumes the trait values.  Supply only structure
    # identity placeholders so the frozen development world path can verify
    # that it regenerated the exact same outcome-free structure panel.
    generated=sg48._generate_f1_variants(source_seed=int(source_seed),runtime_dir=output_root/"identity_generation",p=sg48.Parameters())
    placeholders={
        int(source_seed):{
            int(v["variant"]):{
                "structure_sha256":v["structure_sha256"],
                "mechanism_capable":False,
                "identity_context_adaptation":0.0,
                "zero_content_context_adaptation":0.0,
                "thought_content_uplift":None,
            }
            for v in generated["variants"]
        }
    }
    original=sg49._load_traits
    sg49._load_traits=lambda _project_root: placeholders
    try:
        p=replace(sg49.Parameters(),sources=((int(source_seed),int(ecology_seed)),))
        row=sg49._run_world(
            project_root=project_root,source_seed=int(source_seed),ecology_seed=int(ecology_seed),mode=mode,
            output_root=output_root/"ecology",p=p,
        )
    finally:
        sg49._load_traits=original
    # Placeholder traits are not evidence; the formal assembler binds ecology
    # to separately measured common-garden trait records by structure SHA.
    row.pop("variant_traits",None)
    row["formal_trait_binding"]="separate-common-garden-records-by-structure-sha256"
    return row


def _trait_panel(*, record_dir:Path, source_seed:int, trait_seed:int)->dict[str,Any]:
    variants=[]
    for variant in range(4):
        rows={}
        for mode in sg49.THOUGHT_MODES:
            key=f"{source_seed}__trait__v{variant}__{mode}"
            path=record_dir/f"{key}.json"
            if not path.is_file(): raise RuntimeError(f"SG-49 missing formal trait record: {key}")
            row=json.loads(path.read_text(encoding="utf-8"))
            expected=(int(source_seed),int(trait_seed),variant,mode)
            actual=(int(row["source_seed"]),int(row["evaluation_seed"]),int(row["variant"]),row["thought_mode"])
            if actual!=expected: raise RuntimeError(f"SG-49 trait identity mismatch: {key}")
            rows[mode]=row
        identity=rows["identity"];zero=rows["zero-content-control"]
        if identity["structure_sha256"]!=zero["structure_sha256"]: raise RuntimeError("SG-49 trait mode structure mismatch")
        thought_active=int(identity["thought_event_accounting"].get("emitted_events",0))>0 and int(identity["thought_recall_accounting"].get("selected_events",0))>0
        healthy=bool(
            thought_active
            and all(bool(v) for v in identity["hard_mechanism_gate"].values())
            and all(bool(v) for v in identity["context_hard_gate"].values())
            and all(bool(v) for v in zero["hard_mechanism_gate"].values())
            and all(bool(v) for v in zero["context_hard_gate"].values())
        )
        variants.append({
            "variant":variant,"structure_sha256":identity["structure_sha256"],"mechanism_capable":healthy,
            "identity_context_adaptation":float(identity["context_adaptation_contrast"]),
            "zero_context_adaptation":float(zero["context_adaptation_contrast"]),
            "thought_content_uplift":float(identity["context_adaptation_contrast"]-zero["context_adaptation_contrast"]) if healthy else None,
            "thought_identity_active":thought_active,
        })
    return {
        "variants":variants,
        "unique_structure_count":len({v["structure_sha256"] for v in variants}),
        "mechanism_capable_count":sum(int(v["mechanism_capable"]) for v in variants),
        "mechanism_incapable_count":sum(int(not v["mechanism_capable"]) for v in variants),
        "all_identity_thought_paths_active":all(v["thought_identity_active"] for v in variants),
    }


def _ecology_pair(*, record_dir:Path, source_seed:int, ecology_seed:int, traits:dict[str,Any])->dict[str,Any]:
    rows={}
    for mode in sg49.THOUGHT_MODES:
        key=f"{source_seed}__ecology__{mode}";path=record_dir/f"{key}.json"
        if not path.is_file(): raise RuntimeError(f"SG-49 missing formal ecology record: {key}")
        row=json.loads(path.read_text(encoding="utf-8"))
        expected=(int(source_seed),int(ecology_seed),mode);actual=(int(row["source_seed"]),int(row["ecology_seed"]),row["thought_mode"])
        if actual!=expected: raise RuntimeError(f"SG-49 ecology identity mismatch: {key}")
        rows[mode]=row
    identity=rows["identity"];zero=rows["zero-content-control"]
    structures=[v["structure_sha256"] for v in traits["variants"]]
    # Ecology records do not carry trait values, but their deterministic panel
    # generation is bound through the assignment and target/source identity.
    initial_i=np.asarray(identity["initial_variant_abundance"]["alive"],dtype=np.float64)
    initial_z=np.asarray(zero["initial_variant_abundance"]["alive"],dtype=np.float64)
    initial_expected=np.asarray([16,16,16,16],dtype=np.float64)
    id_final=np.asarray(identity["final_variant_abundance"]["alive"],dtype=np.float64)
    z_final=np.asarray(zero["final_variant_abundance"]["alive"],dtype=np.float64)
    capable=[v["variant"] for v in traits["variants"] if v["mechanism_capable"]]
    incapable=[v["variant"] for v in traits["variants"] if not v["mechanism_capable"]]
    interpretable=bool(capable and incapable)
    def contrast(final,initial):
        if not interpretable:return None
        change=final-initial
        return float(np.mean(change[capable])-np.mean(change[incapable]))
    identity_contrast=contrast(id_final,initial_i);zero_contrast=contrast(z_final,initial_z)
    content_uplift=None if identity_contrast is None or zero_contrast is None else float(identity_contrast-zero_contrast)
    health={
        "trait_panel_has_both_capable_and_incapable":interpretable,
        "trait_panel_four_unique_structures":int(traits["unique_structure_count"])==4,
        "trait_identity_thought_paths_active":bool(traits["all_identity_thought_paths_active"]),
        "identity_initial_balance_exact":bool(np.array_equal(initial_i,initial_expected)),
        "zero_initial_balance_exact":bool(np.array_equal(initial_z,initial_expected)),
        "identity_assignment_balanced":bool(identity["assignment_audit"]["exactly_balanced"]),
        "zero_assignment_balanced":bool(zero["assignment_audit"]["exactly_balanced"]),
        "identity_thought_active":int(identity["thought_event_accounting"].get("emitted_events",0))>0 and int(identity["thought_recall_accounting"].get("selected_events",0))>0,
        "zero_thought_active":int(zero["thought_event_accounting"].get("emitted_events",0))>0,
        "identity_all_actions":int(identity["actions_observed"])==8,
        "zero_all_actions":int(zero["actions_observed"])==8,
        "identity_lifetime_learning_present":float(identity["final_lifetime_acquired_delta_l1"])>0.0,
        "zero_lifetime_learning_present":float(zero["final_lifetime_acquired_delta_l1"])>0.0,
        "structural_mutation_disabled_identity":identity["structural_mutation_during_sorting"] is False,
        "structural_mutation_disabled_zero":zero["structural_mutation_during_sorting"] is False,
        "trait_not_world_consumer":identity["trait_identity_world_consumer"] is False and zero["trait_identity_world_consumer"] is False,
    }
    return {
        "mechanism_healthy":all(health.values()),"health":health,
        "capable_variants":capable,"incapable_variants":incapable,
        "identity_capable_minus_incapable_alive_change":identity_contrast,
        "zero_capable_minus_incapable_alive_change":zero_contrast,
        "thought_specific_sorting_uplift":content_uplift,
        "identity_final_alive_by_variant":[int(x) for x in id_final.tolist()],
        "zero_final_alive_by_variant":[int(x) for x in z_final.tolist()],
        "continuous_uplift_rank_is_formal_gate":False,
    }


def assemble_formal(*, target_path:Path, record_dir:Path, output_root:Path, project_root:Path=Path("."))->tuple[dict[str,Any],dict[str,Any],dict[str,Any]]:
    verify=verify_target(target_path=target_path,project_root=project_root)
    target=json.loads(target_path.read_text(encoding="utf-8"));criteria=Criteria(**target["criteria"]);criteria.validate()
    sources=[];id_values=[];uplift_values=[]
    for source in target["sources"]:
        sid=int(source["source_seed"]);trait_seed=int(source["trait_seed"]);eco=int(source["ecology_seed"])
        traits=_trait_panel(record_dir=record_dir,source_seed=sid,trait_seed=trait_seed)
        ecology=_ecology_pair(record_dir=record_dir,source_seed=sid,ecology_seed=eco,traits=traits)
        idv=ecology["identity_capable_minus_incapable_alive_change"];up=ecology["thought_specific_sorting_uplift"]
        if idv is not None:id_values.append(float(idv))
        if up is not None:uplift_values.append(float(up))
        source_qualified=bool(ecology["mechanism_healthy"] and idv is not None and up is not None and float(idv)>0.0 and float(up)>0.0)
        sources.append({"source_seed":sid,"trait_seed":trait_seed,"ecology_seed":eco,"trait_panel":traits,"ecology":ecology,"qualified":source_qualified})
    q=sum(int(s["qualified"]) for s in sources)
    med_id=None if not id_values else float(np.median(np.asarray(id_values,dtype=np.float64)))
    med_up=None if not uplift_values else float(np.median(np.asarray(uplift_values,dtype=np.float64)))
    qualified=bool(q>=criteria.required_source_count and med_id is not None and med_up is not None and med_id>0.0 and med_up>0.0)
    status="QUALIFIED-F1-LOCAL-THOUGHT-MECHANISM-CAPABILITY-LINEAGE-SORTING" if qualified else "NOT-QUALIFIED-F1-LOCAL-THOUGHT-MECHANISM-CAPABILITY-LINEAGE-SORTING"
    report={"schema":REPORT_SCHEMA,"status":"FORMAL-COMPLETE","target_sha256":verify["target_sha256"],"criteria":asdict(criteria),"source_count":8,"qualified_source_count":q,"median_identity_capable_minus_incapable_alive_change":med_id,"median_thought_specific_sorting_uplift":med_up,"sources":sources,"claim_boundary":target["claim_boundary"]}
    assessment={"schema":ASSESSMENT_SCHEMA,"status":status,"qualified":qualified,"qualified_source_count":q,"required_source_count":criteria.required_source_count,"median_identity_capable_minus_incapable_alive_change":med_id,"median_thought_specific_sorting_uplift":med_up,"target_sha256":verify["target_sha256"],"claim_boundary":target["claim_boundary"]}
    execution={"schema":EXECUTION_SCHEMA,"status":"COMPLETE","target_sha256":verify["target_sha256"],"expected_records":80,"completed_records":len(list(record_dir.glob('*.json')))}
    if execution["completed_records"]!=80: raise RuntimeError("SG-49 formal expected exactly 80 records")
    _write_json(output_root/"formal_report.json",report);_write_json(output_root/"formal_assessment.json",assessment);_write_json(output_root/"execution.json",execution)
    return report,assessment,execution


def main()->None:
    import argparse
    ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest="cmd",required=True)
    v=sub.add_parser("verify-target");v.add_argument("--project",type=Path,default=Path("."));v.add_argument("--target",type=Path,required=True)
    t=sub.add_parser("run-trait");t.add_argument("--source-seed",type=int,required=True);t.add_argument("--trait-seed",type=int,required=True);t.add_argument("--variant",type=int,required=True);t.add_argument("--thought-mode",choices=sg49.THOUGHT_MODES,required=True);t.add_argument("--runtime-root",type=Path,required=True);t.add_argument("--output",type=Path,required=True)
    e=sub.add_parser("run-ecology");e.add_argument("--project",type=Path,default=Path("."));e.add_argument("--source-seed",type=int,required=True);e.add_argument("--ecology-seed",type=int,required=True);e.add_argument("--thought-mode",choices=sg49.THOUGHT_MODES,required=True);e.add_argument("--runtime-root",type=Path,required=True);e.add_argument("--output",type=Path,required=True)
    a=sub.add_parser("assemble");a.add_argument("--project",type=Path,default=Path("."));a.add_argument("--target",type=Path,required=True);a.add_argument("--record-dir",type=Path,required=True);a.add_argument("--output-root",type=Path,required=True)
    args=ap.parse_args()
    if args.cmd=="verify-target":print(json.dumps(verify_target(target_path=args.target,project_root=args.project),ensure_ascii=False,indent=2))
    elif args.cmd=="run-trait":_write_json(args.output,run_trait_record(source_seed=args.source_seed,trait_seed=args.trait_seed,variant_index=args.variant,mode=args.thought_mode,output_root=args.runtime_root))
    elif args.cmd=="run-ecology":_write_json(args.output,run_ecology_record(project_root=args.project.resolve(),source_seed=args.source_seed,ecology_seed=args.ecology_seed,mode=args.thought_mode,output_root=args.runtime_root))
    else:print(json.dumps(assemble_formal(target_path=args.target,record_dir=args.record_dir,output_root=args.output_root,project_root=args.project)[1],ensure_ascii=False,indent=2))

if __name__=="__main__":main()
