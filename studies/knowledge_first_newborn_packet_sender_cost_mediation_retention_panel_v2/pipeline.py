from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.checkpointing import read_checkpoint_bundle
from studies.knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1.core import load_source
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_pipeline_preflight_v1 import core

RAW_SCHEMA='se-first-newborn-packet-sender-cost-mediation-retention-source-v2'


def file_sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''): h.update(chunk)
    return h.hexdigest()


def canonical(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def current_source_identity(seed:int,panel:str)->dict[str,Any]:
    directory,raw=load_source(int(seed))
    if raw.get('category')!='NATURAL_FIRST_SATURATION_EXPOSED': raise RuntimeError('source is not a frozen natural exposure')
    if str(raw.get('panel'))!=str(panel): raise RuntimeError('panel identity mismatch')
    checkpoint=directory/'world'/'exposure.sechk'; meta,_=read_checkpoint_bundle(checkpoint)
    return {
        'seed':int(seed),'panel':str(panel),'source_entity_id':int(raw['source']['source_entity_id']),
        'exposure_tick':int(raw['exposure_tick']),'exposure_offset':int(raw['exposure_offset']),
        'checkpoint_path':str(checkpoint),'checkpoint_file_sha256':file_sha256(checkpoint),
        'checkpoint_state_sha256':str(meta['state_sha256']),
        'frozen_raw_path':str(directory/'raw.json'),'frozen_raw_file_sha256':file_sha256(directory/'raw.json'),
        'frozen_raw_canonical_sha256':str(raw['canonical_sha256']),
        'driver_sidecar_canonical_sha256':canonical(raw['driver_sidecar']),
    }


def assert_source_identity(expected:dict[str,Any])->dict[str,Any]:
    actual=current_source_identity(int(expected['seed']),str(expected['panel']))
    if actual!=expected:
        diffs={k:{'expected':expected.get(k),'actual':actual.get(k)} for k in sorted(set(expected)|set(actual)) if expected.get(k)!=actual.get(k)}
        raise RuntimeError(f'frozen source identity mismatch: {diffs!r}')
    return actual


def execute_seed(seed:int,panel:str,output_root:Path,*,expected_source_identity:dict[str,Any])->dict[str,Any]:
    identity=assert_source_identity(expected_source_identity)
    directory,frozen=load_source(int(seed)); checkpoint=directory/'world'/'exposure.sechk'
    t=core.run_retention_arm(int(seed),refund_first=False,output_root=Path(output_root)/'T')
    if core.legacy_projection(t)!=frozen['paired']['T']: raise RuntimeError('T branch does not exactly rebuild frozen v0.727 authority')
    m1=core.run_retention_arm(int(seed),refund_first=True,output_root=Path(output_root)/'M1')
    t_source=[a for a in t['packet_audit'] if a['source_packet_count']>0]
    m_source=[a for a in m1['packet_audit'] if a['source_packet_count']>0]
    first_identity=None
    if t_source or m_source:
        first_identity=bool(t_source and m_source and t_source[0]['relative_step']==m_source[0]['relative_step'] and t_source[0]['source_packets']==m_source[0]['source_packets'] and t_source[0]['source_post_charge_energy']==m_source[0]['source_post_charge_energy'])
    return {
        'schema':RAW_SCHEMA,'seed':int(seed),'panel':str(panel),'source_identity':identity,'source_identity_exact':True,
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
        'first_packet_identity_exact_before_refund':first_identity,'scientific_assessment_performed':False,
    }
