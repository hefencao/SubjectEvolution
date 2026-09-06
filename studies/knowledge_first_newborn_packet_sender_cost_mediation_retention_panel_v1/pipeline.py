from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.checkpointing import read_checkpoint_bundle
from studies.knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1.core import load_source
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_pipeline_preflight_v1 import core

RAW_SCHEMA='se-first-newborn-packet-sender-cost-mediation-retention-source-v1'


def file_sha256(path:Path)->str:
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
 return h.hexdigest()


def execute_seed(seed:int,panel:str,output_root:Path)->dict[str,Any]:
 directory, frozen=load_source(int(seed))
 if frozen['category']!='NATURAL_FIRST_SATURATION_EXPOSED':raise RuntimeError('mediation source is not a frozen natural exposure')
 if str(frozen['panel'])!=str(panel):raise RuntimeError('panel identity mismatch')
 cp=directory/'world'/'exposure.sechk'; meta,_=read_checkpoint_bundle(cp)
 t=core.run_retention_arm(int(seed),refund_first=False,output_root=Path(output_root)/'T')
 if core.legacy_projection(t)!=frozen['paired']['T']:raise RuntimeError('T branch does not exactly rebuild frozen v0.727 authority')
 m1=core.run_retention_arm(int(seed),refund_first=True,output_root=Path(output_root)/'M1')
 t_source=[a for a in t['packet_audit'] if a['source_packet_count']>0]
 m_source=[a for a in m1['packet_audit'] if a['source_packet_count']>0]
 first_identity=None
 if t_source or m_source:
  first_identity=bool(t_source and m_source and t_source[0]['relative_step']==m_source[0]['relative_step'] and t_source[0]['source_packets']==m_source[0]['source_packets'] and t_source[0]['source_post_charge_energy']==m_source[0]['source_post_charge_energy'])
 result={
  'schema':RAW_SCHEMA,'seed':int(seed),'panel':str(panel),'source_entity_id':int(frozen['source']['source_entity_id']),
  'exposure_tick':int(frozen['exposure_tick']),'exposure_offset':int(frozen['exposure_offset']),
  'checkpoint_file_sha256':file_sha256(cp),'checkpoint_state_sha256':str(meta['state_sha256']),
  'T_frozen_exact':True,'T':t,'M1':m1,
  'M1_minus_T_post_step_energy_mean24':float(m1['post_step_energy_mean24']-t['post_step_energy_mean24']),
  'M1_minus_T_endpoint_energy':float(m1['endpoint_energy']-t['endpoint_energy']),
  'M1_minus_T_policy_visible_mean24':float(sum((x['policy_visible_energy'] or 0.0) for x in m1['records'])/24-sum((x['policy_visible_energy'] or 0.0) for x in t['records'])/24),
  'M1_minus_T_effective_total_outflow':float(m1['effective_total_outflow']-t['effective_total_outflow']),
  'T_alive_endpoint':bool(t['source_alive_at_endpoint']),'M1_alive_endpoint':bool(m1['source_alive_at_endpoint']),
  'T_crossing':bool(t['policy_requirement_crossing_any']),'M1_crossing':bool(m1['policy_requirement_crossing_any']),
  'T_source_packet_count':int(sum(a['source_packet_count'] for a in t_source)),
  'M1_source_packet_count':int(sum(a['source_packet_count'] for a in m_source)),
  'M1_refund_count':int(sum(a['refund_count'] for a in m_source)),
  'M1_refund_total':float(sum(a['refund_total'] for a in m_source)),
  'first_refund_relative_step':next((int(a['relative_step']) for a in m_source if a['refund_count']>0),None),
  'first_packet_identity_exact_before_refund':first_identity,
  'scientific_assessment_performed':False,
 }
 return result
