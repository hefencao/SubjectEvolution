from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
TARGET_SCHEMA='se-u0-natural-horizontal-source-health-target-v1'
SEED_SCHEMA='se-u0-natural-horizontal-source-health-seed-raw-v1'
EXEC_SCHEMA='se-u0-natural-horizontal-source-health-execution-v1'
STAGES=tuple(f'W{i}' for i in range(11))
CONTENT_SIDECARS=('W5_any_packet_freeze','W5F_sender_float_nonzero_freeze','W5Q_quantized_nonzero_freeze','W6Q_delivered_quantized_nonzero','W7Q_ingress_quantized_nonzero')
def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def target_payload(*,seeds,ticks,initial_entities,max_entities,result_root)->dict[str,Any]:
 d={'schema':TARGET_SCHEMA,'seeds':[int(x) for x in seeds],'source_count':len(tuple(seeds)),'ticks_per_source':int(ticks),'initial_entities':int(initial_entities),'max_entities':int(max_entities),'primary':'FULL_W0_TO_W10_WORLD_LEVEL_SUPPORT_VECTOR_AND_EVENT_COUNTS_NO_PASS_FAIL_GATE','independent_unit':'COMPLETE_NATURAL_U0_WORLD_TRAJECTORY','broad_gate':None,'zero_positive_valid':True,'no_run_until_positive':True,'no_window_extension':True,'no_seed_replacement':True,'current_u0_birth_denominator_predeclared':False,'content_sidecars':list(CONTENT_SIDECARS),'U0':{'NGLK_enabled':False,'schema_factorized_operations_enabled':False,'input_schema':'legacy-flat-v1','input_presence_probability':0.0,'readback_enabled':False,'genome_organization_enabled':False,'random_graph_initializer':False,'standing_bootstrap':False,'strategy_surgery':False},'result_root_name':Path(result_root).name,'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False}
 d['canonical_sha256']=canonical_sha256(d);return d
def verify_target(path:Path)->dict[str,Any]:
 d=json.loads(path.read_text()); expected=d.get('canonical_sha256'); body=dict(d); body.pop('canonical_sha256',None)
 if expected!=canonical_sha256(body):raise RuntimeError('target canonical drift')
 if d['schema']!=TARGET_SCHEMA or d['broad_gate'] is not None or not d['zero_positive_valid']:raise RuntimeError('target contract drift')
 if list(d['content_sidecars'])!=list(CONTENT_SIDECARS):raise RuntimeError('content sidecar contract drift')
 if any(bool(d['U0'][k]) for k in ('NGLK_enabled','schema_factorized_operations_enabled','readback_enabled','genome_organization_enabled','random_graph_initializer','standing_bootstrap','strategy_surgery')):raise RuntimeError('U0 assistance drift')
 return d
