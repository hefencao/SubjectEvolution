from __future__ import annotations
import argparse, collections, hashlib, json
from pathlib import Path
from typing import Any

PROJECT=Path(__file__).resolve().parents[2]
TRANSPORT=PROJECT/'studies/heredity_spatial_transport_funnel_v1/result_summary.json'
CAPACITY=PROJECT/'studies/heredity_reproduction_capacity_semantics_review_v1/review.json'
PARENT=PROJECT/'studies/heredity_pairing_contrast_access_semantics_review_v1/review.json'
RAW409=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1')
NS='local-reciprocal-joint-birth-v1'
EXPECTED={
 'transport_file':'e486f753d407f9dead3dacf4ca2257ccfadc31c8d1b684c36f2a78c7fb4602d8',
 'transport_canonical':'e30d974c9bfebca91704b0118c466ffa77342862bbcd5e9bdea745126bd6b7a6',
 'capacity_file':'ad81e6994c47770760d3fcfa72baeac0a03cebdb133cd295daf8dd6c2f1e8525',
 'capacity_canonical':'8cca8c4f6b21fce999fc7498a547312d479a35534cd7d1e6ee26146ea7fe34aa',
 'parent_file':'d25731e04872fea37cfd511636ba634f30510f403cd311644d75fbe3923777d3',
 'parent_canonical':'ecc7eb3f4de06ada09117732d49c9ce08c9b6d5f80523ebcfa00929e14142a78',
}
CLASS='EXISTING_PAID_EVOLVABLE_SPATIAL_TRANSPORT_PRESENT_NEW_DISPERSAL_NOT_ADMITTED_CONTRAST_JOINT_EXPOSURE_ESTIMAND_REVIEW_NEXT'
NEXT='REVIEW_JOINT_REPRODUCTION_CONTRAST_EVENT_EXPOSURE_ESTIMAND_IDENTIFIABILITY_SOURCE_FIRST'

def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def edge_hash(seed:int,tick:int,a:int,b:int)->str:
 lo,hi=sorted((int(a),int(b))); return hashlib.sha256(f'{NS}:{seed}:{tick}:{lo}:{hi}'.encode()).hexdigest()

def verify()->tuple[dict[str,Any],dict[str,Any],dict[str,Any]]:
 for key,p in [('transport_file',TRANSPORT),('capacity_file',CAPACITY),('parent_file',PARENT)]:
  if sha(p)!=EXPECTED[key]: raise ValueError(f'frozen identity drift: {key}')
 tr=json.loads(TRANSPORT.read_text()); cap=json.loads(CAPACITY.read_text()); par=json.loads(PARENT.read_text())
 if tr['summary_sha256']!=EXPECTED['transport_canonical']:raise ValueError('transport canonical drift')
 if cap['review_canonical_sha256']!=EXPECTED['capacity_canonical']:raise ValueError('capacity canonical drift')
 if par['review_canonical_sha256']!=EXPECTED['parent_canonical']:raise ValueError('parent canonical drift')
 return tr,cap,par

def assert_sources()->None:
 state=(PROJECT/'src/se/runtime/state.py').read_text(); sim=(PROJECT/'src/se/runtime/sim.py').read_text(); policy=(PROJECT/'src/se/policy.py').read_text(); trans=(PROJECT/'src/se/runtime/reproduction_transaction.py').read_text()
 tokens=[
  (state,'self.x[slots] = self.x[parents] + normal(ctx, ids, 0.0, 0.35, 0)'),
  (state,'self.y[slots] = self.y[parents] + normal(ctx, ids, 0.0, 0.35, 2)'),
  (sim,'movable_actions = np.isin(intents.action, [Action.MOVE_RESOURCE, Action.MOVE_SOCIAL, Action.FLEE])'),
  (sim,'0.35 + 0.10 * np.clip(ent.genotype[movers, 5], -1.0, 1.0)'),
  (sim,'movement_cost_with_power('),
  (policy,'# When gradients vanish, exploration supplies a direction.'),
  (trans,'pairs = _local_pair_ids('),
  (trans,'accepted_events = events[:free_slots]'),
 ]
 for text,token in tokens:
  if token not in text:raise ValueError(f'source contract drift: {token}')

def reconstruct_409_current_joint()->dict[str,Any]:
 totals=collections.Counter(); first_events=[]
 for path in sorted(RAW409.glob('seed_*/seed_result.json')):
  d=json.loads(path.read_text()); seed=int(d['seed']); by=collections.defaultdict(list)
  for x in d['both_final_intent_pair_details']:
   if all(bool(v) for v in x['candidate_flags']):by[int(x['tick'])].append(x)
  first=None
  for tick in sorted(by):
   edges=by[tick]; counts={int(e['candidate_count']) for e in edges}; slots={int(e['free_slot_count']) for e in edges}
   if len(counts)!=1 or len(slots)!=1:raise ValueError('409 tick cardinality drift')
   candidate_count=next(iter(counts)); free=next(iter(slots)); rank={}; meta={}; hashed=[]
   for e in edges:
    a,b=map(int,e['endpoint_entity_ids']); ra,rb=map(int,e['production_capacity_ranks_zero_based']); rank[a]=ra;rank[b]=rb
    key=tuple(sorted((a,b)));meta[key]=e;hashed.append((edge_hash(seed,tick,a,b),*key))
   used=set();matches=[]
   for _,a,b in sorted(hashed):
    if a in used or b in used:continue
    used.update((a,b));matches.append((a,b))
   totals['candidate_edge_ticks']+=1;totals['candidate_local_edges']+=len(edges);totals['joint_matches_before_capacity']+=len(matches)
   totals['cross_structural_joint_matches_before_capacity']+=sum((not bool(meta[tuple(sorted(m))]['same_legacy_lineage_descriptive'])) and int(meta[tuple(sorted(m))]['subject_vm_structural_differing_element_count'])>0 for m in matches)
   paired_ranks=set();pair_at={}
   for a,b in matches:
    ra,rb=rank[a],rank[b];paired_ranks.update((ra,rb));pair_at[min(ra,rb)]=(a,b)
   events=[]
   for r in range(candidate_count):
    if r in pair_at:events.append((r,'pair',pair_at[r]))
    elif r in paired_ranks:continue
    else:events.append((r,'singleton',None))
   accepted=events[:free];totals['accepted_events_on_untreated_snapshots']+=len(accepted)
   for er,kind,val in accepted:
    if kind!='pair':continue
    totals['accepted_joint_events_on_untreated_snapshots']+=1;e=meta[tuple(sorted(val))];cross=not bool(e['same_legacy_lineage_descriptive']);sd=int(e['subject_vm_structural_differing_element_count'])
    totals['accepted_cross_structural_joint_events_on_untreated_snapshots']+=int(cross and sd>0)
    if first is None:
     first={'seed':seed,'tick':tick,'event_rank':er,'free_slot_count':free,'candidate_count':candidate_count,'cross_lineage_descriptive':cross,'subject_vm_structural_difference':sd,'body_differing_locus_count':int(e['body_differing_locus_count'])}
   if first is not None:break
  if first is not None:first_events.append(first)
 # The totals above intentionally stop after each source's first accepted joint event;
 # this is the only point that remains on the untreated pre-divergence trajectory.
 return {
  'source_count_with_first_accepted_joint_event':len(first_events),
  'first_accepted_joint_cross_structural_source_count':sum(bool(e['cross_lineage_descriptive']) and int(e['subject_vm_structural_difference'])>0 for e in first_events),
  'first_accepted_joint_same_lineage_source_count':sum(not bool(e['cross_lineage_descriptive']) for e in first_events),
  'pre_first_divergence_candidate_edge_ticks':int(totals['candidate_edge_ticks']),
  'pre_first_divergence_candidate_local_edges':int(totals['candidate_local_edges']),
  'pre_first_divergence_joint_matches_before_capacity':int(totals['joint_matches_before_capacity']),
  'pre_first_divergence_cross_structural_joint_matches_before_capacity':int(totals['cross_structural_joint_matches_before_capacity']),
  'pre_first_divergence_accepted_events':int(totals['accepted_events_on_untreated_snapshots']),
  'pre_first_divergence_accepted_joint_events':int(totals['accepted_joint_events_on_untreated_snapshots']),
  'pre_first_divergence_accepted_cross_structural_joint_events':int(totals['accepted_cross_structural_joint_events_on_untreated_snapshots']),
  'first_event_rows':first_events,
  'boundary':'Mechanical replay applies the current stateless joint matcher only to frozen 409 untreated candidate snapshots and stops each source at its first accepted joint event. It is not a scientific counterfactual after that divergence point.'
 }

def build_review()->dict[str,Any]:
 tr,cap,par=verify();assert_sources();replay=reconstruct_409_current_joint()
 unsigned={
  'schema':'subjectevolution-heredity-spatial-mixing-mechanism-admission-review-v1','evidence_class':'SOURCE_FIRST_MECHANISM_ADMISSION_REVIEW',
  'simulation_runs':0,'simulation_step_calls':0,'fresh_sources_executed':0,'result_root_writes':0,'formal_reassessment_performed':False,
  'frozen_identity':{'transport_summary_file_sha256':EXPECTED['transport_file'],'transport_summary_canonical_sha256':EXPECTED['transport_canonical'],'capacity_review_file_sha256':EXPECTED['capacity_file'],'capacity_review_canonical_sha256':EXPECTED['capacity_canonical'],'parent_review_file_sha256':EXPECTED['parent_file'],'parent_review_canonical_sha256':EXPECTED['parent_canonical']},
  'existing_physical_mixing_evidence':{
   'realized_existing_entity_movement_count':int(tr['realized_existing_entity_movement_count']),
   'movement_cell_transition_count':int(tr['movement_cell_transition_count']),
   'cross_lineage_radius1_contact_pair_ticks_descriptive':int(tr['radius1_living_cross_lineage_count_descriptive']),
   'birth_event_count':int(tr['birth_event_count']),
   'birth_cell_offset_median':float(tr['birth_cell_offset_chebyshev_distribution']['median']),
   'birth_cell_offset_max':int(tr['birth_cell_offset_chebyshev_distribution']['max']),
   'adult_movement_is_energy_costed':True,'adult_base_speed_has_inherited_morphology_component':True,'adult_movement_action_propensity_is_inherited_policy_and_subject_graph_modulatable':True,
   'inference':'A physical mixing owner is not absent: ordinary paid/evolvable adult movement produces many cell transitions and cross-branch local contacts. Fixed newborn jitter is patch-preserving but is not the only transport owner.'
  },
  'existing_contrast_coopportunity_evidence':{
   'cross_local_pair_count':int(cap['fresh_409_actor_level_fact']['cross_local_pair_count']),
   'cross_both_final_intent_pair_count':int(cap['fresh_409_actor_level_fact']['cross_both_final_intent_pair_count']),
   'cross_both_valid_capacity_candidate_pair_count':int(cap['fresh_409_actor_level_fact']['cross_both_valid_capacity_candidate_pair_count']),
   'cross_body_differing_locus_count_per_pair':int(cap['fresh_409_actor_level_fact']['cross_body_differing_locus_count_per_pair']),
   'cross_subject_vm_structural_differing_element_median':int(cap['fresh_409_actor_level_fact']['cross_subject_vm_structural_differing_element_median']),
  },
  'current_joint_matcher_historical_predivergence_replay':replay,
  'landmark_locality_parent_review':{
   'sources_without_radius1_structural_different_neighbor':int(par['frozen_landmark_locality_audit']['sources_without_radius1_structural_different_neighbor']),
   'nearest_structural_different_cell_distance_median':float(par['frozen_landmark_locality_audit']['nearest_structural_different_cell_distance_median']),
   'interpretation':'This is conditional on the actual first-effective joint landmark and therefore cannot replace the lifecycle transport funnel; it shows first arbitrary joint events are usually locally low-contrast, not that the world lacks a mixing owner.'
  },
  'option_review':{
   'increase_fixed_newborn_jitter':{'status':'REJECT_NOT_OWNER_MISSING','reason':'Birth placement is patch-preserving, but adult movement already provides paid physical transport and cross-branch contact. Increasing a fixed jitter after the result would add a designer mixing knob and alter all birth ecology.'},
   'add_new_generic_adult_dispersal_action_or_gene':{'status':'REJECT_PREMATURE_DUPLICATE_OWNER','reason':'Ordinary movement already has inherited action propensity, inherited speed, Subject Graph modulation, physical displacement and energy cost, with directly observed cross-branch contact.'},
   'retune_density_geometry_or_pairing_radius':{'status':'REJECT_RESULT_FIRST_ECOLOGY_OR_FREE_TRANSPORT'},
   'active_mate_search':{'status':'HOLD_DISTINCT_BEHAVIOR_OWNER','reason':'Could change temporal alignment, but adds perception/target retention/movement/time-energy/failure semantics and is not justified as a missing spatial-mixing owner.'},
   'mutual_targeted_reproduce':{'status':'HOLD_SECONDARY_CHOICE_OWNER','reason':'Generic entity-target transport exists, but using it does not solve identifiability of which naturally chosen events carry useful heritable contrast.'},
   'no_new_mixing_mechanism':{'status':'ADMIT_AS_CURRENT_DECISION','reason':'Existing paid/evolvable movement already transports branches locally and frozen 409 proves contrast-bearing same-tick reproduction candidates exist.'},
  },
  'decision':{
   'classification':CLASS,'new_spatial_mixing_mechanism_admitted':False,'offspring_dispersal_admitted':False,'adult_dispersal_admitted':False,'active_search_admitted':False,'runtime_change_authorized':False,'ecology_change_authorized':False,'new_scientific_execution_authorized':False,'selection_qualification':False,'V7_authorized':False,
   'primary_next_question':'How to identify and evaluate naturally occurring contrast-bearing joint reproduction exposure without conditioning treatment selection on hidden genotype/lineage or treating the first arbitrary joint pair as the whole mechanism.',
   'next_component':NEXT,
   'claim_boundary':'Existing movement/transport and contrast-bearing reproduction co-opportunity rule out a missing generic spatial-mixing owner as the current supported bottleneck. The remaining problem is exposure/estimand alignment for sparse naturally contrast-bearing joint events. This does not authorize a contrast-aware matcher, new dispersal, longer radius, active search, a new panel, Selection or V7.'
  }
 }
 return {**unsigned,'review_canonical_sha256':canonical(unsigned)}

def main()->None:
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();r=build_review();a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'classification':r['decision']['classification'],'next_component':r['decision']['next_component'],'review_canonical_sha256':r['review_canonical_sha256'],'file_sha256':sha(a.output),'simulation_step_calls':r['simulation_step_calls'],'first_cross_structural':r['current_joint_matcher_historical_predivergence_replay']['first_accepted_joint_cross_structural_source_count']},ensure_ascii=False))
if __name__=='__main__':main()
