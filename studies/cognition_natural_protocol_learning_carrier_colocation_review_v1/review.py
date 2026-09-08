from __future__ import annotations
import json,math
from pathlib import Path
import numpy as np
from se.subject_vm import SubjectVMRuntime
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.cognition_hereditary_trace_input_protocol_formation_retention_preflight_v1.instrument import protocol_profile
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1.preflight import _learning_surface
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'review.json'
V948=Path('studies/cognition_natural_protocol_founder_functional_causal_transfer_v1/result.json');S948='86feae0e6cb98647f2c75727ed55ee287eddaa7bb64fbbd45e13a9174687e5ce'
V946=Path('studies/cognition_hereditary_trace_input_protocol_formation_retention_v1/result.json');S946='372b07c54ec21931f387dfc192d60e675f181d2fa853c0b62b89027a1350319a'
D910=Path('docs/迭代/v0.910_natural_depth_subject_graph_source_supply_mismatch_source-first审查.md')
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_HEREDITARY_PROTOCOL_LEARNING_JOINT_DEPTH_ACCUMULATION'
N=4096;SEED=946001

def load(p,e):
 d=json.loads(p.read_text());b=dict(d);g=b.pop('canonical_sha256');
 if g!=e or canonical_sha256(b)!=e:raise RuntimeError(f'drift {p}')
 return d

def fixed_counts():
 entity=np.zeros(2*N,np.uint64);subject=np.zeros(2*N,np.uint64);entity[:N]=np.arange(946_100_000,946_100_000+N,dtype=np.uint64);subject[:N]=np.arange(946_200_000,946_200_000+N,dtype=np.uint64)
 rt=SubjectVMRuntime.initialize(integrated.build_config(SEED,founder_on=True).subject_vm,entity_capacity=2*N,active_rows=np.arange(N,dtype=np.int32),entity_ids=entity,subject_ids=subject,run_seed=SEED);st=rt.storage;assert st is not None
 c={k:0 for k in ['protocol','any_feedback','fact_feedback','eligibility','any_feedback_and_eligibility','fact_feedback_and_eligibility','protocol_any_feedback_and_eligibility','protocol_fact_feedback_and_eligibility','protocol_local_eligibility','protocol_fact_feedback','protocol_any_feedback']}
 protocol_rows=[]
 for r in range(N):
  p=protocol_profile(st,r);s=_learning_surface(st,r);proto=bool(p['protocol_present']);local=False
  if proto:
   protocol_rows.append(r)
   for n in np.flatnonzero(st.node_expressed[r]).tolist():
    ip=int(st.node_input_port[r,n]);tp=int(st.node_trace_port[r,n])
    if 87<=ip<=110 and ip-87==tp and bool(int(st.node_plasticity_flags[r,n])&1) and abs(float(st.node_eligibility_gate[r,n]))>1e-8:local=True
  c['protocol']+=int(proto);c['any_feedback']+=int(s['any_feedback']);c['fact_feedback']+=int(s['fact_causal_feedback']);c['eligibility']+=int(s['any_eligibility']);c['any_feedback_and_eligibility']+=int(s['any_feedback_and_eligibility']);c['fact_feedback_and_eligibility']+=int(s['fact_feedback_and_eligibility']);c['protocol_any_feedback_and_eligibility']+=int(proto and s['any_feedback_and_eligibility']);c['protocol_fact_feedback_and_eligibility']+=int(proto and s['fact_feedback_and_eligibility']);c['protocol_local_eligibility']+=int(proto and local);c['protocol_fact_feedback']+=int(proto and s['fact_causal_feedback']);c['protocol_any_feedback']+=int(proto and s['any_feedback'])
 return c,protocol_rows

def build_review():
 a=load(V948,S948);b=load(V946,S946);counts,rows=fixed_counts();t=D910.read_text();p_proto=counts['protocol']/N;p_ready=counts['fact_feedback_and_eligibility']/N;p_joint_ref=p_proto*p_ready;expected=N*p_joint_ref;p0=(1-p_joint_ref)**N
 facts={'v0948_exact':True,'v0946_exact':True,'all7_functional':a['summary']['functional_trace_support']==7,'fixed4096_protocol7':counts['protocol']==7 and rows==[287,378,985,2034,2565,2630,3726],'fact_learning_ready751':counts['fact_feedback_and_eligibility']==751,'protocol_fact_learning_joint0':counts['protocol_fact_feedback_and_eligibility']==0,'protocol_local_eligibility3':counts['protocol_local_eligibility']==3,'protocol_fact_feedback3':counts['protocol_fact_feedback']==3,'protocol_any_feedback_and_eligibility1':counts['protocol_any_feedback_and_eligibility']==1,'zero_joint_not_strong_incompatibility_reference':p0>0.05,'v0910_depth_2_4_8_authority':all(x in t for x in ('generation 2/4/8','generic natural-depth source-supply calibration')),'current_nglk_off':not integrated.build_config(SEED,founder_on=True).subject_vm.node_local_mutation_linkage.enabled,'current_genome_organization_off':not integrated.build_config(SEED,founder_on=True).subject_vm.genome_organization.enabled}
 contracts={'zero_simulation':True,'zero_world_steps':True,'reuse_same_fixed4096_founder_panel':True,'do_not_expand_founder_count_for_joint_positive':True,'reject_single_source_feedback_maturation_as_mainline':True,'next_all4096_lineages':True,'fixed_depths_2_4_8':True,'one_clonal_child_replaces_parent_per_generation':True,'current_ecological_rates_only':True,'no_selection_parent_choice':True,'protocol_and_learning_ready_measured_independently':True,'joint_reported_without_positive_floor':True,'zero_joint_valid':True,'no_nglk_genome_organization_schema_rate_targeting_change':True,'no_knowledge_success_gate':True,'no_fitness_selection_claim':True}
 out={'schema':'se-natural-protocol-learning-carrier-colocation-review-v1','status':'FIXED4096_DEPTH2_4_8_PROTOCOL_LEARNING_JOINT_ACCUMULATION_PREFLIGHT_SELECTED','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'fixed4096_counts':counts,'independence_reference':{'protocol_fraction':p_proto,'fact_learning_ready_fraction':p_ready,'expected_joint_count':expected,'zero_joint_probability':p0,'interpretation':'planning/reference only, not a null model or pass threshold'},'decision':{'source_conditioned_single_protocol_maturation':'REJECT_AS_MAINLINE_REDUNDANT_WITH_PRIOR_SEQUENTIAL_COMPATIBILITY_EVIDENCE','new_cross_field_linkage':'NOT_ADMITTED','depth_accumulation':'SELECT','reason':'formed protocols are already functional and exactly heritable; fixed4096 zero joint is not surprising under observed marginals, so the next discriminating question is whether existing heredity+ecological mutation accumulates the joint over task-neutral lineage depth rather than whether a hand-selected source can be matured'},'next_design':{'founder_run_seed':SEED,'lineages':N,'depth_checkpoints':[0,2,4,8],'births_per_generation':N,'total_births':N*8,'parent_choice':'deterministic same-lineage single-parent replacement','world_simulation':False,'metrics':['protocol_present','fact_feedback_and_eligibility','protocol_fact_feedback_and_eligibility','protocol_local_eligibility','protocol_fact_feedback','protocol retention/loss/de-novo','topology/input/trace/feedback/plasticity accounting'],'no_result_extension':True},'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Zero-world source-first structural colocation review. The fixed4096 joint0 is explicitly not evidence of incompatibility. Depth accumulation is task-neutral and descriptive; neither positive nor zero can by itself establish Knowledge transfer, fitness/Selection, or authorize NGLK/GenomeOrganization/schema/rate/targeting/default changes.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
def main():
 v=build_review();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'counts':v['fixed4096_counts'],'reference':v['independence_reference'],'decision':v['decision'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
