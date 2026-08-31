"""Frozen protocol-exact replacement contract for sampled-policy balanced all-pair integrated B2-B4 Selection v2."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import numpy as np

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
STUDY_ID="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V6"
TARGET_SCHEMA="se-subject-vm-sampled-policy-balanced-integrated-target-v6"
ARM_SCHEMA="se-subject-vm-sampled-policy-balanced-integrated-arm-v6"
PANEL_SCHEMA="se-subject-vm-sampled-policy-balanced-integrated-panel-v6"
RESULT_SUBDIR="subject_vm_sampled_policy_selection_integrated_v6"
BRANCH_SCHEMA="se-subject-vm-sampled-policy-balanced-integrated-branch-v6"
IDENTIFIED_LABEL="SAMPLED_POLICY_BALANCED_EXACT_FIRST_WRITE_SELECTION_COLOCALIZATION_IDENTIFIED"
SUCCESS_LABEL="REPEATABLE_SAMPLED_POLICY_BALANCED_EXACT_FIRST_WRITE_SELECTION_COLOCALIZATION"
STATIC_AFFORDANCE_SCHEMA="static-sampled-policy-causal-learning-affordance-v2"
POLICY_DECISION_ELIGIBILITY_SCHEMA="sampled-categorical-causal-ancestry-score-v1"
FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA="sampled-policy-decision-v1"
INITIAL_ENTITIES=24
MAX_ENTITIES=64
PANEL_TICKS=256
THOUGHT_EVENT_CAPACITY=64
THOUGHT_EVENT_RETENTION_TICKS=48
ASSIGNMENTS=("A","B")
CELLS=("H1","H0")
EPS=1e-12

PREINTENT_PROJECTION_SCHEMA = "se-exact-branch-preintent-physical-world-body-v1"
PREINTENT_ENTITY_ARRAY_FIELDS = (
    "entity_id", "alive", "x", "y", "vx", "vy", "energy", "integrity",
    "oxygenation", "tissue_condition", "structure_condition", "metabolic_fatigue",
    "mobilization_messenger", "maintenance_messenger", "messenger_precursor",
    "physiology_sensor_multiplier", "material", "information_store", "fertility",
    "age", "generation", "lineage_id", "primary_subject_id", "lineage_subject_id",
    "genotype", "working_memory_capacity", "knowledge_capacity_bytes",
    "relation_capacity", "knowledge_attention_capacity", "harvested_energy_total",
    "shared_energy_received_total", "recent_contest_pressure",
)
PREINTENT_OPTIONAL_ENTITY_ARRAY_FIELDS = ("resource_store",)
PREINTENT_ENTITY_SCALAR_FIELDS = ("next_entity_id", "free_slots", "free_slot_version")
PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS = ("memory", "working_memory_q", "working_memory_previous_observation_q")
PREINTENT_SPATIAL_FIELDS = ("grid_x", "grid_y", "width", "height", "periodic", "sorted_entity_indices", "cell_starts", "cell_sizes", "entity_cells")
PREINTENT_SOCIAL_ARRAY_FIELDS = (
    "target", "effective_capacity", "trust", "familiarity", "last_interaction",
    "last_decay_tick", "interest_given", "interest_received", "interest_window_start",
    "interest_knowledge_value", "interest_knowledge_evidence",
    "interest_knowledge_window_start", "group_id", "group_age", "group_dir_x", "group_dir_y",
)
PREINTENT_SOCIAL_SCALAR_FIELDS = ("group_labels_dirty", "last_group_update_tick", "next_group_decay_due_tick", "last_group_update_reason", "last_group_dirty_reason")
PREINTENT_TOP_LEVEL_OWNERS = ("tick", "entities", "environment", "information", "signal_scheduler", "spatial", "social", "subjects")

STRUCTURE_CANDIDATE_SEEDS={"P1":tuple(range(364101,364125)),"P2":tuple(range(364125,364149))}
BRANCH_SCHEDULE_SEEDS={("P1","A"):364501,("P1","B"):364502,("P2","A"):364503,("P2","B"):364504}
BLOCKS=(
 {"id":"P1A1","panel":"P1","cohort":"A","world_seed":364201,"assignment_seed":364301,"replacement_seed":364401},
 {"id":"P1A2","panel":"P1","cohort":"A","world_seed":364202,"assignment_seed":364302,"replacement_seed":364402},
 {"id":"P1B1","panel":"P1","cohort":"B","world_seed":364203,"assignment_seed":364303,"replacement_seed":364403},
 {"id":"P1B2","panel":"P1","cohort":"B","world_seed":364204,"assignment_seed":364304,"replacement_seed":364404},
 {"id":"P2A1","panel":"P2","cohort":"A","world_seed":364205,"assignment_seed":364305,"replacement_seed":364405},
 {"id":"P2A2","panel":"P2","cohort":"A","world_seed":364206,"assignment_seed":364306,"replacement_seed":364406},
 {"id":"P2B1","panel":"P2","cohort":"B","world_seed":364207,"assignment_seed":364307,"replacement_seed":364407},
 {"id":"P2B2","panel":"P2","cohort":"B","world_seed":364208,"assignment_seed":364308,"replacement_seed":364408},
)

STATIC_PATH=PROJECT/'studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/contract.py'
_spec=importlib.util.spec_from_file_location('sampled_policy_causal_affordance_v2_owner',STATIC_PATH)
if _spec is None or _spec.loader is None: raise RuntimeError('could not load static sampled-policy causal affordance v2 owner')
STATIC=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(STATIC)


def canonical_sha256(value: Any)->str:
 return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def file_sha256(path: Path)->str:
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()

def structure_pairs()->list[tuple[int,int]]: return [(i,i+1) for i in range(0,INITIAL_ENTITIES,2)]

def h1_arms(panel:str,cohort:str)->list[tuple[str,str]]:
 blocks=[b for b in BLOCKS if b['panel']==panel and b['cohort']==cohort]
 if len(blocks)!=2: raise ValueError('expected exactly two blocks per panel/cohort')
 return [(b['id'],a) for b in blocks for a in ASSIGNMENTS]

def mediation_pair_schedule(panel:str,cohort:str)->dict[tuple[str,str],list[int]]:
 key=(panel,cohort)
 if key not in BRANCH_SCHEDULE_SEEDS: raise ValueError(key)
 arms=h1_arms(panel,cohort); pairs=np.random.default_rng(int(BRANCH_SCHEDULE_SEEDS[key])).permutation(len(structure_pairs())).astype(np.int32).tolist()
 return {arm:[int(x) for x in pairs[i*3:(i+1)*3]] for i,arm in enumerate(arms)}

def mediation_pair_ordinals_for_arm(block_id:str,assignment:str)->list[int]:
 block=block_by_id(block_id)
 return list(mediation_pair_schedule(block['panel'],block['cohort'])[(block_id,assignment)])

def designated_arm_for_pair(panel:str,cohort:str,pair_ordinal:int)->tuple[str,str]:
 matches=[arm for arm,pairs in mediation_pair_schedule(panel,cohort).items() if int(pair_ordinal) in pairs]
 if len(matches)!=1: raise RuntimeError('pair must map to exactly one designated H1 arm per cohort')
 return matches[0]
def block_by_id(block_id:str)->dict[str,Any]:
 for b in BLOCKS:
  if b['id']==block_id:return dict(b)
 raise ValueError(block_id)
def heredity_on(cell:str)->bool:
 if cell not in CELLS: raise ValueError(cell)
 return cell=='H1'
def sign(value:float)->int: return 1 if value>EPS else -1 if value < -EPS else 0
def D(a:int,b:int)->float:
 total=int(a)+int(b); return 0.0 if total<=0 else float((int(a)-int(b))/total)
def C(da:float,db:float)->float:return float((da+db)/2.0)
def I(da:float,db:float)->float:return float((da-db)/2.0)
def aligned_nonzero(effect:float,reference:float)->bool:return sign(effect)!=0 and sign(effect)==sign(reference)

def candidate_positive_descriptors(panel: str) -> tuple[list[dict[str, Any]], dict[str, int]]:
    if panel not in STRUCTURE_CANDIDATE_SEEDS:
        raise KeyError(panel)
    supply = STATIC.candidate_supply(tuple(STRUCTURE_CANDIDATE_SEEDS[panel]))
    counts = {seed: int(values["v2"]) for seed, values in supply["per_seed"].items()}
    return [dict(item) for item in supply["descriptors"]], counts


def selected_panel_descriptors(panel: str) -> tuple[list[dict[str, Any]], dict[str, int], int]:
    positives, counts = candidate_positive_descriptors(panel)
    if len(positives) < INITIAL_ENTITIES:
        raise RuntimeError("static-v2-positive candidate supply insufficient")
    selected = [dict(x) for x in positives[:INITIAL_ENTITIES]]
    if len({x["structural_sha256"] for x in selected}) != INITIAL_ENTITIES:
        raise RuntimeError("selected structure hashes not unique")
    return selected, counts, len(positives)


def materialize_panel_arrays(panel: str, descriptors: list[dict[str, Any]]) -> tuple[dict[str, np.ndarray], list[str]]:
    if len(descriptors) != INITIAL_ENTITIES:
        raise ValueError("descriptor count")
    cache: dict[int, Any] = {}
    selected: list[tuple[Any, int]] = []
    hashes: list[str] = []
    for item in descriptors:
        seed = int(item["candidate_seed"]); row = int(item["source_row"])
        if seed not in STRUCTURE_CANDIDATE_SEEDS[panel]:
            raise ValueError("seed outside panel")
        runtime = cache.setdefault(seed, STATIC._candidate_runtime(seed)); storage = runtime.storage
        if storage is None:
            raise RuntimeError("candidate storage missing")
        if STATIC.static_affordance_v2_record(storage, row)["static_sampled_policy_causal_learning_affordance"] is not True:
            raise ValueError("descriptor not static-v2-positive")
        digest = STATIC.V1.structural_hash(storage, row)
        if digest != item["structural_sha256"]:
            raise ValueError("descriptor hash drift")
        selected.append((storage, row)); hashes.append(digest)
    names = selected[0][0].structural_array_names()
    arrays = {name: np.stack([np.asarray(getattr(st, name)[row]).copy() for st, row in selected], axis=0) for name in names}
    return arrays, hashes

def panel_descriptor_sha(panel:str)->str:
 d,_,_=selected_panel_descriptors(panel); return canonical_sha256(d)

def assignment_indices(seed:int,assignment:str)->list[int]:
 if assignment not in ASSIGNMENTS: raise ValueError(assignment)
 p=np.random.default_rng(int(seed)).permutation(INITIAL_ENTITIES).astype(np.int32).tolist()
 if assignment=='A': return [int(x) for x in p]
 q=list(map(int,p)); pos={s:i for i,s in enumerate(q)}
 for a,b in structure_pairs():
  ia,ib=pos[a],pos[b]; q[ia],q[ib]=q[ib],q[ia]; pos[a],pos[b]=ib,ia
 return q

def reciprocal_ok(a: list[int], b: list[int]) -> bool:
    if sorted(a) != list(range(INITIAL_ENTITIES)) or sorted(b) != list(range(INITIAL_ENTITIES)):
        return False
    posa = {s: i for i, s in enumerate(a)}; posb = {s: i for i, s in enumerate(b)}
    return all(posb[x] == posa[y] and posb[y] == posa[x] for x, y in structure_pairs())
def replacement_index(*,child_entity_id:int,replacement_seed:int,parent_structure_index:int)->int:
 if not 0<=parent_structure_index<INITIAL_ENTITIES: raise ValueError('parent structure index')
 digest=hashlib.sha256(f"{int(replacement_seed)}:{int(child_entity_id)}".encode()).digest(); rank=int.from_bytes(digest[:8],'little')%(INITIAL_ENTITIES-1)
 return int(rank if rank<parent_structure_index else rank+1)

def owner_key(item: dict[str, Any]) -> str:
    return f"{int(item['entity_id'])}:{int(item['subject_id'])}"


def _intent_tuple(item: dict[str, Any]) -> tuple[Any, ...]:
    return (
        int(item["final_action"]), int(item["controller_kind"]), int(item["target_index"]), int(item["target_entity_id"]),
        int(item["direction_x"]), int(item["direction_y"]),
        tuple(item["argument_coordinates"] or ()), tuple(item["argument_values"] or ()),
    )


def intent_map(branch_record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in branch_record.get("canonical_intents", []):
        key = owner_key(item)
        if key in result:
            raise ValueError(f"duplicate canonical intent owner: {key}")
        result[key] = item
    return result


def owner_map(branch_record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in branch_record.get("owners", []):
        key = owner_key(item)
        if key in result:
            raise ValueError(f"duplicate branch owner: {key}")
        result[key] = item
    return result


def differing_intent_owners(a: dict[str, Any], b: dict[str, Any]) -> tuple[str, ...]:
    ma, mb = intent_map(a), intent_map(b)
    keys = sorted(set(ma) | set(mb))
    return tuple(k for k in keys if k not in ma or k not in mb or _intent_tuple(ma[k]) != _intent_tuple(mb[k]))


def _reproduction_state_diff(a: dict[str, Any], b: dict[str, Any]) -> bool:
    if bool(a["reproduction_eligible"]) != bool(b["reproduction_eligible"]):
        return True
    for field in ("pre_energy", "pre_fertility", "post_energy", "post_fertility"):
        av, bv = a.get(field), b.get(field)
        if av is None or bv is None:
            if av != bv:
                return True
        elif abs(float(av) - float(bv)) > EPS:
            return True
    if bool(a["reproduction_eligible"]) and bool(b["reproduction_eligible"]):
        if abs(float(a["reproduction_probability"]) - float(b["reproduction_probability"])) > EPS:
            return True
    return False


def assess_branch(branch: dict[str, Any]) -> dict[str, Any]:
    if branch.get("schema") != BRANCH_SCHEMA:
        raise ValueError("branch schema mismatch")
    base = {
        "pair_ordinal": int(branch["pair_ordinal"]),
        "structures": [int(x) for x in branch["structures"]],
        "structure_side": int(branch["structure_side"]),
        "side_orientation": int(branch["side_orientation"]),
    }
    raw_status = str(branch.get("raw_status"))
    if raw_status in {
        "CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY",
        "CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE",
        "CENSOR_NO_POST_ANCHOR_ENDPOINT_WINDOW",
    }:
        return {**base, "valid": True, "evaluable": False, "identified": False, "status": raw_status}
    if raw_status != "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN":
        raise ValueError("branch raw status mismatch")
    boundary = branch.get("boundary", {})
    treated = tuple(sorted(str(x) for x in boundary.get("treated_owner_keys", [])))
    if not treated or len(set(treated)) != len(treated):
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_EMPTY_OR_DUPLICATE_TREATMENT_OWNER_SET"}
    if int(boundary.get("treated_owner_count", -1)) != len(treated):
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_TREATMENT_OWNER_COUNT"}
    write_rows = list(boundary.get("write_rows", []))
    write_keys = tuple(sorted(str(x.get("owner_key")) for x in write_rows))
    if write_keys != treated:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_TREATMENT_WRITE_SET_MISMATCH"}
    if any(int(x.get("generation", -1)) < 1 or int(x.get("treatment_structure_index", -1)) != int(base["structure_side"]) or int(x.get("current_structure_index", -1)) != int(base["structure_side"]) for x in write_rows):
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_ANCHOR_SCOPE"}
    if boundary.get("neutral_clone_exact_before_intervention") is not True:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_BRANCH_CLONE_IDENTITY"}
    if boundary.get("neutral_intervention_scope_exact") is not True or boundary.get("neutral_masked_post_intervention_matches_source") is not True:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_INTERVENTION_SCOPE"}
    if boundary.get("future_learning_enabled_both_branches") is not True:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_FUTURE_LEARNING_DISABLED"}
    if int(boundary.get("owner_generation_requirement", -1)) != 1 or boundary.get("structure_identity_exact") is not True:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_ANCHOR_SCOPE"}
    records = list(branch.get("branch_records", []))
    if int(branch.get("anchor_tick", -1)) >= PANEL_TICKS and not records:
        return {**base, "valid": True, "evaluable": False, "identified": False, "status": "CENSOR_NO_POST_ANCHOR_ENDPOINT_WINDOW"}
    first_div: int | None = None
    div_owners: tuple[str, ...] = ()
    for rec in records:
        i = int(rec["record_index"])
        learned, neutral = rec["learned"], rec["neutral"]
        if first_div is None and learned["pre_world_body_sha256"] != neutral["pre_world_body_sha256"]:
            return {**base, "valid": False, "evaluable": True, "identified": False, "status": "INVALID_PREINTENT_WORLD_DIVERGENCE", "record": i}
        diff = differing_intent_owners(learned, neutral)
        if diff:
            first_div = i
            div_owners = diff
            break
    if first_div is None:
        return {**base, "valid": True, "evaluable": True, "identified": False, "status": "EVALUABLE_NO_CANONICAL_INTENT_DIVERGENCE", "treated_owner_keys": list(treated)}
    if not set(div_owners).issubset(set(treated)):
        return {**base, "valid": False, "evaluable": True, "identified": False, "status": "FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH", "first_divergence_record": first_div, "treated_owner_keys": list(treated), "first_divergent_owner_keys": list(div_owners)}
    witnesses = []
    for key in div_owners:
        m3 = None
        m4 = None
        b4_direction = 0
        aligned = True
        for rec in records:
            i = int(rec["record_index"])
            if i < first_div:
                continue
            la, na = owner_map(rec["learned"]), owner_map(rec["neutral"])
            if key not in la or key not in na:
                aligned = False
                break
            if m3 is None and _reproduction_state_diff(la[key], na[key]):
                m3 = i
            lacc, nacc = bool(la[key]["accepted_reproduction"]), bool(na[key]["accepted_reproduction"])
            if lacc != nacc:
                m4 = i
                b4_direction = 1 if lacc and not nacc else -1
                if m3 is None:
                    m3 = i
                break
        if aligned and m3 is not None and m4 is not None:
            oriented = int(base["side_orientation"]) * int(b4_direction)
            witnesses.append({"owner_key": key, "B2_record": first_div, "B3_record": m3, "B4_record": m4, "branch_B4_direction": b4_direction, "structure_oriented_M": oriented})
    identified = bool(witnesses)
    return {
        **base, "valid": True, "evaluable": True, "identified": identified,
        "status": IDENTIFIED_LABEL if identified else "EVALUABLE_NO_COMPLETE_B0_B4_BRIDGE",
        "first_divergence_record": first_div, "treated_owner_keys": list(treated), "first_divergent_owner_keys": list(div_owners), "witnesses": witnesses,
    }


def assess_block(reports:dict[tuple[str,str],dict[str,Any]],block_id:str)->dict[str,Any]:
 block=block_by_id(block_id); missing=[(a,c) for a in ASSIGNMENTS for c in CELLS if (a,c) not in reports]
 if missing: raise ValueError(f'missing arms {missing}')
 first=reports[('A','H1')]
 same_world=all(r.get('world_identity_sha256')==first.get('world_identity_sha256') and int(r.get('world_seed',-1))==int(block['world_seed']) for r in reports.values())
 same_panel=all(r.get('structure_panel_sha256')==first.get('structure_panel_sha256') and r.get('structure_panel_descriptor_sha256')==first.get('structure_panel_descriptor_sha256') for r in reports.values())
 assignment_ok=all(reports[(a,c)].get('treatment_structure_index_by_lineage')==reports[(a,'H1')].get('treatment_structure_index_by_lineage') for a in ASSIGNMENTS for c in CELLS) and all(bool(reports[(a,c)].get('reciprocal_assignment_integrity',False)) for a in ASSIGNMENTS for c in CELLS)
 common=all(int(r.get('ticks_recorded',-1))==PANEL_TICKS and bool(r.get('initial_static_policy_learning_affordance_all',False)) and bool(r.get('parent_child_identity_all',False)) and bool(r.get('newborn_acquired_delta_zero_all',False)) and bool(r.get('inherit_structure_on_birth',False)) and r.get('policy_decision_eligibility_schema')==POLICY_DECISION_ELIGIBILITY_SCHEMA and r.get('feedback_plasticity_eligibility_source_schema')==FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA and not bool(r.get('E6_binding_or_consumption_enabled',True)) and not bool(r.get('mutation_evolution_enabled',True)) and not bool(r.get('sampled_policy_credit_superiority_claimed',True)) and not bool(r.get('latent_ownership_mechanism_used',True)) and not bool(r.get('correlated_mutation_mechanism_used',True)) and not bool(r.get('observer_lineage_or_structure_feedback',True)) and not bool(r.get('designer_fitness_or_reward',True)) for r in reports.values())
 h1_exact=all(bool(reports[(a,'H1')].get('parent_copy_pre_replacement_all',False)) and int(reports[(a,'H1')].get('neutral_replacement_count',-1))==0 for a in ASSIGNMENTS)
 h0_neutral=all(bool(reports[(a,'H0')].get('parent_copy_pre_replacement_all',False)) and int(reports[(a,'H0')].get('neutral_replacement_count',-1))==int(reports[(a,'H0')].get('birth_count',-2)) and bool(reports[(a,'H0')].get('neutral_replacement_parent_identity_different_all',False)) and bool(reports[(a,'H0')].get('neutral_replacement_source_panel_all',False)) and bool(reports[(a,'H0')].get('neutral_replacement_static_positive_all',False)) and bool(reports[(a,'H0')].get('neutral_replacement_nonstructural_unchanged_all',False)) and bool(reports[(a,'H0')].get('neutral_replacement_before_next_activation_all',False)) for a in ASSIGNMENTS)
 integrity=bool(same_world and same_panel and assignment_ok and common and h1_exact and h0_neutral)
 pairs=[]
 for pi,(s1,s2) in enumerate(structure_pairs()):
  row={'pair_ordinal':pi,'structures':[s1,s2]}
  for cell in CELLS:
   ds=[]
   for assignment in ASSIGNMENTS:
    counts=reports[(assignment,cell)].get('descendant_parent_births_by_treatment_structure_index',{})
    ds.append(D(counts.get(str(s1),0),counts.get(str(s2),0)))
   row[f'D_{cell}']=ds; row[f'C_{cell}']=C(*ds); row[f'I_{cell}']=I(*ds)
  branches=[]
  for assignment in ASSIGNMENTS:
   expected=pi in mediation_pair_ordinals_for_arm(block_id,assignment)
   raw=[x for x in reports[(assignment,'H1')].get('mediation_branches',[]) if int(x.get('pair_ordinal',-1))==pi]
   if expected:
    by_side={int(x['structure_side']):x for x in raw}
    if set(by_side)!={s1,s2}: raise ValueError(f'missing designated mediation sides {block_id}/{assignment}/{pi}')
    for side in (s1,s2):
     assessed=assess_branch(by_side[side]); assessed['assignment']=assignment; assessed['block_id']=block_id; branches.append(assessed)
   elif raw:
    raise ValueError(f'unexpected mediation branch {block_id}/{assignment}/{pi}')
  row['mediation_branches']=branches; pairs.append(row)
 return {'block_id':block_id,'panel':block['panel'],'cohort':block['cohort'],'world_seed':block['world_seed'],'assignment_seed':block['assignment_seed'],'replacement_seed':block['replacement_seed'],'integrity_ok':integrity,'same_world':same_world,'same_structure_panel':same_panel,'assignment_ok':assignment_ok,'H1_exact_copy_valid':h1_exact,'H0_static_positive_neutral_replacement_valid':h0_neutral,'invalid_branch_count':sum(not bool(x['valid']) for p in pairs for x in p['mediation_branches']),'pair_results':pairs}

def assemble_panel(block_results:list[dict[str,Any]])->dict[str,Any]:
 by={x['block_id']:x for x in block_results}
 if set(by)!={x['id'] for x in BLOCKS}: raise ValueError('block set mismatch')
 invalid_blocks=sum(not bool(x['integrity_ok']) for x in block_results); invalid_branches=sum(int(x['invalid_branch_count']) for x in block_results); panels={}; identified_total=0; overall=invalid_blocks==0 and invalid_branches==0
 for panel in ('P1','P2'):
  blocks=[by[x['id']] for x in BLOCKS if x['panel']==panel]; integ=all(x['integrity_ok'] for x in blocks); pair_out=[]
  for pi,(s1,s2) in enumerate(structure_pairs()):
   cohorts={}
   for cohort in ('A','B'):
    bs=[x for x in blocks if x['cohort']==cohort]; h1=float(sum(x['pair_results'][pi]['C_H1'] for x in bs)/len(bs)); h0=float(sum(x['pair_results'][pi]['C_H0'] for x in bs)/len(bs)); dh=h1-h0
    branches=[br for x in bs for br in x['pair_results'][pi]['mediation_branches']]
    if len(branches)!=2: raise ValueError(f'pair must have exactly two designated side branches per cohort: {panel}/{cohort}/{pi}')
    valid=all(bool(br['valid']) for br in branches); identified=[br for br in branches if bool(br['identified'])]
    aligned=[{**w,'assignment':br['assignment'],'block_id':br['block_id'],'structure_side':br['structure_side']} for br in identified for w in br.get('witnesses',[]) if sign(float(w['structure_oriented_M']))==sign(h1) and sign(h1)!=0]
    cohorts[cohort]={'C_H1':h1,'C_H0':h0,'DeltaH':dh,'designated_arm':list(designated_arm_for_pair(panel,cohort,pi)),'branch_valid':valid,'branch_evaluable_count':sum(bool(br['evaluable']) for br in branches),'branch_identified_count':len(identified),'aligned_witnesses':aligned,'mediation_aligned':bool(valid and aligned)}
   primary=sign(cohorts['A']['C_H1'])!=0 and sign(cohorts['A']['C_H1'])==sign(cohorts['B']['C_H1']); hdep=all(aligned_nonzero(cohorts[c]['DeltaH'],cohorts[c]['C_H1']) for c in ('A','B')); med=all(cohorts[c]['mediation_aligned'] for c in ('A','B')); branch_valid=all(cohorts[c]['branch_valid'] for c in ('A','B')); identified=bool(integ and branch_valid and primary and hdep and med); identified_total+=int(identified)
   pair_out.append({'pair_ordinal':pi,'structures':[s1,s2],'cohorts':cohorts,'primary_C_H1_recurrence':primary,'identity_heredity_contribution':hdep,'balanced_designated_arm_colocalization':med,'identified':identified,'status':IDENTIFIED_LABEL if identified else 'NOT_IDENTIFIED'})
  supported=bool(integ and invalid_branches==0 and any(x['identified'] for x in pair_out)); overall=bool(overall and supported); panels[panel]={'integrity_ok':integ,'supported':supported,'identified_pair_count':sum(bool(x['identified']) for x in pair_out),'pairs':pair_out}
 status='INVALID_FAIL_CLOSED' if invalid_blocks or invalid_branches else (SUCCESS_LABEL if overall else 'NOT_QUALIFIED_OR_INCONCLUSIVE')
 result={'schema':PANEL_SCHEMA,'study_id':STUDY_ID,'status':status,'repeatable_across_fresh_structure_panels':overall,'selection_qualification':bool(overall),'selection_qualification_scope':'SAMPLED_POLICY_CONFIGURATION_DEVELOPMENT_GRADE_ONLY' if overall else 'NONE','baseline_promotion':False,'sampled_policy_credit_superiority_claimed':False,'identified_pair_count':identified_total,'invalid_block_count':invalid_blocks,'invalid_branch_count':invalid_branches,'structure_panels':panels,'world_block_independent_unit':True,'within_world_pairs_clustered':True,'all_predeclared_blocks_used':True,'mediation_opportunity_primary_censor':False,'historical_effect_threshold_applied':False,'static_affordance_positive_fitness_sign_assumed':False,'selection_feedback_to_subject':False,'designer_fitness_or_reward':False,'correlated_mutation_mechanism_admitted':False,'de_novo_enrichment_qualification':False,'catalytic_qualification':False}
 result['panel_report_sha256']=canonical_sha256(result); return result


def target_source_paths()->tuple[str,...]:
 base='studies/d1z_subject_vm_sampled_policy_selection_integrated_v6'
 parent='studies/d1z_subject_vm_sampled_policy_selection_integrated_v2'
 repaired_v5='studies/d1z_subject_vm_sampled_policy_selection_integrated_v5'
 v3='studies/d1z_subject_vm_sampled_policy_selection_integrated_v3'
 trace='studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3'
 return (
  'docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md','docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md',
  'docs/迭代/v0.308_Selection_estimand随机化context可识别性source-first审查.md','docs/迭代/v0.331_exact_first_write_branch_v5_Learning_to_fitness资格结果.md','docs/迭代/v0.356_sampled_policy_repeatable_B0_to_B4_source-first审查.md','docs/迭代/v0.357_fresh_sampled_policy_balanced_all_pair_B2_B4资格预注册.md','docs/迭代/v0.360_fresh_sampled_policy_integrated_B2_B4_v2资格预注册.md','docs/迭代/v0.361_sampled_policy_integrated_B2_B4_v2_cross_owner_first_intent_fail_closed.md','docs/迭代/v0.362_cross_owner_first_intent_policy_phase_source-first审查.md','docs/迭代/v0.369_full_fd_bounded_action_trace_v3结果与下一步.md','docs/results/SUBJECT_NN_SAMPLED_POLICY_BOUNDED_ACTION_TRACE_V3.md','docs/迭代/v0.370_fresh_integrated_Selection_return_after_Action_owner_localization_source-first审查.md','docs/迭代/v0.371_fresh_integrated_B2_B4_v3_compact_policy_sidecar预注册.md','docs/迭代/v0.372_fresh_integrated_B2_B4_v3_repeated_cross_owner_fail_closed.md','docs/迭代/v0.373_repeated_cross_owner_candidate_residual_clone_parity_source-first审查.md','docs/迭代/v0.374_candidate_residual_clone_checkpoint_parity修复.md','docs/迭代/v0.375_repaired_clone_boundary_future_causal_transient_source-first审查.md','docs/迭代/v0.376_legacy_emission_carrier_clone_checkpoint_parity修复.md','docs/迭代/v0.377_repaired_clone_boundary_fresh_integrated_selection_source-first审查.md','docs/迭代/v0.378_fresh_integrated_B2_B4_v4_repaired_clone_preflight预注册.md',
  'docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_LEARNING_FITNESS_V5_QUALIFIED.md','docs/results/SUBJECT_NN_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_SUPPORTED.md','docs/results/SUBJECT_NN_CAPABILITY_QUALIFIED_SELECTION_LEVERAGE_SUPPORTED.md',
  'studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/contract.py','studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/contract.py','studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/run_probe.py','studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/target.json',
  f'{parent}/contract.py',f'{parent}/run_probe.py',f'{parent}/run_panel.py',f'{parent}/independent_assessment.py',f'{parent}/target.json',f'{parent}/test_contract.py',
  f'{v3}/contract.py',f'{v3}/run_probe.py',f'{v3}/run_panel.py',f'{v3}/independent_assessment.py',f'{v3}/target.json',f'{v3}/test_contract.py',
  f'{trace}/contract.py',f'{trace}/run_probe.py',f'{trace}/target.json',
  'docs/迭代/v0.381_static_sampled_policy_causal_affordance_v2资格预注册.md','docs/迭代/v0.382_static_sampled_policy_causal_affordance_v2资格结果与下一步.md','docs/迭代/v0.384_v2_capability_sampled_policy_B0_colocalization资格结果.md','docs/迭代/v0.390_fresh355_all_anchor_policy_margin结果与动态policy_gain下一步.md','docs/迭代/v0.393_fresh360_compact_write_locus_policy_gain结果与transfer_path下一步.md','docs/迭代/v0.394_learned_locus_to_valid_action_transfer_path_source-first审查.md','docs/迭代/v0.395_fresh_v2_capability_integrated_B2_B4_selection_v5预注册.md','docs/迭代/v0.396_fresh_v2_integrated_selection_v5执行中止与report_provenance调用缺口.md','docs/迭代/v0.397_integrated_v5_report_provenance_symbol_closure_zero_sim修复.md','docs/迭代/v0.398_fresh_replacement_v2_capability_integrated_B2_B4_selection_v6预注册.md',
  'studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/contract.py','studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/target.json','studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v3/target.json',
  'studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/contract.py','studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/run_probe.py','studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/run_panel.py','studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/independent_assessment.py','studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/target.json','studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/test_contract.py',
  f'{repaired_v5}/README.md',f'{repaired_v5}/contract.py',f'{repaired_v5}/run_probe.py',f'{repaired_v5}/run_panel.py',f'{repaired_v5}/independent_assessment.py',f'{repaired_v5}/study.json',f'{repaired_v5}/test_contract.py',f'{repaired_v5}/target.json',
  f'{base}/README.md',f'{base}/LOCAL_RUN_COMMANDS.md',f'{base}/contract.py',f'{base}/fresh_seed_audit.json',f'{base}/run_probe.py',f'{base}/run_panel.py',f'{base}/independent_assessment.py',f'{base}/study.json',f'{base}/test_contract.py',
  'tests/test_subject_vm_action_candidate_r3.py','tests/test_subject_vm_e5_consumption_gate.py',
  'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py','configs/mvp_small.json','src/se/policy.py','src/se/random_api.py','src/se/runtime/reproduction.py','src/se/runtime/sim.py','src/se/runtime/checkpointing.py','src/se/runtime/subject_vm_activation.py','src/se/subject_vm/runtime.py','src/se/subject_vm/activation.py','src/se/subject_vm/feedback_plasticity.py','src/se/subject_vm/storage.py','src/se/subject_vm/lifecycle.py',
 )

def build_target(*,project:Path=PROJECT)->dict[str,Any]:
 audit=json.loads((project/'studies/d1z_subject_vm_sampled_policy_selection_integrated_v6/fresh_seed_audit.json').read_text())
 if audit.get('status')!='PASS' or audit.get('all_candidate_seeds_unused') is not True or audit.get('collisions')!=[]: raise ValueError('fresh audit')
 panels={}
 for panel in ('P1','P2'):
  selected,counts,total=selected_panel_descriptors(panel); arrays,hashes=materialize_panel_arrays(panel,selected)
  panels[panel]={'candidate_seeds':list(STRUCTURE_CANDIDATE_SEEDS[panel]),'candidate_positive_count':total,'candidate_positive_count_by_seed':counts,'selected_descriptors':selected,'selected_panel_sha256':canonical_sha256(selected),'selected_structure_hashes':hashes,'selected_count':len(selected),'all_static_positive':True,'arrays_materialized_for_verification_only':list(arrays)}
 schedules={f'{p}_{c}':{'seed':BRANCH_SCHEDULE_SEEDS[(p,c)],'arms':{f'{b}/{a}':pairs for (b,a),pairs in mediation_pair_schedule(p,c).items()}} for p in ('P1','P2') for c in ('A','B')}
 unsigned={
  'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION',
  'parent_experiment_id':'REPAIR_INTEGRATED_V5_REPORT_PROVENANCE_SYMBOL_CLOSURE_ZERO_SIM',
  'runtime_baseline_version':'0.265.0',
  'question':'After zero-Simulation repair of the V5 report-finalization provenance closure, does the same integrated Selection contract identify recurrent exact-heredity-dependent same-owner B0-to-B4 mediation on an entirely fresh v2-positive replacement family?',
  'frozen_boundaries':{'v0384_v2_repeatable_B0_colocalization':'SUPPORTED','historical_152xxx_reused':False,'historical_318xxx_reused':False,'historical_320xxx_reused':False,'candidate_residual_clone_parity_repair':'FULL_VALIDATED_V25','legacy_e5_clone_parity_repair':'FULL_VALIDATED_V26','v0369_action_owner_localization':'5/5 treated-owner first among Action crossings','same_owner_B2_preserved':True,'sampled_action_replaces_B2':False,'static_affordance_positive_fitness_sign_assumed':False,'sampled_policy_existing_owner_only':True,'correlated_mutation_mechanism_admitted':False,'latent_ownership_mechanism_admitted':False,'de_novo_enrichment_admitted':False,'v0397_report_provenance_symbol_closure':'ZERO_SIM_REPAIRED','historical_362xxx_reused':False},
  'structure_panels':panels,'structure_supply_contract':{'classifier':STATIC_AFFORDANCE_SCHEMA,'historical_classifier':'static-policy-learning-affordance-v1','selection_rule':'ascending candidate seed then source row; take first 24 v2-positive unique structures','dynamic_gain_threshold':None,'world_or_fitness_outcome_used':False},'blocks':[dict(x) for x in BLOCKS],'balanced_mediation_schedules':schedules,
  'primary_contract':{'pairs':[list(x) for x in structure_pairs()],'assignments':list(ASSIGNMENTS),'cells':list(CELLS),'ticks':PANEL_TICKS,'H0_replacement_donor_from_same_static_positive_panel':True,'H0_replacement_excludes_parent_structure_identity':True,'all_predeclared_blocks_in_ITT':True,'pair_primary_recurrence':'A/B cohort C_H1 both nonzero same sign','pair_identity_heredity_contribution':'A/B cohort DeltaH nonzero and aligned with C_H1'},
  'credit_source_contract':{'policy_decision_schema':POLICY_DECISION_ELIGIBILITY_SCHEMA,'feedback_plasticity_eligibility_source_schema':FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA,'ordinary_feedback_plasticity_modulation_unchanged':True,'E6_binding_consumption_enabled':False,'shared_runtime_change':False,'new_mechanism':False},
  'mediation_contract':{'all_pair_ordinals_prospectively_covered':list(range(12)),'designated_H1_arms_per_pair_per_cohort':1,'pairs_per_H1_arm':3,'both_structure_sides_monitored':True,'side_tasks_total':96,'pair_schedule_outcome_independent':True,'no_reassignment_after_no_opportunity':True,'generation_requirement':1,'anchor':'owner-lifetime first persistent learned-array write','quantized_nonpersistent_is_not_write':True,'predeath_capture':True,'no_survivor_skip':True,'trusted_clone_exact':True,'scoped_neutralization':True,'future_learning_enabled_both_branches':True,'preintent_projection_schema':PREINTENT_PROJECTION_SCHEMA,'B2':'first canonical-intent divergence belongs to treated owner set','B2_B4_same_owner':True,'B4_within_T':True,'structure_oriented_M_must_align_with_C_H1':True},
  'compact_policy_sidecar_contract':{'study_local_observation_only':True,'persistent_categorical_trace_writer_enabled':False,'stateless_rng_recomputation':True,'policy_random_phase':50,'policy_random_stream':'POLICY_ACTION','draw_index':0,'stable_entity_ids_used':True,'recomputed_action_must_equal_runtime_action':True,'recomputed_action_mismatch_status':'INVALID_OBSERVER_RECOMPUTED_ACTION_MISMATCH','earliest_policy_difference_recorded':True,'B2_candidate_policy_snapshot_recorded':True,'sidecar_changes_selection_support_definition':False,'sidecar_inconsistency_fails_before_scientific_assessment':True},
  'integrated_gate':{'primary_ACF_recurrence':True,'identity_heredity_contribution':True,'A_B_designated_arm_mediation_recurrence':True,'panel_support':'at least one pair passes all three layers','overall_support':'both independent panels supported','selection_qualification_if_supported':'SAMPLED_POLICY_CONFIGURATION_DEVELOPMENT_GRADE_ONLY_BASELINE_PROMOTION_SEPARATE'},
  'lifecycle_contract':{'initial_entities':INITIAL_ENTITIES,'max_entities':MAX_ENTITIES,'thought_event_capacity':THOUGHT_EVENT_CAPACITY,'thought_event_retention_ticks':THOUGHT_EVENT_RETENTION_TICKS,'ordinary_learning_enabled_both_cells':True,'exact_structural_inheritance_H1':True,'newborn_acquired_delta_reset':True,'mutation_evolution_enabled':False},
  'lineage_regressions':{'v6_integrated_science_ast_exact_to_repaired_v5':True,'report_provenance_symbol_closure_repaired':True,'same_owner_assess_branch_ast_exact':True,'block_panel_estimator_ast_exact':True,'runner_32_arm_semantics_ast_exact':True,'shared_runtime_change':False},
  'execution_contract':{'arm_process_isolation':True,'arm_count':32,'max_workers_allowed':[0,16],'formal_max_workers':16,'worker_count_scientific_identity':False,'single_use_result_root':True,'first_child_failure_terminates_active_children':True,'runner_scientific_assessment':False,'independent_raw_only_assessment':True,'single_use_assessment':True,'mechanical_completeness_before_assessment':{'final_arms':32,'observation_reports':32,'arm_manifests':32,'partials':0}},
  'operational_transport_contract':{'launcher':'setsid -f bash -lc','outer_stdin':'/dev/null','outer_stdout_redirect_required':True,'outer_stderr_redirect_required':True,'independent_short_polling_only':True,'session_observe_for_controller_forbidden':True,'transport_scientific_identity':False},
  'artifact_contract':{'result_subdir':RESULT_SUBDIR,'result_root_policy':'project-external','partial_prefix':'_partial_','panel_report':'panel_report.json','artifact_manifest':'artifact_manifest.json','persistent_categorical_jsonl_per_branch':False},
  'fresh_seed_audit':audit,
  'mechanical_preflight':{'preregistration_simulation_runs':0,'synthetic_and_static_tests_passed':42,'parent_repaired_v5_regression_tests_passed':42,'repaired_clone_exact_continuation_regression_tests_passed':4,'runtime_schema':'se-subject-vm-runtime-v26','full_checkpoint_owns_subject_vm_snapshot':True,'candidate_residual_fields_in_semantic_surface':True,'legacy_e5_fields_in_semantic_surface':True,'integrated_E6_binding_consumption_enabled':False,'shared_runtime_change':False,'protocol_exact_to_repaired_v5_science':True,'run_arm_global_symbol_closure_regression':True,'report_provenance_v2_smoke':True,'compact_policy_sidecar_only_observer':True,'full_fd_detached_controller_required':True},
  'source_identity':[{'path':p,'sha256':file_sha256(project/p)} for p in target_source_paths()],
  'claim_boundary':'Fresh v2-positive sampled-policy balanced all-pair exact B2-B4 mediation only. The compact policy sidecar is observation-only and cannot create Selection support. Support is configuration-specific development-grade integrated Selection evidence; it does not establish sampled-policy generic superiority, automatic baseline promotion, learned-state inheritance, latent ownership necessity, correlated mutation, de-novo enrichment or catalytic qualification.'
 }
 return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}

def verify_target(*,project:Path,target:Path)->dict[str,Any]:
 d=json.loads(target.read_text()); can=d.get('canonical_sha256'); unsigned={k:v for k,v in d.items() if k!='canonical_sha256'}
 if d.get('schema')!=TARGET_SCHEMA or d.get('study_id')!=STUDY_ID or canonical_sha256(unsigned)!=can: raise ValueError('target identity')
 if d.get('execution_contract',{}).get('arm_count')!=32 or d.get('execution_contract',{}).get('max_workers_allowed')!=[0,16]: raise ValueError('execution drift')
 if d.get('mechanical_preflight',{}).get('preregistration_simulation_runs')!=0: raise ValueError('simulation preflight')
 if d.get('mechanical_preflight',{}).get('runtime_schema')!='se-subject-vm-runtime-v26' or d.get('mechanical_preflight',{}).get('repaired_clone_exact_continuation_regression_tests_passed')!=4: raise ValueError('repaired clone preflight drift')
 if d.get('compact_policy_sidecar_contract',{}).get('persistent_categorical_trace_writer_enabled') is not False or d.get('compact_policy_sidecar_contract',{}).get('recomputed_action_must_equal_runtime_action') is not True: raise ValueError('sidecar contract drift')
 for e in d.get('source_identity',[]):
  p=project/e['path']
  if not p.is_file() or file_sha256(p)!=e['sha256']: raise ValueError(f"source drift {e['path']}")
 return {'target_sha256':can,'source_identity_count':len(d['source_identity']),'arm_count':32,'panel_sha256':{p:d['structure_panels'][p]['selected_panel_sha256'] for p in ('P1','P2')}}
