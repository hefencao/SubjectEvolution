"""Frozen contract builder for fresh compact first-write locus/policy-gain diagnostic."""
from __future__ import annotations
import hashlib, importlib.util, json
from pathlib import Path
from typing import Any
import numpy as np

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
STUDY_ID="SUBJECT-NN-COMPACT-WRITE-LOCUS-POLICY-GAIN-DIAGNOSTIC-V1"
TARGET_SCHEMA="se-subject-vm-compact-write-locus-policy-gain-target-v1"
RAW_SCHEMA="se-subject-vm-compact-write-locus-policy-gain-raw-v1"
PANEL_SCHEMA="se-subject-vm-compact-write-locus-policy-gain-panel-v1"
RESULT_SUBDIR="subject_vm_compact_write_locus_policy_gain_v1"
RUNTIME_BASELINE_VERSION="0.265.0"
INITIAL_ENTITIES=24
MAX_ENTITIES=64
SOURCE_SEARCH_TICKS=256
FUTURE_POLICY_ACTIVATIONS=1
THOUGHT_EVENT_CAPACITY=64
THOUGHT_EVENT_RETENTION_TICKS=48
GENERATION_REQUIREMENT=1
STRUCTURE_CANDIDATE_SEEDS=tuple(range(360101,360125))
WORLD_SEEDS=tuple(range(360201,360217))
ASSIGNMENT_SEEDS=tuple(range(360301,360317))
WORLD_SPECS=tuple({"ordinal":i,"world_seed":WORLD_SEEDS[i],"assignment_seed":ASSIGNMENT_SEEDS[i]} for i in range(len(WORLD_SEEDS)))
POLICY_DECISION_ELIGIBILITY_SCHEMA="sampled-categorical-causal-ancestry-score-v1"
FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA="sampled-policy-decision-v1"
STATIC_AFFORDANCE_SCHEMA="static-sampled-policy-causal-learning-affordance-v2"
PREINTENT_PROJECTION_SCHEMA="se-exact-branch-preintent-physical-world-body-v1"
ANCHOR_TIE_BREAK="earliest world tick, then lexicographic numeric (entity_id, subject_id) among generation>=1 branchable owner-lifetime first persistent writers"

AFF_PATH=PROJECT/"studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/contract.py"
MARGIN_PATH=PROJECT/"studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v2/contract.py"
def _load(name:str,path:Path):
    spec=importlib.util.spec_from_file_location(name,path)
    if spec is None or spec.loader is None: raise RuntimeError(f"cannot load {path}")
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
AFF=_load("write_locus_affordance_owner",AFF_PATH)
MARGIN=_load("write_locus_margin_owner",MARGIN_PATH)
compact_margin_metrics=MARGIN.compact_margin_metrics

def canonical_sha256(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def file_sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def selected_structure_descriptors()->tuple[list[dict[str,Any]],dict[str,dict[str,int]],int,int]:
    supply=AFF.candidate_supply(STRUCTURE_CANDIDATE_SEEDS)
    positives=[dict(x) for x in supply["descriptors"]]
    if len(positives)<INITIAL_ENTITIES: raise RuntimeError("fresh v2-positive candidate supply insufficient")
    selected=positives[:INITIAL_ENTITIES]
    if len({x["structural_sha256"] for x in selected})!=INITIAL_ENTITIES: raise RuntimeError("selected structure hashes not unique")
    if any(x.get("affordance_schema")!=STATIC_AFFORDANCE_SCHEMA for x in selected): raise RuntimeError("selected affordance schema drift")
    return selected,dict(supply["per_seed"]),int(supply["v1_positive"]),int(supply["v2_positive"])

def materialize_structure_arrays(descriptors:list[dict[str,Any]])->tuple[dict[str,np.ndarray],list[str]]:
    if len(descriptors)!=INITIAL_ENTITIES: raise ValueError("descriptor count")
    cache={}; selected=[]; hashes=[]
    for item in descriptors:
        seed=int(item["candidate_seed"]); row=int(item["source_row"])
        if seed not in STRUCTURE_CANDIDATE_SEEDS: raise ValueError("seed outside frozen candidate pool")
        runtime=cache.setdefault(seed,AFF._candidate_runtime(seed)); storage=runtime.storage
        if storage is None: raise RuntimeError("candidate storage missing")
        rec=AFF.static_affordance_v2_record(storage,row)
        if rec["static_sampled_policy_causal_learning_affordance"] is not True: raise ValueError("descriptor lost v2 affordance")
        digest=AFF.V1.structural_hash(storage,row)
        if digest!=item["structural_sha256"]: raise ValueError("descriptor hash drift")
        selected.append((storage,row)); hashes.append(digest)
    names=selected[0][0].structural_array_names()
    arrays={name:np.stack([np.asarray(getattr(st,name)[row]).copy() for st,row in selected],axis=0) for name in names}
    return arrays,hashes

def assignment_indices(seed:int)->list[int]:
    values=np.random.default_rng(int(seed)).permutation(INITIAL_ENTITIES).astype(np.int32).tolist()
    if sorted(values)!=list(range(INITIAL_ENTITIES)): raise RuntimeError("assignment permutation drift")
    return [int(x) for x in values]

def world_spec(world_seed:int)->dict[str,int]:
    matches=[x for x in WORLD_SPECS if int(x["world_seed"])==int(world_seed)]
    if len(matches)!=1: raise ValueError("world seed outside target")
    return dict(matches[0])

def target_source_paths()->tuple[str,...]:
    base="studies/d1z_subject_vm_compact_write_locus_policy_gain_v1"
    paths=(
      "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md",
      "docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md",
      "docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md",
      "docs/迭代/v0.390_fresh355_all_anchor_policy_margin结果与动态policy_gain下一步.md",
      "docs/迭代/v0.391_first_write_to_action_differential_policy_gain_source-first审查.md",
      "docs/迭代/v0.392_fresh_compact_write_locus_policy_gain资格预注册.md",
      "studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/contract.py",
      "studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v2/contract.py",
      "studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v2/run_probe.py",
      "studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/contract.py",
      "studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/run_probe.py",
      f"{base}/README.md",f"{base}/LOCAL_RUN_COMMANDS.md",f"{base}/contract.py",f"{base}/fresh_seed_audit.json",
      f"{base}/run_probe.py",f"{base}/run_panel.py",f"{base}/independent_assessment.py",f"{base}/study.json",f"{base}/test_contract.py",
      "configs/mvp_small.json","src/se/random_api.py","src/se/policy.py","src/se/runtime/sim.py","src/se/runtime/subject_vm_activation.py",
      "src/se/subject_vm/activation.py","src/se/subject_vm/runtime.py","src/se/subject_vm/storage.py","src/se/subject_vm/config.py",
      "src/se/subject_vm/eligibility.py","src/se/subject_vm/policy_decision_eligibility.py","src/se/subject_vm/feedback_plasticity.py",
    )
    if len(paths)!=len(set(paths)): raise RuntimeError("duplicate source path")
    return paths

def build_target(*,project:Path=PROJECT)->dict[str,Any]:
    audit=json.loads((STUDY/"fresh_seed_audit.json").read_text())
    expected=[*STRUCTURE_CANDIDATE_SEEDS,*WORLD_SEEDS,*ASSIGNMENT_SEEDS]
    if audit.get("candidate_seeds")!=expected or audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions")!=[] or audit.get("selected_family")!="360xxx": raise ValueError("fresh audit")
    selected,counts,v1_total,v2_total=selected_structure_descriptors(); arrays,hashes=materialize_structure_arrays(selected)
    sources=target_source_paths(); missing=[x for x in sources if not (project/x).is_file()]
    if missing: raise FileNotFoundError(missing)
    unsigned={
      "schema":TARGET_SCHEMA,"study_id":STUDY_ID,"evidence_class":"PREREGISTRATION","parent_experiment_id":"SUBJECT-NN-FIRST-WRITE-TO-ACTION-DIFFERENTIAL-POLICY-GAIN-REVIEW","runtime_baseline_version":RUNTIME_BASELINE_VERSION,
      "question":"For fresh v2-qualified generation>=1 first persistent-write anchors, how do exact learned write locus/delta, write-time aggregate versus latest sampled-policy eligibility, graph-owned modulation, next-policy scheduling and Action mask determine first-future-policy valid-Action differential gain?",
      "structure_panel":{"candidate_seeds":list(STRUCTURE_CANDIDATE_SEEDS),"candidate_v1_positive_count":v1_total,"candidate_v2_positive_count":v2_total,"candidate_positive_count_by_seed":counts,"selected_descriptors":selected,"selected_structure_hashes":hashes,"selected_panel_sha256":canonical_sha256(selected),"selected_count":len(selected),"all_v2_positive":True,"arrays_materialized_for_verification_only":list(arrays)},
      "worlds":[dict(x) for x in WORLD_SPECS],
      "source_search_contract":{"ticks_max":SOURCE_SEARCH_TICKS,"initial_entities":INITIAL_ENTITIES,"max_entities":MAX_ENTITIES,"generation_requirement":GENERATION_REQUIREMENT,"anchor_tie_break":ANCHOR_TIE_BREAK,"owner_lifetime_first_persistent_write_only":True,"quantized_nonpersistent_is_not_write":True,"predeath_capture":True,"no_survivor_skip":True,"policy_decision_schema":POLICY_DECISION_ELIGIBILITY_SCHEMA,"feedback_plasticity_eligibility_source_schema":FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA,"v2_static_floor":STATIC_AFFORDANCE_SCHEMA},
      "branch_contract":{"treated_owner_count":1,"trusted_clone_exact":True,"scoped_neutralization":True,"future_learning_enabled_both_branches":True,"preintent_projection_schema":PREINTENT_PROJECTION_SCHEMA,"future_policy_activations":FUTURE_POLICY_ACTIVATIONS,"fixed_horizon_not_outcome_tuned":True,"persistent_full_multi_owner_trace":False,"same_owner_B2_definition_changed":False},
      "observer_contract":{"study_local_only":True,"forward_path_write":False,"capture_exact_changed_loci":True,"capture_per_locus_persistent_delta":True,"capture_feedback_modulation":True,"capture_write_time_decayed_aggregate_policy_eligibility_and_age":True,"capture_latest_nonzero_per_locus_policy_net_mark_before_write":True,"latest_mark_capture_method":"study-local before/after slow policy eligibility commit delta with per-locus last-nonzero retention","capture_locus_schedule_delay_output_metadata":True,"capture_first_future_policy_mask_and_logits":True,"capture_fixed_draw_probability_cdf":True,"dynamic_gain":"max absolute valid-Action combined-logit shift divided by first-write persistent L1","history_mixture":"write-time aggregate eligibility minus decayed latest commit net mark","no_reward_value_correct_action_or_outcome_selector":True},
      "diagnostic_contract":{"world_count":len(WORLD_SPECS),"one_worker_wave_budget":True,"no_opportunity_is_censor_not_negative":True,"owner_reentry_absence_is_censor":True,"invalid_branch_fails_closed":True,"no_prevalence_pass_threshold":True,"no_action_crossing_requirement":True,"selection_qualification":False,"learning_rate_temperature_temporal_tuning":False,"event_consumer_admission":False},
      "execution_contract":{"world_process_isolation":True,"world_count":len(WORLD_SPECS),"max_workers_allowed":[0,16],"single_use_result_root":True,"runner_scientific_assessment":False,"independent_raw_only_assessment":True,"single_use_assessment":True,"partial_resume_or_rerun":False,"mechanical_completeness_before_assessment":{"final_worlds":len(WORLD_SPECS),"observation_reports":len(WORLD_SPECS),"world_manifests":len(WORLD_SPECS),"partials":0}},
      "fresh_seed_audit":audit,"mechanical_preflight":{"preregistration_simulation_runs":0,"shared_runtime_change":False},
      "source_identity":[{"path":x,"sha256":file_sha256(project/x)} for x in sources],
      "claim_boundary":"Observer-only first-write locus/policy-gain decomposition. It cannot qualify Selection, tune step_scale/temperature/temporal basis, alter same-owner B2, add an event-keyed delayed Action consumer, admit latent ownership/correlated mutation, or authorize catalytic screening."
    }
    return {**unsigned,"canonical_sha256":canonical_sha256(unsigned)}

def verify_target(*,project:Path,target:Path)->dict[str,Any]:
    d=json.loads(target.read_text()); can=d.get("canonical_sha256"); unsigned={k:v for k,v in d.items() if k!="canonical_sha256"}
    if d.get("schema")!=TARGET_SCHEMA or d.get("study_id")!=STUDY_ID or canonical_sha256(unsigned)!=can: raise ValueError("target identity")
    if d.get("runtime_baseline_version")!=RUNTIME_BASELINE_VERSION: raise ValueError("runtime baseline drift")
    if d.get("execution_contract",{}).get("world_count")!=16 or d.get("execution_contract",{}).get("max_workers_allowed")!=[0,16]: raise ValueError("execution drift")
    if d.get("branch_contract",{}).get("future_policy_activations")!=1 or d.get("observer_contract",{}).get("forward_path_write") is not False: raise ValueError("observer/branch drift")
    for e in d.get("source_identity",[]):
        p=project/e["path"]
        if not p.is_file() or file_sha256(p)!=e["sha256"]: raise ValueError(f"source drift {e['path']}")
    return {"study_id":STUDY_ID,"target_sha256":can,"source_identity_count":len(d["source_identity"]),"world_count":16,"panel_sha256":d["structure_panel"]["selected_panel_sha256"]}
