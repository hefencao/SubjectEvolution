from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from se.checkpointing import read_checkpoint_bundle
from studies.knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1.core import load_source
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_observer_preflight_v1.core import run_observed_T

SCHEMA='se-first-newborn-post-conversion-resource-replenishment-source-v1'
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def current_source_identity(seed:int,panel:str)->dict[str,Any]:
 d,raw=load_source(seed)
 if raw.get('category')!='NATURAL_FIRST_SATURATION_EXPOSED' or raw.get('panel')!=panel:raise RuntimeError('source exposure/panel drift')
 cp=d/'world'/'exposure.sechk';meta,_=read_checkpoint_bundle(cp);rp=d/'raw.json'
 return {'panel':panel,'seed':int(seed),'source_entity_id':int(raw['source']['source_entity_id']),'exposure_tick':int(raw['exposure_tick']),'exposure_offset':int(raw['exposure_offset']),'raw_path':str(rp),'raw_file_sha256':sha(rp),'raw_canonical_sha256':raw['canonical_sha256'],'checkpoint_path':str(cp),'checkpoint_file_sha256':sha(cp),'checkpoint_state_sha256':meta['state_sha256'],'driver_sidecar_canonical_sha256':canon(raw['driver_sidecar'])}

def assert_source_identity(expected:dict[str,Any])->dict[str,Any]:
 a=current_source_identity(int(expected['seed']),str(expected['panel']))
 if a!=expected:
  diff={k:{'expected':expected.get(k),'actual':a.get(k)} for k in sorted(set(a)|set(expected)) if a.get(k)!=expected.get(k)}
  raise RuntimeError(f'frozen replenishment source identity mismatch: {diff!r}')
 return a

def execute_seed(expected:dict[str,Any],output_root:Path)->dict[str,Any]:
 identity=assert_source_identity(expected)
 obs=run_observed_T(int(expected['seed']),Path(output_root)/'T')
 out={'schema':SCHEMA,'panel':expected['panel'],'seed':int(expected['seed']),'source_identity':identity,'source_identity_exact':True,'T_frozen_exact':bool(obs['T_frozen_exact']),'static_source':obs['static_source'],'records':obs['records'],'max_metabolism_store_error':obs['max_metabolism_store_error'],'max_whole_tick_store_error':obs['max_whole_tick_store_error'],'max_realized_vs_converted0_error':obs['max_realized_vs_converted0_error'],'scientific_assessment_performed':False}
 out['canonical_sha256']=canon(out);return out
