"""Assess COMM-C8d role-free transport-mediated lineage-frequency audit."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from typing import Any
import numpy as np
from .. import __version__
from ..experiments.subject_vm_communication_c8d_role_free_lineage_frequency import ARMS,STUDY_SCHEMA,load_target
from ..experiments.subject_vm_short_paired_study import _canonical_sha256,_write_json
ASSESSMENT_SCHEMA='se-subject-vm-communication-c8d-role-free-lineage-frequency-assessment-v1'

def _tv(a:dict[str,int],b:dict[str,int])->float:
    ta=max(sum(a.values()),1);tb=max(sum(b.values()),1);keys=set(a)|set(b)
    return float(0.5*sum(abs(a.get(k,0)/ta-b.get(k,0)/tb) for k in keys))

def _valid(m:dict[str,Any],target:dict[str,Any])->dict[str,bool]:
    v=target['turnover_validity'];initial=int(target['initial_population'])
    return {
      'alive_noncollapse':float(m['alive_fraction_to_initial'])>=float(v['checkpoint_alive_fraction_noncollapse_floor']),
      'final_births_ready':float(m['births_per_initial'])>=float(v['final_births_per_initial_floor']),
      'final_descendants_ready':float(m['living_descendants_per_initial'])>=float(v['final_living_descendants_per_initial_floor']),
      'final_mean_generation_ready':float(m['mean_generation'])>=float(v['final_mean_generation_floor']),
      'final_founder_fraction_ready':float(m['founder_fraction'])<=float(v['final_founder_fraction_ceiling']),
      'population_denominator_positive':int(m['alive'])>0 and initial>0,
    }

def assess(study_report:str|Path,target_path:str|Path)->dict[str,Any]:
    path=Path(study_report).resolve();study=json.loads(path.read_text());target=load_target(target_path)
    if study.get('schema')!=STUDY_SCHEMA:raise ValueError('unsupported C8d study schema')
    unsigned=dict(study);sha=str(unsigned.pop('study_sha256',''))
    if sha!=_canonical_sha256(unsigned):raise ValueError('C8d study checksum mismatch')
    if study.get('target_registry_sha256')!=target['registry_sha256']:raise ValueError('C8d study/target mismatch')
    sources={int(x['seed']):x for x in study['source_records']};branches={(int(x['seed']),x['arm']):x for x in study['branch_records']}
    expected_seeds=[int(v) for v in target['seed_panel']]
    if set(sources)!=set(expected_seeds) or set(branches)!={(s,a) for s in expected_seeds for a in ARMS}:raise ValueError('C8d panel incomplete')
    per=[]
    for seed in expected_seeds:
        source=sources[seed];intact=branches[(seed,'intact-role-free')];cut=branches[(seed,'transport-cut-equal-sender-cost')]
        if intact['source_record_sha256']!=source['source_record_sha256'] or cut['source_record_sha256']!=source['source_record_sha256']:raise ValueError('C8d paired source identity drift')
        points=[]
        for im,cm in zip(intact['checkpoint_records'],cut['checkpoint_records']):
            if int(im['tick'])!=int(cm['tick']):raise ValueError('C8d checkpoint tick drift')
            tv=_tv(im['lineage_counts'],cm['lineage_counts'])
            axes={name:float(im['axis_alive_frequencies'][name])-float(cm['axis_alive_frequencies'][name]) for name in target['pre_registered_structural_axes'] if name!='axes_descriptive_not_response_selected'}
            points.append({'tick':int(im['tick']),'lineage_total_variation':tv,'structural_axis_frequency_intact_minus_cut':axes})
        final_i=intact['final_metrics'];final_c=cut['final_metrics'];health_i=_valid(final_i,target);health_c=_valid(final_c,target)
        exposure={
          'intact_received_direct_positive':int(final_i['received_direct_events'])>0,
          'transport_cut_received_direct_zero':int(final_c['received_direct_events'])==0,
          'transport_cut_cleared_pending_positive':int(final_c['transport_cut_pending_messages_cleared'])>0,
          'intact_signal_projection_energy_positive':float(final_i['signal_projection_energy'])>0.0,
          'cut_signal_projection_energy_positive':float(final_c['signal_projection_energy'])>0.0,
          'intact_target_projection_energy_positive':float(final_i['target_projection_energy'])>0.0,
          'cut_target_projection_energy_positive':float(final_c['target_projection_energy'])>0.0,
          'transport_cut_flag_exact':bool(cut['study_only_transport_cut']) and not bool(intact['study_only_transport_cut']),
          'no_roles_rewards_or_random_stream_change':not intact['sender_receiver_roles_assigned'] and not cut['sender_receiver_roles_assigned'] and not intact['communication_reward_or_value_added'] and not cut['communication_reward_or_value_added'] and not intact['random_stream_modified'] and not cut['random_stream_modified'],
        }
        final_tv=float(points[-1]['lineage_total_variation']);repeat=sum(int(p['lineage_total_variation']>0.0) for p in points)
        per.append({'seed':seed,'source_record_sha256':source['source_record_sha256'],'health_intact':health_i,'health_cut':health_c,'both_arms_valid':all(health_i.values()) and all(health_c.values()),'exposure_contract':exposure,'exposure_valid':all(exposure.values()),'checkpoint_response':points,'final_lineage_total_variation':final_tv,'nonzero_checkpoint_count':repeat,'nonzero_final_response':final_tv>0.0,'repeated_nonzero_response':repeat>=2})
    all_valid=all(x['both_arms_valid'] and x['exposure_valid'] for x in per)
    final_count=sum(int(x['nonzero_final_response']) for x in per);repeated_count=sum(int(x['repeated_nonzero_response']) for x in per)
    gate=target['lineage_response_gate'];response=final_count>=int(gate['minimum_sources_with_nonzero_final_lineage_total_variation']) and repeated_count>=int(gate['minimum_sources_with_nonzero_lineage_total_variation_at_two_or_more_checkpoints'])
    boundary=not study['sender_receiver_roles_assigned'] and not study['communication_reward_or_value_added'] and not study['response_conditioned_lineage_selection_used'] and not study['natural_selection_claim_authorized'] and not study['language_claim_authorized']
    passed=bool(all_valid and response and boundary)
    result={'schema':ASSESSMENT_SCHEMA,'project_version':__version__,'passed':passed,'status':'qualified-c8d-role-free-transport-mediated-lineage-frequency-response' if passed else 'c8d-role-free-lineage-frequency-response-not-qualified','target_registry_sha256':target['registry_sha256'],'study_sha256':sha,'seed_count':len(per),'turnover_and_transport_contract':{'all_sources_and_arms_valid':all_valid,'shared_source_pairing_exact':True,'transport_cut_preserves_signal_target_projection_and_cost_path_by_construction':True,'transport_cut_delivery_only':True},'lineage_frequency_response':{'final_nonzero_source_count':final_count,'required_final_nonzero_source_count':int(gate['minimum_sources_with_nonzero_final_lineage_total_variation']),'repeated_nonzero_source_count':repeated_count,'required_repeated_nonzero_source_count':int(gate['minimum_sources_with_nonzero_lineage_total_variation_at_two_or_more_checkpoints']),'final_total_variation':{'values':[x['final_lineage_total_variation'] for x in per],'median':float(np.median([x['final_lineage_total_variation'] for x in per]))},'role_free_transport_mediated_demographic_response_observed':response,'structural_axes_used_for_pass_fail':False,'natural_selection_claim_authorized':False,'fitness_claim_authorized':False},'per_seed':per,'authorized_claims':['role-free direct-message transport can cause a reproducible paired founder-lineage frequency response under the frozen C8d turnover world','the response is separated from sender projection/target/base-signal cost removal by a delivery-only transport cut'] if passed else [],'forbidden_claims':['natural selection favored communication','communication improves ecological fitness','communication evolved de novo from an empty Subject Graph','language evolved','any structural phenotype axis was selected after observing its response'],'next_stage':'independently replicate the C8d role-free transport-mediated lineage-frequency response on new sources before natural-selection wording' if passed else 'diagnose the missing or non-replicated C8d role-free demographic response without changing frozen transport noise, standing variation or validity gates'}
    result['assessment_sha256']=_canonical_sha256(result);return result

def main()->None:
 p=argparse.ArgumentParser();p.add_argument('--study-report',required=True);p.add_argument('--target',required=True);p.add_argument('--output',required=True);p.add_argument('--summary-output');a=p.parse_args();r=assess(a.study_report,a.target);_write_json(Path(a.output),r)
 if a.summary_output:Path(a.summary_output).write_text(f"# COMM-C8d role-free lineage-frequency audit\n\n- status: `{r['status']}`\n- passed: `{str(r['passed']).lower()}`\n- natural-selection claim: `false`\n",encoding='utf-8')
 print(json.dumps({'passed':r['passed'],'status':r['status'],'assessment_sha256':r['assessment_sha256']},ensure_ascii=False))
if __name__=='__main__':main()
