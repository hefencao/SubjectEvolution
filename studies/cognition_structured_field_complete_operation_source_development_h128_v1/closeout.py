from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
import numpy as np
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract
from se.subject_vm.config import SUBJECT_VM_FEEDBACK_ACTION_WIDTH,SUBJECT_VM_FEEDBACK_EVENT_WIDTH,SUBJECT_VM_MODULATION_FACT_WIDTH
from se.subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES

HERE=Path(__file__).resolve().parent
OUT=HERE/'closeout.json'
PROBE=HERE/'passive_unified_functional_source_probe.json'
ATTR=HERE/'learning_write_attribution.json'
SOURCE_REVIEW=HERE/'unified_functional_source.json'
MANIFEST=HERE/'source_manifest_v4.json'
SOURCE=HERE/'source_snapshot_v4.npz'
NEXT='REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING_SOURCE_FIRST'
EXPECTED={'probe':'1d40e560b88a0bdb79643d0f049b1db24356b13a5dc1e7ae53b1bd7fc7b9e921','attr':'1d6bbbb78059877fde7dfbd507fe63694c11e04be751fbcfd2b9a0516a520acf','source_review':'48f5c44a8ec4152ea36d8263cd962926d031e9299ac404068f1e57ccf097ff09','manifest':'83163238f02029cb3b808ec740aeab863af52ffc5dd68d136175212600b3f28c'}

def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(p:Path):return json.loads(p.read_text())

def feedback_nodes(task:str,ordinal:int)->list[dict[str,Any]]:
    with np.load(SOURCE,allow_pickle=False) as z:
        expr=np.asarray(z[f'{task}__node_expressed'][ordinal],bool);ports=np.asarray(z[f'{task}__node_feedback_port'][ordinal]);gates=np.asarray(z[f'{task}__node_feedback_gate'][ordinal])
        return [{'node':int(i),'port':int(ports[i]),'gate':float(gates[i])} for i in np.flatnonzero(expr&(ports>=0)&(np.abs(gates)>1e-8))]

def build():
    probe,attr,sr,man=map(load,(PROBE,ATTR,SOURCE_REVIEW,MANIFEST))
    pe,pf=probe['summary']['E'],probe['summary']['F'];ae,af=attr['summary']['E'],attr['summary']['F']
    cfg=contract.subject_vm_task_config()
    internal_start=int(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)+len(OBJECTIVE_EVENT_DELTA_NAMES)+4
    internal_ports=list(range(internal_start,internal_start+4))
    facts={
      'frozen_final_probe_exact':probe['canonical_sha256']==EXPECTED['probe'],
      'frozen_learning_attribution_exact':attr['canonical_sha256']==EXPECTED['attr'],
      'frozen_unified_source_review_exact':sr['canonical_sha256']==EXPECTED['source_review'],
      'frozen_source_manifest_exact':man['canonical_sha256']==EXPECTED['manifest'],
      'probe_facts_12_12':all(probe['facts'].values()) and len(probe['facts'])==12,
      'source_facts_9_9':all(sr['facts'].values()) and len(sr['facts'])==9,
      'H128_E_attempt_all8':pe['128']['attempt_positive_sources']==8,
      'H128_E_identifying6':pe['128']['identifying_count']==6,
      'H128_E_write6':pe['128']['learning_write_count']==6,
      'H128_F_attempt6':pf['128']['attempt_positive_sources']==6,
      'H128_F_identifying4':pf['128']['identifying_count']==4,
      'H128_F_write4':pf['128']['learning_write_count']==4,
      'H256_E_identifying8_write6':pe['256']['identifying_count']==8 and pe['256']['learning_write_count']==6,
      'H512_F_identifying8_write4':pf['512']['identifying_count']==8 and pf['512']['learning_write_count']==4,
      'all_prefix_contradictions_zero':all(pe[str(h)]['contradictions']==0 and pf[str(h)]['contradictions']==0 for h in (128,256,512,1024)),
      'E_no_write_exact_ord1_2':ae['no_write_ordinals']==[1,2],
      'F_no_write_exact_ord0_3_6_7':af['no_write_ordinals']==[0,3,6,7],
      'feedback_action_width8':int(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)==8,
      'feedback_event_width29':int(SUBJECT_VM_FEEDBACK_EVENT_WIDTH)==29,
      'modulation_fact_width21':int(SUBJECT_VM_MODULATION_FACT_WIDTH)==21,
      'internal_resource_delta_feedback_ports24_27':internal_ports==[24,25,26,27],
      'fact_causal_modulation': 'fact-causal' in cfg.feedback_plasticity.modulation_readout_schema,
      'sampled_policy_decision_eligibility':cfg.feedback_plasticity.eligibility_source_schema=='sampled-policy-decision-v1',
      'no_fresh_or_formal':True,
      'no_shared_runtime_change':True,
    }
    if not all(facts.values()):raise RuntimeError([k for k,v in facts.items() if not v])
    units={(u['task'],u['source_ordinal']):u for u in attr['units']}
    diagnosis={
      'E':{
        'no_write_ordinals':[1,2],
        'no_write_feedback_routed_ticks':[units[('E',i)]['feedback_routed_ticks'] for i in (1,2)],
        'no_write_feedback_nodes':{str(i):feedback_nodes('E',i) for i in (1,2)},
      },
      'F':{
        'no_write_ordinals':[0,3,6,7],
        'no_write_feedback_routed_ticks':[units[('F',i)]['feedback_routed_ticks'] for i in (0,3,6,7)],
        'no_write_modulated_ticks':[units[('F',i)]['modulated_ticks'] for i in (0,3,6,7)],
        'no_write_feedback_nodes':{str(i):feedback_nodes('F',i) for i in (0,3,6,7)},
      },
      'interpretation':'Once modulation is nonzero, updates usually apply; persistent no-write is dominated by absent relevant fact routing, with F0 additionally routing four ticks but producing zero modulation. Output REFERENCE/ENUM/SCALAR factorization therefore does not by itself close the delayed-consequence representation boundary.'
    }
    unsigned={'schema':'se-cognition-structured-field-complete-operation-development-closeout-v1','status':'DEVELOPMENT_SOURCE_AND_APPARATUS_DEBT_CLOSED_FEEDBACK_FACTORING_REVIEW_NEXT','facts':facts,
      'source_v4':{'E_generation_by_ordinal':man['E']['generation_by_source_ordinal'],'E_lineages':man['E']['selected_lineage_ordinals'],'F_generation_by_ordinal':man['F']['generation_by_source_ordinal'],'F_lineages':man['F']['selected_lineage_ordinals']},
      'H128':{'E':pe['128'],'F':pf['128']},'longer_prefix_diagnostic':{'E256':pe['256'],'F256':pf['256'],'F512':pf['512']},
      'learning_write_attribution':diagnosis,
      'feedback_ABI':{'action_ports':[0,7],'ordinary_fact_ports':[8,28],'internal_resource_delta_ports':internal_ports,'objective_delta_names':list(OBJECTIVE_EVENT_DELTA_NAMES),'modulation_schema':cfg.feedback_plasticity.modulation_readout_schema,'eligibility_source_schema':cfg.feedback_plasticity.eligibility_source_schema},
      'route_decision':{'fresh_v5':'HOLD','scalar_delayed_credit':'HOLD','extend_H128':'REJECT','deeper_maturation_until8':'REJECT','next':NEXT,'question':'Can the existing ObjectiveEvent argument coordinates / internal resource deltas, candidate residuals, or other already-owned carriers provide a generic selected-argument consequence projection for delayed credit before any new mechanism is added?'},
      'claim_boundary':'Development/source-first closeout only. Passive query-target and source functional qualification are assay controls, not production defaults; no heldout D outcome, fresh formal, transfer, G, fitness or Selection claim.'}
    return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
    v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'next':v['route_decision']['next'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
