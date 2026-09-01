from __future__ import annotations
import json,os,tempfile
from pathlib import Path
import contract as C

def main()->None:
    C.RESULT_ROOT.mkdir(parents=True,exist_ok=False)
    reports=[C.run_source(int(s)) for s in C.SOURCES]
    payload={'schema':C.RESULT_SCHEMA,'target_identity':json.loads((C.STUDY/'target.json').read_text())['canonical_sha256'],'source_count':8,'physical_founders':4096,'independent_final_structures':2048,'fixed_standing_mutation_births':6144,'sources':reports,
      'final_generation_counts':{k:sum(int(r['final_generation'][k]) for r in reports) for k in ('query_positive','downstream_positive','joint_positive')},
      'mate_structure_exact_copy_count':sum(int(r['mate_structure_exact_copy_count']) for r in reports),'simulation_runs':0,'simulation_step_calls':0,'fitness_or_selection_parent_choice':False}
    unsigned=dict(payload);payload['canonical_sha256']=C.canonical_sha256(unsigned)
    fd,tmp=tempfile.mkstemp(prefix='.result.',suffix='.json',dir=C.RESULT_ROOT);os.close(fd);Path(tmp).write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+'\n');os.replace(tmp,C.RESULT_ROOT/'result.json')
if __name__=='__main__': main()
