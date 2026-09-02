from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any

PROJECT=Path(__file__).resolve().parents[2]
RAW=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_spatial_transport_funnel_v1')
RESULT=PROJECT/'studies/heredity_spatial_transport_funnel_v1/result_summary.json'
EXPECTED_RESULT_FILE='e486f753d407f9dead3dacf4ca2257ccfadc31c8d1b684c36f2a78c7fb4602d8'
EXPECTED_RESULT_CANON='e30d974c9bfebca91704b0118c466ffa77342862bbcd5e9bdea745126bd6b7a6'
EXPECTED_SOURCE={
 'src/se/policy.py':'42e73bb3dac8117e56158ef82534cd66e42c279c33137298413eeced0cd157c9',
 'src/se/execution.py':'048477e1b2c4fc886b2b8292b1087f939fe8324ae1471e94c79c4c4b69d64053',
 'src/se/runtime/reproduction_pairing.py':'39cba65a0be1998979b74062b765be8f89ee52695d77363c365e73f255f538b0',
 'src/se/runtime/sim.py':'acf3247a23cbf5eb3527de2e50174eaa5c5313ebb16f18cf15c848c0c66da5a7',
}

def sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(value:Any)->str: return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build_review()->dict[str,Any]:
    if sha(RESULT)!=EXPECTED_RESULT_FILE: raise RuntimeError('frozen 408 result-summary file drift')
    result=json.loads(RESULT.read_text())
    if result.get('summary_sha256')!=EXPECTED_RESULT_CANON: raise RuntimeError('frozen 408 result-summary canonical drift')
    source={p:sha(PROJECT/p) for p in EXPECTED_SOURCE}
    if source!=EXPECTED_SOURCE: raise RuntimeError('production source identity drift')
    progress_sha={}
    eligible=proposals=accepted=caprej=resrej=otherrej=births=deaths=0
    windows=0
    for seed in range(408101,408133):
        path=RAW/f'seed_{seed}'/'world/evolution_progress.jsonl'
        progress_sha[str(seed)]=sha(path)
        seen=[]
        for line in path.read_text().splitlines():
            row=json.loads(line)
            if int(row.get('tick',-1)) not in (500,1000): continue
            seen.append(int(row['tick'])); windows+=1
            eligible+=int(row['reproduction_eligible_carrier_ticks_window'])
            proposals+=int(row['reproduction_proposals_window'])
            accepted+=int(row['reproduction_accepted_window'])
            caprej+=int(row['reproduction_rejected_capacity_window'])
            resrej+=int(row['reproduction_rejected_resource_window'])
            otherrej+=int(row['reproduction_rejected_other_window'])
            births+=int(row['births_window']); deaths+=int(row['deaths_window'])
        if seen!=[500,1000]: raise RuntimeError(f'progress window coverage drift {seed}: {seen}')
    accepted_dist={0:0,1:0,2:0,3:0,4:0}
    cross_contact_by_accept={0:0,1:0,2:0,3:0,4:0}
    cross_contact_ticks_by_accept={0:0,1:0,2:0,3:0,4:0}
    accepted_edges_by_accept={0:0,1:0,2:0,3:0,4:0}
    seed_record_sha={}
    for seed in range(408101,408133):
        d=json.loads((RAW/f'seed_{seed}'/'seed_result.json').read_text())
        seed_record_sha[str(seed)]=d['record_sha256']
        if result['raw_record_sha256'][str(seed)]!=d['record_sha256']: raise RuntimeError('seed result identity drift')
        for row in d['funnel_tick_rows']:
            n=int(row['accepted_reproduction_actor_count'])
            accepted_dist[n]=accepted_dist.get(n,0)+1
            cc=int(row['radius1_living_cross_lineage_count_descriptive'])
            cross_contact_by_accept[n]=cross_contact_by_accept.get(n,0)+cc
            cross_contact_ticks_by_accept[n]=cross_contact_ticks_by_accept.get(n,0)+int(cc>0)
            accepted_edges_by_accept[n]=accepted_edges_by_accept.get(n,0)+int(row['local_accepted_reproducer_edge_count'])
    initial_free_slots=32*(64-24)
    unsigned={
      'schema':'subjectevolution-heredity-transport-funnel-result-review-v1',
      'simulation_runs':0,'simulation_step_calls':0,'fresh_sources_executed':0,'result_root_writes':0,
      'frozen_identity':{
        'result_summary_file_sha256':EXPECTED_RESULT_FILE,'result_summary_canonical_sha256':EXPECTED_RESULT_CANON,
        'assessment_canonical_sha256':result['assessment_canonical_sha256'],'execution_file_sha256':result['execution_file_sha256'],
        'raw_seed_record_sha256':seed_record_sha,'evolution_progress_file_sha256':progress_sha,
      },
      'source_audit':source,
      'production_order':{
        'policy_reproduce_mask':'energy >= reproduction_energy_requirement AND fertility >= 0.5 before categorical sampling',
        'resolver_revalidates_same_snapshot':True,
        'capacity_arbitration_rule':'stateless-random-v1 global priority by run_seed/tick/stable entity ID; no geometry/lineage/genotype-distance read',
        'capacity_acceptance':'accepted candidates = globally ordered valid REPRODUCE candidates[:free_slot_count]',
        'local_reciprocal_pairing_order':'after accepted BirthRequestPlan is frozen',
        'pairing_can_see_capacity_rejected_candidates':False,
        'pairing_reads_lineage_or_genotype':False,
      },
      'progress_window_coverage':{'source_count':32,'windows':windows,'ticks_per_source_covered':1000,'formal_ticks_per_source':1024,'coverage_fraction':1000/1024},
      'reproduction_acceptance_aggregate_1000tick_coverage':{
        'eligible_carrier_ticks':eligible,'reproduction_proposals':proposals,'accepted':accepted,
        'rejected_capacity':caprej,'rejected_resource':resrej,'rejected_other':otherrej,
        'proposal_rate_given_eligible':proposals/eligible,'proposal_acceptance_rate':accepted/proposals,
        'capacity_reject_fraction_of_proposals':caprej/proposals,'resource_reject_fraction_of_proposals':resrej/proposals,
        'initial_free_slots_across_sources':initial_free_slots,'deaths_window':deaths,'births_window':births,
        'initial_free_slots_plus_deaths':initial_free_slots+deaths,'accepted_equals_available_slots':accepted==initial_free_slots+deaths==births,
      },
      'full_1024tick_cooccurrence':{
        'accepted_actor_count_per_tick_distribution':{str(k):v for k,v in sorted(accepted_dist.items())},
        'ticks_total':sum(accepted_dist.values()),'ticks_with_at_least_two_accepted':sum(v for k,v in accepted_dist.items() if k>=2),
        'ticks_with_at_least_two_accepted_fraction':sum(v for k,v in accepted_dist.items() if k>=2)/sum(accepted_dist.values()),
        'cross_lineage_contact_pairticks_by_accepted_actor_count':{str(k):v for k,v in sorted(cross_contact_by_accept.items())},
        'ticks_with_cross_lineage_contact_by_accepted_actor_count':{str(k):v for k,v in sorted(cross_contact_ticks_by_accept.items())},
        'local_accepted_edges_by_accepted_actor_count':{str(k):v for k,v in sorted(accepted_edges_by_accept.items())},
        'ticks_with_cross_contact_and_at_least_two_accepted':sum(v for k,v in cross_contact_ticks_by_accept.items() if k>=2),
        'cross_lineage_accepted_edges':result['local_accepted_reproducer_cross_lineage_edge_count_descriptive'],
        'canonical_cross_lineage_pairs':result['canonical_cross_lineage_pair_count_descriptive'],
      },
      'explanation_comparison':[
        {'explanation':'CROSS_LINEAGE_LOCAL_CONTACT_ABSENT','status':'NOT_SUPPORTED','reason':'408 observes 97,530 descriptive cross-lineage radius-1 contact pair-ticks.'},
        {'explanation':'REPRODUCE_PROPOSAL_SUPPLY_ABSENT','status':'NOT_SUPPORTED','reason':'First 1000 ticks/source contain 247,945 final REPRODUCE proposals from 1,543,605 eligible carrier-ticks.'},
        {'explanation':'RESOURCE_OR_OTHER_POST_INTENT_REJECTION_DOMINATES','status':'NOT_SUPPORTED','reason':'Across the 64 frozen progress windows resource and other rejections are both exactly zero.'},
        {'explanation':'GLOBAL_BIRTH_CAPACITY_ARBITRATION_IS_BINDING','status':'SUPPORTED','reason':'246,233/247,945 proposals are capacity-rejected; accepted births exactly equal initial free slots plus deaths over the covered windows.'},
        {'explanation':'POST_ACCEPTANCE_LOCAL_PAIRING_CREATES_MULTI_ACCEPTED_COOCCURRENCE_BOTTLENECK','status':'SUPPORTED','reason':'Pairing runs only after global capacity truncation; only 221/32,768 ticks have >=2 accepted actors.'},
        {'explanation':'CAPACITY_ARBITRATION_DIRECTLY_REMOVES_SPECIFIC_CROSS_CONTACT_ENDPOINTS','status':'UNRESOLVED','reason':'408 records accepted counts/edges but not endpoint-level eligible/proposal/candidate/rejection identity for all cross-contact pairs.'},
        {'explanation':'PAIRING_SELECTOR_PREFERS_SAME_LINEAGE','status':'NOT_SUPPORTED','reason':'Production pairing reads accepted geometry/stable identity/hash only; legacy lineage is observer-only.'},
      ],
      'remedy_comparison':[
        {'remedy':'increase_population_cap_or_density_now','admitted_now':False,'reason':'Adds slots/changes ecology after seeing capacity saturation; cannot identify the existing acceptance funnel.'},
        {'remedy':'reduce_reproduction_proposal_rate_now','admitted_now':False,'reason':'Result-first behavior tuning and does not guarantee local reciprocal co-acceptance.'},
        {'remedy':'pair_aware_capacity_arbitration_now','admitted_now':False,'reason':'Plausible architecture intervention but makes local pairing influence ordinary birth-slot fairness and requires independent cost/semantics admission.'},
        {'remedy':'reserve_two_slots_or_queue_pair_now','admitted_now':False,'reason':'Changes lifecycle/capacity timing and adds reservation or pending-state ownership.'},
        {'remedy':'two_parent_one_child_now','admitted_now':False,'reason':'Changes offspring count, reciprocal cost/endowment semantics and heredity ABI.'},
        {'remedy':'active_mate_synchronization_or_search_now','admitted_now':False,'reason':'Adds behavior/coordination/cost semantics not identified by current raw.'},
        {'remedy':'mutation_dispersal_radius_or_density_rescue_now','admitted_now':False,'reason':'Cross-lineage local contact is already observed; these alter upstream supply or ecology rather than identify acceptance loss.'},
        {'remedy':'fresh_unchanged_baseline_local_reproduction_acceptance_cooccurrence_observer','admitted_now':True,'reason':'Minimum discriminator: for local cross-contact endpoints record eligibility, final REPRODUCE intent, valid candidate status, capacity rank/free slots, accepted status and downstream local pair without changing decisions.'},
      ],
      'decision':{
        'classification':'GLOBAL_REPRODUCTION_CAPACITY_ARBITRATION_BINDING_POST_ACCEPTANCE_LOCAL_RECIPROCAL_COOCCURRENCE_STARVED_DIRECT_CROSS_CONTACT_ENDPOINT_ATTRIBUTION_UNRESOLVED',
        'strongest_supported_bottleneck':'POST_ACCEPTANCE_LOCAL_RECIPROCAL_PAIR_COOCCURRENCE_UNDER_BINDING_GLOBAL_BIRTH_CAPACITY',
        'capacity_binding_supported':True,'direct_cross_contact_endpoint_capacity_attribution_resolved':False,
        'admit_pair_aware_capacity_change_now':False,'admit_population_or_density_change_now':False,'admit_reproduction_propensity_change_now':False,
        'admit_mutation_or_dispersal_change_now':False,'admit_search_preference_or_queue_now':False,
        'next_component':'PREREGISTER_FRESH_LOCAL_REPRODUCTION_ACCEPTANCE_COOCCURRENCE_FUNNEL_AUDIT',
        'next_runtime_or_ecology_change':False,
        'next_required_observer_stages':['RADIUS1_LOCAL_CONTACT_ENDPOINTS','REPRODUCTION_ELIGIBLE_BY_ENDPOINT','FINAL_REPRODUCE_INTENT_BY_ENDPOINT','VALID_CAPACITY_CANDIDATE_BY_ENDPOINT','CAPACITY_PRIORITY_RANK_AND_FREE_SLOT_COUNT','ACCEPTED_AFTER_CAPACITY_BY_ENDPOINT','LOCAL_ACCEPTED_EDGE_AND_CANONICAL_PAIR'],
        'legacy_lineage_role':'DESCRIPTIVE_SIDECAR_ONLY','adequacy_threshold':None,'fitness_effect_test_next':False,'selection_qualification':False,'V7_authorized':False,
        'knowledge_propagation_priority_changed':False,
      },
      'claim_boundary':'Zero-Simulation existing-raw/source review. It establishes globally binding reproduction capacity arbitration and a structural post-acceptance local-pair co-occurrence bottleneck under the frozen baseline. It does not identify which specific cross-contact endpoints were removed by capacity arbitration, define adequacy, authorize pair-aware capacity/population/reproduction/mutation/dispersal/ecology/search/queue changes, test fitness, or qualify Selection/V7.'
    }
    return {**unsigned,'review_canonical_sha256':canonical(unsigned)}

if __name__=='__main__':
    out=Path(__file__).resolve().parent/'review.json'
    review=build_review(); out.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'canonical':review['review_canonical_sha256'],'file':sha(out)},ensure_ascii=False))
