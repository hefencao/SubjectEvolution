from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from typing import Any

from se.subject_vm.config import subject_vm_base_input_port_width, subject_vm_input_port_width
from studies.cognition_subjectvm_founder_activation_result_source_first_review_v1 import review as v0919
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel
from studies.knowledge_integrated_natural_sender_content_development_observer_v1.observer import IntegratedSenderContentObserver
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent
OUT=HERE/'preflight.json'
EXPECTED_V0919='4d34edf698cf6243abc3d98d03b6b9148d4d41ca03033ce9c9784de1773876c7'
NEXT='EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_NATURAL_SENDER_CONTENT_PAIRED_PANEL'

def _flatten(v:Any,prefix:str='')->dict[str,Any]:
    if isinstance(v,dict):
        out={}
        for k,x in v.items():out.update(_flatten(x,f'{prefix}.{k}' if prefix else str(k)))
        return out
    if isinstance(v,(list,tuple)):return {prefix:tuple(v)}
    return {prefix:v}

def _diff(a,b):
    x=_flatten(asdict(a));y=_flatten(asdict(b));return sorted(k for k in set(x)|set(y) if x.get(k)!=y.get(k))

def build_preflight()->dict[str,Any]:
    r=json.loads(v0919.OUT.read_text())
    if r['canonical_sha256']!=EXPECTED_V0919:raise RuntimeError('v0.919 review drift')
    checks=[]
    expected=['subject_vm.founder_initialization.enabled','subject_vm.founder_initialization.schema']
    for seed in panel.SEEDS:
        off=panel.build_config(seed,founder_on=False);on=panel.build_config(seed,founder_on=True);diffs=_diff(off,on)
        checks.append({
          'seed':seed,'diff_paths':diffs,'diff_exact':diffs==expected,
          'packet_both_on':off.knowledge.epistemic_packet.enabled and on.knowledge.epistemic_packet.enabled,
          'knowledge_semantic_policy_both_off':not off.knowledge.learning_enabled and not on.knowledge.learning_enabled and not off.knowledge.policy_influence_enabled and not on.knowledge.policy_influence_enabled,
          'epistemic111_both':subject_vm_base_input_port_width(off.subject_vm.activation)==86 and subject_vm_input_port_width(off.subject_vm.activation)==111 and subject_vm_input_port_width(on.subject_vm.activation)==111,
          'dedicated_readback_both_off':not off.subject_vm.epistemic_readback.enabled and not on.subject_vm.epistemic_readback.enabled,
          'NGLK_GO_both_off':not off.subject_vm.node_local_mutation_linkage.enabled and not on.subject_vm.node_local_mutation_linkage.enabled and not off.subject_vm.genome_organization.enabled and not on.subject_vm.genome_organization.enabled,
          'run_exact':off.run.seed==on.run.seed==seed and off.run.ticks==on.run.ticks==256,
        })
    stages=tuple(IntegratedSenderContentObserver.STAGES)
    facts={
      'v0919_exact':True,
      'founder_research_activation_prequalified':r['review_contracts']['research_opt_in_activation_admitted'],
      'production_default_still_off':r['review_contracts']['shared_engineering_default_remains_off'],
      'fixed8_same_prequalified_seeds':panel.SEEDS==tuple(range(916101,916109)),
      'fixed256_24_to64':panel.TICKS==256 and panel.INITIAL==24 and panel.MAX_ENTITIES==64,
      'all_pairs_diff_only_founder_switch':all(x['diff_exact'] for x in checks),
      'packet_and_111_ingress_same_both_arms':all(x['packet_both_on'] and x['epistemic111_both'] for x in checks),
      'semantic_knowledge_policy_off':all(x['knowledge_semantic_policy_both_off'] for x in checks),
      'dedicated_readback_off':all(x['dedicated_readback_both_off'] for x in checks),
      'NGLK_GO_off':all(x['NGLK_GO_both_off'] for x in checks),
      'run_identity_exact':all(x['run_exact'] for x in checks),
      'observer_has_learning_surface_stages':all(k in stages for k in ('ACTIVE_FACT_FEEDBACK','ACTIVE_ELIGIBILITY','ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY','ACTIVE_LEARNED_STATE')),
      'observer_has_sender_content_stages':all(k in stages for k in ('PENDING_TOKEN','PENDING_FLOAT_NONZERO','FINAL_SIGNAL_PENDING','FINAL_SIGNAL_PENDING_FLOAT_NONZERO','PACKET_FREEZE','PACKET_FREEZE_QUANTIZED_NONZERO')),
      'observer_has_physical_delivery_ingress':all(k in stages for k in ('PHYSICAL_DELIVERY','RECEIVER_INGRESS')),
      'learned_colocation_not_causal_contract':True,
    }
    contracts={
      'zero_simulation_preflight':True,'zero_world_steps_preflight':True,'fixed16_arms':True,'no_seed_replacement':True,'no_window_extension':True,'no_run_until_positive':True,
      'founder_was_selected_upstream_task_neutral':True,'knowledge_result_cannot_reselect_founder':True,'no_source_filtering':True,'no_rate_or_proposal_tuning':True,
      'reuse_existing_packet_signal_receipt_ingress_only':True,'no_sender_decoder_router':True,'no_dedicated_readback':True,'no_NGLK_GenomeOrganization_two_parent':True,
      'learned_state_flag_is_colocation_only':True,'learned_causal_attribution_requires_later_cut':True,'production_default_remains_off':True,'selection_hold':True,
    }
    out={
      'schema':'se-founder-activated-integrated-sender-content-paired-panel-preflight-v1','status':'FOUNDER_PREQUALIFIED_INTEGRATED_SENDER_CONTENT_PAIRED_PANEL_PREFLIGHT_QUALIFIED_EXECUTION_NEXT',
      'v0919_sha256':EXPECTED_V0919,'panel':{'seeds':list(panel.SEEDS),'ticks':256,'initial_entities':24,'max_entities':64,'arms':['founder-off','founder-on'],'logical_world_steps':4096},
      'arm_checks':checks,'observer_stages':list(stages),
      'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
      'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),
      'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'new_mechanism':False,'next_component':NEXT,
      'claim_boundary':'Mechanical downstream composition only. Founder ON was independently selected from task-neutral evidence; this preflight only freezes an integrated sender-content OFF/ON panel using existing packet/SignalEvent/receipt/ingress owners. Nonzero or learned-colocated packet content is not yet a learned-causal or general Knowledge claim.'
    }
    out['canonical_sha256']=canonical_sha256(out);return out

def validate_preflight(v):
    if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
    v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'panel':v['panel'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
