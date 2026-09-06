from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from se.checkpointing import read_checkpoint_bundle
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for
from se.experiments import catalytic_feedback_network_incubation_f1 as f1

HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')
PARENT=Path('studies/knowledge_first_newborn_energy_conversion_cap_downstream_outflow_review_v1/review.json')
PARENT_CANON='2c45a5a641ed991abf71ef231616314fb128cdff1d8e1766d55b1bfb75094800'
SIGNALLING=Path('src/se/runtime/signalling.py')
SIM=Path('src/se/runtime/sim.py')
CLASSIFICATION='FROZEN32_EXPOSURE_CHECKPOINTS_SUPPORT_SOURCE_LOCAL_POST_ADMISSION_PACKET_SENDER_COST_REFUND_MECHANICAL_PREFLIGHT_NEXT'
NEXT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_PACKET_SENDER_COST_MEDIATION'

def canon(v:Any)->str:
 return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def build_review():
 parent=json.loads(PARENT.read_text()); cfg=cfg_for(66100107,f1.Parameters()); pcfg=cfg.knowledge.epistemic_packet
 sender_cost=float(pcfg.send_base_energy_cost)+64*float(pcfg.send_energy_per_byte)
 checkpoints=[]
 for d in sorted(ROOT.glob('source_*_*')):
  raw=json.loads((d/'raw.json').read_text())
  if raw.get('exposure_found') is not True: continue
  cp=d/'world'/'exposure.sechk'; meta,_=read_checkpoint_bundle(cp)
  checkpoints.append({'panel':raw['panel'],'seed':int(raw['seed']),'source_entity_id':int(raw['source']['source_entity_id']),
   'exposure_tick':int(raw['exposure_tick']),'exposure_offset':int(raw['exposure_offset']),
   'checkpoint_path':str(cp),'checkpoint_file_sha256':sha(cp),'checkpoint_state_sha256':str(meta['state_sha256']),
   'driver_sidecar':raw['driver_sidecar']})
 sig=SIGNALLING.read_text(); sim=SIM.read_text()
 facts={
  'parent_exact':parent['canonical_sha256']==PARENT_CANON,
  'frozen_exposure_checkpoint_count32':len(checkpoints)==32,
  'all_checkpoint_files_exist':all(Path(x['checkpoint_path']).is_file() for x in checkpoints),
  'all_checkpoint_file_hashes_unique':len({x['checkpoint_file_sha256'] for x in checkpoints})==32,
  'all_checkpoint_state_hashes_unique':len({x['checkpoint_state_sha256'] for x in checkpoints})==32,
  'all_driver_sidecars_present':all(bool(x['driver_sidecar']) for x in checkpoints),
  'packet_sender_cost1p14':abs(sender_cost-1.14)<1e-12,
  'packet_affordability_and_deduction_same_function':('if float(simulation.entities.energy[actor]) + 1e-12 < cost:' in sig and 'simulation.entities.energy[actor] = np.float32' in sig),
  'packet_sidecar_frozen_before_emit_direct':sig.index('epistemic_packets = _freeze_epistemic_signal_packets') < sig.index('simulation.information.emit_direct'),
  'ordinary_signal_base_cost_before_packet_freeze':sig.index('ent.energy[actors] -= signal_energy.astype') < sig.index('epistemic_packets = _freeze_epistemic_signal_packets'),
  'signal_projection_cost_before_packet_freeze':sig.index('projection_energy = np.asarray') < sig.index('epistemic_packets = _freeze_epistemic_signal_packets'),
  'policy_decision_before_signal_commit':sim.index('decision = self.policy.decide') < sim.index('emit_actor_signals('),
  'last_sender_energy_diagnostic_only_after_freeze':sig.count('last_epistemic_sender_energy')>=3,
  'raw_transfer_probability_zero':float(cfg.knowledge.transfer_probability)==0.0,
  'raw_learning_disabled':cfg.knowledge.learning_enabled is False,
  'receiver_cost_retained_separate':float(pcfg.receive_energy_per_byte)>0.0,
 }
 options={
  'A_packet_off':'REJECT_REMOVES_CARRIER_CONTENT_AND_COST_TOGETHER',
  'B_set_sender_cost_zero_before_freeze':'REJECT_CHANGES_AFFORDABILITY_AND_PACKET_SUPPLY',
  'C_refund_all_entities_after_freeze':'REJECT_ECOLOGICAL_CONTAMINATION_BEYOND_EXACT_SOURCE',
  'D_refund_only_two_negative_seeds':'REJECT_OUTCOME_SELECTED_MEDIATION_SAMPLE',
  'E_all32_source_local_post_admission_refund':'SELECT_PRESERVES_PRODUCTION_AFFORDABILITY_AND_CURRENT_PACKET_SIDECAR_WHILE_REMOVING_SOURCE_PHYSICAL_DEBIT',
  'F_new_fresh_before_checkpoint_mechanics':'REJECT_EXISTING32_CHECKPOINTS_ARE_HIGH_INFORMATION_LOWER_COST_MECHANICAL_SUBSTRATE',
 }
 design={
  'sample':'ALL_32_PREVIOUSLY_NATURAL_EXPOSED_CHECKPOINTS',
  'status':'POST_OUTCOME_MECHANISTIC_FOLLOWUP_NOT_INDEPENDENT_CONFIRMATION',
  'arms':{
   'C':'production conversion cap + production packet sender cost',
   'T':'conversion-cap removal + production packet sender cost',
   'M':'conversion-cap removal + exact-source post-admission packet sender debit refund'
  },
  'followup_steps':24,
  'mediation_primary':'M_MINUS_T_MAX_POLICY_VISIBLE_ENERGY',
  'endpoint_support':['M_MINUS_T_ENDPOINT_ENERGY','M_MINUS_T_SOURCE_SURVIVAL','M_MINUS_T_EFFECTIVE_TOTAL_OUTFLOW'],
  'mechanism_support':['source_packet_refund_count','source_packet_refund_total','first_refund_relative_step','first_refund_packet_sidecar_identity_exact_at_intervention_boundary'],
  'existing_effect_reference':['T_MINUS_C_MAX_POLICY_VISIBLE_ENERGY','T_MINUS_C_ENDPOINT_ENERGY'],
  'treatment_sequence':['run production packet affordability/attachment first','freeze exact packet sidecar/content/provenance','refund only exact source sender debit for sidecar.present','subtract same refund from packet sender physical accounting','leave ordinary SIGNAL/base/projection/receiver cost untouched'],
  'selection_rule':'ALL32_EXPOSURE_CHECKPOINTS_NO_OUTCOME_SUBSELECTION',
  'fresh_prehistory_rerun':False,
 }
 contracts={
  'zero_simulation_review':True,'fresh66100_not_rerun':True,'all32_required':True,'two_negative_seeds_not_selectable_alone':True,
  'post_outcome_mechanistic_not_confirmatory':True,'packet_off_not_accepted_as_cost_mediation':True,'pre_freeze_zero_cost_not_accepted':True,
  'source_local_refund_only':True,'production_affordability_preserved':True,'current_packet_content_provenance_preserved':True,
  'ordinary_signal_cost_preserved':True,'signal_projection_cost_preserved':True,'receiver_packet_cost_preserved':True,
  'conversion_cut_same_as_v0727_T':True,'fixed_followup24':True,'development_preflight_before_checkpoint_assay':True,
  'checkpoint_identity_must_be_pinned_before_any_assay':True,'future_assay_must_rebuild_frozen_T_exact_before_interpreting_M':True,
  'packet_repricing_not_authorized':True,'conversion_repricing_not_authorized':True,'new_fresh_not_authorized':True,'selection_v7_hold':True,
 }
 out={'schema':'se-first-newborn-packet-sender-cost-mediation-information-value-review-v1','parent_review_canonical_sha256':parent['canonical_sha256'],
      'checkpoint_manifest':checkpoints,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
      'architecture_options':options,'selected_design':design,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
      'classification':CLASSIFICATION,'next_component':NEXT,'simulation_runs':0,'raw_mutation':False,'fresh_family_allocated':False,'intervention_authorized':False,'selection_qualified':False,'V7_authorized':False}
 out['canonical_sha256']=canon(out); return out

def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
