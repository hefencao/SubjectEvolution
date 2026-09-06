from __future__ import annotations
import contextlib, hashlib, json, tempfile
from pathlib import Path
from typing import Any, Iterator
import numpy as np
from se.checkpointing import read_checkpoint_bundle
from se.runtime import signalling
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1 import core as cap_core

ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')
PACKET_COST=1.14

def source_dir(seed:int)->Path:
 panel='P1' if int(seed)<66100200 else 'P2'; return ROOT/f'source_{panel}_{int(seed)}'

def load_source(seed:int):
 d=source_dir(seed); return d,json.loads((d/'raw.json').read_text())

def packet_identity(out:Any, local:int, entity_id:int)->dict[str,Any]:
 return {'entity_id':int(entity_id),'source_subject_id':int(out.source_subject_ids[local]),'source_action_event_id':int(out.source_action_event_ids[local]),'payload_q_sha256':hashlib.sha256(np.asarray(out.payload_q[local],dtype=np.int16).tobytes()).hexdigest()}

@contextlib.contextmanager
def packet_refund_audit(source_entity_id:int, *, refund:bool)->Iterator[list[dict[str,Any]]]:
 orig=signalling._freeze_epistemic_signal_packets; audit:list[dict[str,Any]]=[]
 def wrapped(simulation,*,actors,valid_target,intents,intent_positions,signal_energy):
  actor_rows=np.asarray(actors,dtype=np.int32); eids=np.asarray(simulation.entities.entity_id[actor_rows],dtype=np.uint64)
  energy_pre=np.asarray(simulation.entities.energy[actor_rows],dtype=np.float64).copy(); signal_pre=np.asarray(signal_energy,dtype=np.float64).copy()
  out=orig(simulation,actors=actors,valid_target=valid_target,intents=intents,intent_positions=intent_positions,signal_energy=signal_energy)
  if out is None:return out
  present=np.asarray(out.present,dtype=bool); source_mask=present & (eids==np.uint64(source_entity_id))
  energy_charged=np.asarray(simulation.entities.energy[actor_rows],dtype=np.float64).copy(); signal_charged=np.asarray(signal_energy,dtype=np.float64).copy()
  last_charged=float(simulation.knowledge.last_epistemic_sender_energy)
  cost=float(simulation.cfg.knowledge.epistemic_packet.send_base_energy_cost)+64*float(simulation.cfg.knowledge.epistemic_packet.send_energy_per_byte)
  source_packets=[packet_identity(out,int(i),int(eids[i])) for i in np.flatnonzero(source_mask)]
  all_packets=[packet_identity(out,int(i),int(eids[i])) for i in np.flatnonzero(present)]
  refund_total=0.0
  if refund and np.any(source_mask):
   rows=actor_rows[source_mask]; n=int(np.count_nonzero(source_mask)); refund_total=cost*n
   simulation.entities.energy[rows]=(np.asarray(simulation.entities.energy[rows],dtype=np.float64)+cost).astype(np.float32)
   signal_energy[source_mask]-=cost
   simulation.knowledge.last_epistemic_sender_energy=float(simulation.knowledge.last_epistemic_sender_energy-refund_total)
  energy_final=np.asarray(simulation.entities.energy[actor_rows],dtype=np.float64).copy(); signal_final=np.asarray(signal_energy,dtype=np.float64).copy()
  if source_packets or all_packets:
   audit.append({'tick':int(simulation.tick),'refund_enabled':bool(refund),'packet_cost':cost,'source_packet_count':len(source_packets),'all_packet_count':len(all_packets),
    'source_packets':source_packets,'all_packets':all_packets,'refund_total':refund_total,
    'source_pre_packet_energy':[float(energy_pre[i]) for i in np.flatnonzero(eids==np.uint64(source_entity_id))],
    'source_post_charge_energy':[float(energy_charged[i]) for i in np.flatnonzero(eids==np.uint64(source_entity_id))],
    'source_post_refund_energy':[float(energy_final[i]) for i in np.flatnonzero(eids==np.uint64(source_entity_id))],
    'source_signal_energy_pre':[float(signal_pre[i]) for i in np.flatnonzero(eids==np.uint64(source_entity_id))],
    'source_signal_energy_post_charge':[float(signal_charged[i]) for i in np.flatnonzero(eids==np.uint64(source_entity_id))],
    'source_signal_energy_post_refund':[float(signal_final[i]) for i in np.flatnonzero(eids==np.uint64(source_entity_id))],
    'last_epistemic_sender_energy_post_charge':last_charged,'last_epistemic_sender_energy_post_refund':float(simulation.knowledge.last_epistemic_sender_energy)})
  return out
 signalling._freeze_epistemic_signal_packets=wrapped
 try:yield audit
 finally:signalling._freeze_epistemic_signal_packets=orig

def run_arm(seed:int,*,refund:bool,root:Path)->dict[str,Any]:
 d,raw=load_source(seed); cp=d/'world'/'exposure.sechk'; meta,_=read_checkpoint_bundle(cp); source=int(raw['source']['source_entity_id']); base_tick=int(meta['tick'])
 with packet_refund_audit(source,refund=refund) as audit:
  result=cap_core.run_followup_arm(cp,output_root=root,seed=int(seed),source_entity_id=source,driver_sidecar=raw['driver_sidecar'],treatment=True)
 for row in audit:row['relative_step']=int(row['tick']-base_tick+1)
 return {'result':result,'packet_audit':audit,'checkpoint_state_sha256':meta['state_sha256'],'frozen_T_exact':result==raw['paired']['T'] if not refund else None}

def run_pair(seed:int,root:Path)->dict[str,Any]:
 t=run_arm(seed,refund=False,root=root/'T');m=run_arm(seed,refund=True,root=root/'M');_,raw=load_source(seed)
 t_packets=[x for x in t['packet_audit'] if x['source_packet_count']>0];m_packets=[x for x in m['packet_audit'] if x['source_packet_count']>0]
 first_identity_exact=None
 if t_packets and m_packets:
  first_identity_exact=(t_packets[0]['relative_step']==m_packets[0]['relative_step'] and t_packets[0]['source_packets']==m_packets[0]['source_packets'] and t_packets[0]['source_post_charge_energy']==m_packets[0]['source_post_charge_energy'])
 return {'seed':int(seed),'T':t,'M':m,'frozen_T_exact':t['result']==raw['paired']['T'],'M_equals_T':m['result']==t['result'],'first_source_packet_identity_exact':first_identity_exact,
  'M_minus_T_max_policy_visible_energy':float(m['result']['max_policy_visible_energy']-t['result']['max_policy_visible_energy']),
  'M_minus_T_endpoint_energy':float(m['result']['endpoint_energy']-t['result']['endpoint_energy']),
  'T_death_relative_step':t['result']['death_relative_step'],'M_death_relative_step':m['result']['death_relative_step']}
