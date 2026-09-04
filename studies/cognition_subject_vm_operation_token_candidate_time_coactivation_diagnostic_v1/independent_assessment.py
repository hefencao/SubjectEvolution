from __future__ import annotations
import argparse,json
from pathlib import Path
from collections import Counter
from contract import ASSESSMENT_SCHEMA,FAMILIES,FAMILY_STAGES,RESULT_ROOT,SEEDS,csha,fsha,verify_target

def _largest(chain:list[tuple[str,int]])->dict:
 losses=[(chain[i][0]+'->'+chain[i+1][0],chain[i][1]-chain[i+1][1],i) for i in range(len(chain)-1)]
 name,loss,_=max(losses,key=lambda x:(x[1],-x[2]));return {'stage':name,'source_loss':int(loss),'adjacent_losses':{n:int(v) for n,v,_ in losses}}
def assess(*,target:Path,result_root:Path)->dict:
 info=verify_target(target)
 if result_root.resolve()!=RESULT_ROOT.resolve():raise ValueError('frozen result root required')
 out=result_root/'assessment.json'
 if out.exists():raise FileExistsError('assessment immutable')
 raw=json.loads((result_root/'raw.json').read_text());canon=raw.pop('canonical_sha256')
 if csha(raw)!=canon:raise RuntimeError('raw canonical drift')
 raw['canonical_sha256']=canon
 if raw['source_count']!=32 or raw['world_steps']!=8192:raise RuntimeError('raw completeness drift')
 fam={name:{} for name in FAMILIES};family_source_flags={}
 for name in FAMILIES:
  flags=[]
  for src in raw['sources']:
   m=src['aggregate']['families'][name];flags.append({stage:int(m.get(stage,0))>0 for stage in FAMILY_STAGES})
  family_source_flags[name]=flags;chain=[('all_sources',32)]+[(s,sum(int(f[s]) for f in flags)) for s in FAMILY_STAGES];fam[name]={'source_support':{k:v for k,v in chain},'dominant_loss':_largest(chain)}
 action_flags=family_source_flags['action'];cand=[int(src['aggregate']['candidate'].get('emitted',0))>0 for src in raw['sources']];action_chain=[('all_sources',32)]+[(s,sum(int(f[s]) for f in action_flags)) for s in FAMILY_STAGES]+[('candidate_emitted',sum(cand))]
 co={}
 for partner,key in [('entity','action_entity'),('argument','action_argument'),('relation','action_relation'),('item','action_item')]:
  overlap=0;same=0
  for i,src in enumerate(raw['sources']):
   if action_flags[i]['positive'] and family_source_flags[partner][i]['positive']:overlap+=1
   if int(src['aggregate']['coexpression'].get(key,0))>0:same+=1
  co[key]={'both_families_positive_somewhere_source_support':overlap,'same_activation_coexpression_source_support':same,'coexpression_source_loss':overlap-same}
 route=Counter()
 for src in raw['sources']:route.update({k:int(v) for k,v in src['aggregate'].get('route_accounting',{}).items()})
 primary=_largest(action_chain);stage=primary['stage'].upper().replace('->','_TO_')
 body={'schema':ASSESSMENT_SCHEMA,'target_sha256':info['target_sha256'],'raw_canonical_sha256':canon,'raw_file_sha256':fsha(result_root/'raw.json'),'source_count':32,'world_steps':8192,'primary_action_chain':{'source_support':{k:v for k,v in action_chain},'dominant_loss':primary},'family_stage_diagnostics':fam,'coexpression_diagnostics':co,'route_accounting_totals':dict(route),'row_totals_secondary_only':True,'no_pass_fail_threshold':True,'fresh426_used_as_causal_control':False,'selection_qualification':False,'V7_authorized':False,'classification':'DIAGNOSTIC_COMPLETE_ACTION_CHAIN_DOMINANT_LOSS_'+stage}
 body['canonical_sha256']=csha(body);out.write_text(json.dumps(body,ensure_ascii=False,indent=2)+'\n');return body

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--target',type=Path,required=True);ap.add_argument('--result-root',type=Path,required=True);ns=ap.parse_args();v=assess(target=ns.target,result_root=ns.result_root);print(json.dumps({'classification':v['classification'],'canonical_sha256':v['canonical_sha256'],'primary':v['primary_action_chain']['dominant_loss']}))
if __name__=='__main__':main()
