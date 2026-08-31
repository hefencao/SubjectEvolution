"""Frozen contract for fresh v2 first-B0 compact fixed-draw policy-margin diagnostic."""
from __future__ import annotations
import hashlib, importlib.util, json
from pathlib import Path
from typing import Any
import numpy as np

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
STUDY_ID="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-DIAGNOSTIC-V2"
TARGET_SCHEMA="se-subject-vm-v2-b0-all-anchor-policy-margin-target-v2"
RAW_SCHEMA="se-subject-vm-v2-b0-all-anchor-policy-margin-raw-v2"
PANEL_SCHEMA="se-subject-vm-v2-b0-all-anchor-policy-margin-panel-v2"
RESULT_SUBDIR="subject_vm_v2_b0_all_anchor_policy_margin_v2"
RUNTIME_BASELINE_VERSION="0.265.0"
INITIAL_ENTITIES=24
MAX_ENTITIES=64
SOURCE_SEARCH_TICKS=256
POST_INTERVENTION_TICKS=16
MIN_EVALUABLE_WORLDS=24
THOUGHT_EVENT_CAPACITY=64
THOUGHT_EVENT_RETENTION_TICKS=48
GENERATION_REQUIREMENT=1
STRUCTURE_CANDIDATE_SEEDS=tuple(range(355101,355125))
WORLD_SEEDS=tuple(range(355201,355233))
ASSIGNMENT_SEEDS=tuple(range(355301,355333))
WORLD_SPECS=tuple({"ordinal":i,"world_seed":WORLD_SEEDS[i],"assignment_seed":ASSIGNMENT_SEEDS[i]} for i in range(len(WORLD_SEEDS)))
POLICY_DECISION_ELIGIBILITY_SCHEMA="sampled-categorical-causal-ancestry-score-v1"
FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA="sampled-policy-decision-v1"
STATIC_AFFORDANCE_SCHEMA="static-sampled-policy-causal-learning-affordance-v2"
PREINTENT_PROJECTION_SCHEMA="se-exact-branch-preintent-physical-world-body-v1"
FIRST_WRITE_OBSERVER="layered pre-death ordinary execute_activation returned-batch/accounting provenance plus pre/post float32 persistent learned-state mutation"
ANCHOR_TIE_BREAK="earliest world tick, then lexicographic numeric (entity_id, subject_id) among generation>=1 branchable owner-lifetime first persistent writers"

AFF_PATH=PROJECT/"studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/contract.py"
def _load(name:str,path:Path):
    spec=importlib.util.spec_from_file_location(name,path)
    if spec is None or spec.loader is None: raise RuntimeError(f"cannot load {path}")
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
AFF=_load("v2_margin_affordance_owner",AFF_PATH)

def canonical_sha256(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def file_sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def candidate_positive_descriptors()->tuple[list[dict[str,Any]],dict[str,dict[str,int]]]:
    supply=AFF.candidate_supply(STRUCTURE_CANDIDATE_SEEDS)
    return [dict(x) for x in supply["descriptors"]], dict(supply["per_seed"])

def selected_structure_descriptors()->tuple[list[dict[str,Any]],dict[str,dict[str,int]],int]:
    positives,counts=candidate_positive_descriptors()
    if len(positives)<INITIAL_ENTITIES: raise RuntimeError("fresh v2-positive candidate supply insufficient")
    selected=[dict(x) for x in positives[:INITIAL_ENTITIES]]
    if len({x["structural_sha256"] for x in selected})!=INITIAL_ENTITIES: raise RuntimeError("selected structure hashes not unique")
    if any(x.get("affordance_schema")!=STATIC_AFFORDANCE_SCHEMA for x in selected): raise RuntimeError("selected affordance schema drift")
    return selected,counts,len(positives)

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
    m=[x for x in WORLD_SPECS if int(x["world_seed"])==int(world_seed)]
    if len(m)!=1: raise ValueError("world seed outside target")
    return dict(m[0])

def _owner_key(item:dict[str,Any])->str:
    return f"{int(item['entity_id'])}:{int(item['subject_id'])}"

def _same(a:Any,b:Any)->bool:
    if isinstance(a,list) or isinstance(b,list):
        try:return bool(np.array_equal(np.asarray(a),np.asarray(b)))
        except Exception:return a==b
    return a==b

def compact_margin_metrics(learned:dict[str,Any],neutral:dict[str,Any])->dict[str,Any]:
    """Pure independent metric over one treated-owner learned/neutral policy snapshot."""
    for key in ("subject_vm_logits","combined_logits","probabilities","cumulative_probabilities","random_key_uint64","uniform_draw","draw_index","sampled_action","recomputed_action","canonical_intent"):
        if key not in learned or key not in neutral: raise ValueError(f"missing compact field {key}")
    if int(learned["random_key_uint64"])!=int(neutral["random_key_uint64"]): raise ValueError("random key mismatch")
    if float(learned["uniform_draw"])!=float(neutral["uniform_draw"]): raise ValueError("uniform draw mismatch")
    if int(learned["draw_index"])!=int(neutral["draw_index"]): raise ValueError("draw index mismatch")
    if int(learned["sampled_action"])!=int(learned["recomputed_action"]) or int(neutral["sampled_action"])!=int(neutral["recomputed_action"]): raise ValueError("recomputed action mismatch")
    lsv=np.asarray(learned["subject_vm_logits"],dtype=np.float64); nsv=np.asarray(neutral["subject_vm_logits"],dtype=np.float64)
    lc=np.asarray(learned["combined_logits"],dtype=np.float64); nc=np.asarray(neutral["combined_logits"],dtype=np.float64)
    lp=np.asarray(learned["probabilities"],dtype=np.float64); npb=np.asarray(neutral["probabilities"],dtype=np.float64)
    lcdf=np.asarray(learned["cumulative_probabilities"],dtype=np.float64); ncdf=np.asarray(neutral["cumulative_probabilities"],dtype=np.float64)
    if not (lsv.shape==nsv.shape==lc.shape==nc.shape==lp.shape==npb.shape==lcdf.shape==ncdf.shape) or lcdf.ndim!=1 or lcdf.size<2: raise ValueError("compact vector shape mismatch")
    u=float(learned["uniform_draw"]); ld=(lcdf[:-1]-u); nd=(ncdf[:-1]-u)
    lcount=int(np.count_nonzero(ld<0.0)); ncount=int(np.count_nonzero(nd<0.0))
    if lcount!=int(learned["sampled_action"]) or ncount!=int(neutral["sampled_action"]): raise ValueError("stored CDF does not reconstruct sampled action")
    flips=np.flatnonzero((ld<0.0)!=(nd<0.0)).astype(np.int32).tolist()
    return {
        "max_abs_subject_vm_logit_shift":float(np.max(np.abs(lsv-nsv))),
        "max_abs_combined_logit_shift":float(np.max(np.abs(lc-nc))),
        "probability_total_variation":float(0.5*np.sum(np.abs(lp-npb))),
        "max_abs_cdf_shift":float(np.max(np.abs(lcdf-ncdf))),
        "learned_internal_cdf_minus_draw":ld.tolist(),"neutral_internal_cdf_minus_draw":nd.tolist(),
        "learned_nearest_boundary_margin":float(np.min(np.abs(ld))),"neutral_nearest_boundary_margin":float(np.min(np.abs(nd))),
        "boundary_flip_indices":[int(x) for x in flips],"boundary_flip_count":len(flips),
        "action_index_delta_from_boundaries":int(lcount-ncount),
        "sampled_action_diverged":int(learned["sampled_action"])!=int(neutral["sampled_action"]),
        "canonical_intent_diverged":not _same(learned["canonical_intent"],neutral["canonical_intent"]),
    }

def summarize_world_records(records:list[dict[str,Any]],treated_owner_key:str)->dict[str,Any]:
    if not records: raise ValueError("evaluable branch requires records")
    first=None; offset0=None; metric_rows=[]
    for expected,rec in enumerate(records):
        if int(rec.get("tick_offset",-1))!=expected: raise ValueError("tick offset drift")
        if str(rec.get("treated_owner_key"))!=str(treated_owner_key): raise ValueError("treated owner drift")
        metrics=compact_margin_metrics(rec["learned"],rec["neutral"]); metric_rows.append(metrics)
        if expected==0: offset0=metrics
        action_keys=list(rec.get("action_divergent_owner_keys",[])); intent_keys=list(rec.get("intent_divergent_owner_keys",[]))
        owners=sorted(set(action_keys)|set(intent_keys))
        if first is None and owners:
            first={"tick_offset":expected,"owner_keys":owners,"treated_owner_first":treated_owner_key in owners,"cross_owner_first":bool(set(owners)-{treated_owner_key}),"treated_owner_sampled_action_diverged":bool(metrics["sampled_action_diverged"]),"treated_owner_canonical_intent_diverged":bool(metrics["canonical_intent_diverged"])}
    assert offset0 is not None
    return {"offset0":offset0,"records_assessed":len(records),"first_action_or_intent_divergence":first,"bounded_crossing":first is not None,"metric_rows":metric_rows}

def target_source_paths()->tuple[str,...]:
    base="studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v2"
    paths=(
      "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md","docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md","docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md",
      "docs/迭代/v0.369_full_fd_bounded_action_trace_v3结果与下一步.md","docs/迭代/v0.380_valid_v4_mediation_alignment_sampled_policy_affordance_source-first审查.md","docs/迭代/v0.384_v2_capability_sampled_policy_B0_colocalization资格结果.md","docs/迭代/v0.385_v2_B0_all_anchor_policy_margin_source-first审查.md","docs/迭代/v0.386_fresh_v2_B0_all_anchor_policy_margin资格预注册.md","docs/迭代/v0.387_all_anchor_policy_margin_350xxx执行中止与target_payload调用边界.md","docs/迭代/v0.388_policy_margin_validated_target_payload_zero_sim修复.md","docs/迭代/v0.389_fresh_replacement_v2_B0_all_anchor_policy_margin资格预注册.md",
      "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/contract.py","studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/run_probe.py",
      "studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/contract.py","studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/run_probe.py",
      "studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/contract.py",
      f"{base}/README.md",f"{base}/LOCAL_RUN_COMMANDS.md",f"{base}/contract.py",f"{base}/fresh_seed_audit.json",f"{base}/run_probe.py",f"{base}/run_panel.py",f"{base}/independent_assessment.py",f"{base}/study.json",f"{base}/test_contract.py",
      "configs/mvp_small.json","src/se/random_api.py","src/se/policy.py","src/se/runtime/sim.py","src/se/runtime/categorical_sampling_trace.py","src/se/subject_vm/runtime.py","src/se/subject_vm/storage.py","src/se/subject_vm/feedback_plasticity.py","src/se/subject_vm/policy_decision_eligibility.py",
    )
    if len(paths)!=len(set(paths)): raise RuntimeError("duplicate source path")
    return paths

def build_target(*,project:Path=PROJECT)->dict[str,Any]:
    audit=json.loads((STUDY/"fresh_seed_audit.json").read_text())
    expected=[*STRUCTURE_CANDIDATE_SEEDS,*WORLD_SEEDS,*ASSIGNMENT_SEEDS]
    if audit.get("candidate_seeds")!=expected or audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions")!=[]: raise ValueError("fresh audit")
    selected,counts,total=selected_structure_descriptors(); arrays,hashes=materialize_structure_arrays(selected)
    sources=target_source_paths(); missing=[x for x in sources if not (project/x).is_file()]
    if missing: raise FileNotFoundError(missing)
    unsigned={
      "schema":TARGET_SCHEMA,"study_id":STUDY_ID,"evidence_class":"PREREGISTRATION","parent_experiment_id":"SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-TARGET-PAYLOAD-INVOCATION-REPAIR","runtime_baseline_version":RUNTIME_BASELINE_VERSION,
      "question":"For fresh v2-qualified generation>=1 first persistent-write anchors, how large is the treated-owner learned-vs-neutral fixed-draw categorical CDF displacement relative to decision boundaries at offset0, and how often does it manifest as sampled Action/canonical intent within the unchanged 16-tick window?",
      "structure_panel":{"candidate_seeds":list(STRUCTURE_CANDIDATE_SEEDS),"candidate_v2_positive_count":total,"candidate_positive_count_by_seed":counts,"selected_descriptors":selected,"selected_structure_hashes":hashes,"selected_panel_sha256":canonical_sha256(selected),"selected_count":len(selected),"all_v2_positive":True,"arrays_materialized_for_verification_only":list(arrays)},
      "worlds":[dict(x) for x in WORLD_SPECS],
      "source_search_contract":{"ticks_max":SOURCE_SEARCH_TICKS,"initial_entities":INITIAL_ENTITIES,"max_entities":MAX_ENTITIES,"generation_requirement":GENERATION_REQUIREMENT,"first_write_observer":FIRST_WRITE_OBSERVER,"anchor_tie_break":ANCHOR_TIE_BREAK,"owner_lifetime_first_persistent_write_only":True,"quantized_nonpersistent_is_not_write":True,"predeath_capture":True,"no_survivor_skip":True,"policy_decision_schema":POLICY_DECISION_ELIGIBILITY_SCHEMA,"feedback_plasticity_eligibility_source_schema":FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA,"v2_static_floor":STATIC_AFFORDANCE_SCHEMA},
      "branch_contract":{"treated_owner_count":1,"trusted_clone_exact":True,"scoped_neutralization":True,"future_learning_enabled_both_branches":True,"preintent_projection_schema":PREINTENT_PROJECTION_SCHEMA,"post_intervention_ticks":POST_INTERVENTION_TICKS,"fixed_horizon_not_outcome_tuned":True,"stop_on_first_any_owner_sampled_action_or_canonical_intent_divergence":True,"no_horizon_extension_after_no_crossing":True,"persistent_full_multi_owner_categorical_trace":False,"stateless_exact_categorical_recomputation":True,"same_owner_B2_definition_changed":False},
      "margin_contract":{"primary_surface":"offset0 treated-owner learned/neutral compact policy snapshot","internal_boundary_definition":"CDF_j-uniform_draw for j=0..A-2","nearest_boundary_margin":"min(abs(CDF_j-uniform_draw))","sampled_action_reconstruction":"count(CDF_j < uniform_draw)","continuous_fields":["max_abs_subject_vm_logit_shift","max_abs_combined_logit_shift","probability_total_variation","max_abs_cdf_shift","internal_cdf_minus_draw","nearest_boundary_margin"],"no_effect_threshold":True,"no_reward_value_or_correct_action":True,"secondary_surface":"bounded first sampled Action/canonical intent divergence within 16 ticks"},
      "diagnostic_contract":{"world_count":len(WORLD_SPECS),"min_evaluable_worlds":MIN_EVALUABLE_WORLDS,"no_opportunity_is_censor_not_negative":True,"invalid_branch_fails_closed":True,"insufficient_evaluable_is_inconclusive":True,"selection_qualification":False,"fitness_or_reproduction_endpoint":False,"learning_rate_or_temperature_tuning_from_result":False},
      "execution_contract":{"world_process_isolation":True,"world_count":len(WORLD_SPECS),"max_workers_allowed":[0,16],"single_use_result_root":True,"runner_scientific_assessment":False,"independent_raw_only_assessment":True,"single_use_assessment":True,"partial_resume_or_rerun":False,"mechanical_completeness_before_assessment":{"final_worlds":len(WORLD_SPECS),"observation_reports":len(WORLD_SPECS),"world_manifests":len(WORLD_SPECS),"partials":0}},
      "fresh_seed_audit":audit,"mechanical_preflight":{"preregistration_simulation_runs":0,"shared_runtime_change":False},
      "source_identity":[{"path":x,"sha256":file_sha256(project/x)} for x in sources],
      "claim_boundary":"Observer-only B0-to-policy margin diagnostic. It can describe offset0 fixed-draw categorical margins and bounded Action/intent manifestation; it cannot qualify Selection, tune learner/temperature, alter same-owner B2, admit latent ownership/correlated mutation, or authorize catalytic screening."
    }
    return {**unsigned,"canonical_sha256":canonical_sha256(unsigned)}

def verify_target(*,project:Path,target:Path)->dict[str,Any]:
    d=json.loads(target.read_text()); can=d.get("canonical_sha256"); unsigned={k:v for k,v in d.items() if k!="canonical_sha256"}
    if d.get("schema")!=TARGET_SCHEMA or d.get("study_id")!=STUDY_ID or canonical_sha256(unsigned)!=can: raise ValueError("target identity")
    if d.get("runtime_baseline_version")!=RUNTIME_BASELINE_VERSION: raise ValueError("runtime baseline drift")
    if d.get("execution_contract",{}).get("world_count")!=32 or d.get("execution_contract",{}).get("max_workers_allowed")!=[0,16]: raise ValueError("execution drift")
    if d.get("branch_contract",{}).get("post_intervention_ticks")!=16 or d.get("margin_contract",{}).get("no_effect_threshold") is not True: raise ValueError("margin contract drift")
    for e in d.get("source_identity",[]):
        p=project/e["path"]
        if not p.is_file() or file_sha256(p)!=e["sha256"]: raise ValueError(f"source drift {e['path']}")
    return {"study_id":STUDY_ID,"target_sha256":can,"source_identity_count":len(d["source_identity"]),"world_count":32,"panel_sha256":d["structure_panel"]["selected_panel_sha256"]}
