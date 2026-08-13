from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any
from ..experiments.subject_vm_short_paired_study import _sha256_file, _write_json

ASSESSMENT_SCHEMA='se-subject-vm-heritable-value-interpretation-g1-assessment-v1'

def assess(target_path: str|Path, study_path: str|Path)->dict[str,Any]:
    tp=Path(target_path); sp=Path(study_path)
    target=json.loads(tp.read_text()); study=json.loads(sp.read_text())
    q=target['qualification']; expected=list(map(int,target['formal_seeds']))
    by={int(r['seed']):r for r in study['records']}
    if sorted(by)!=sorted(expected): raise ValueError('SG-11G1 formal seed set mismatch')
    rows=[]; qualified=0
    for seed in expected:
        r=by[seed]; pos=r['positive']; neg=r['negative']
        gates={
          'mutation_support': r['mutated_offspring']>=q['minimum_mutated_offspring'] and r['positive_offspring']>=q['minimum_positive_offspring'] and r['negative_offspring']>=q['minimum_negative_offspring'],
          'pre_probability_exact': abs(pos['pre_mean']-q['pre_correct_probability_expected'])<=q['pre_probability_abs_tolerance'] and abs(neg['pre_mean']-q['pre_correct_probability_expected'])<=q['pre_probability_abs_tolerance'],
          'positive_value_learning': pos['post_mean']>=q['positive_post_correct_probability_min'] and pos['gain_mean']>=q['positive_learning_gain_min'],
          'negative_value_anti_learning': neg['post_mean']<=q['negative_post_correct_probability_max'] and neg['gain_mean']<=q['negative_learning_gain_max'],
          'bidirectional_separation': pos['post_mean']-neg['post_mean']>=q['positive_minus_negative_post_probability_min'],
          'zero_gate_collapse': r['zero_gate_control_gain_abs_max']<=q['zero_gate_learning_gain_abs_max'],
          'gate_is_only_structural_treatment': r['structure_identical_outside_feedback_gate'] is True and r['birth_mutation_accounting']['port_mutations']==q['port_mutations_expected'],
          'subject_path_clean': all(r[k] is False for k in ('subject_path_uses_attribution_selector','subject_path_uses_a7_or_causal_resolver','subject_path_uses_candidate_credit_field')) and r['all_eight_actions_remain_in_policy_space'] is True,
        }
        ok=all(gates.values()); qualified+=int(ok)
        rows.append({'seed':seed,'qualified':ok,'gates':gates,'mutated_offspring':r['mutated_offspring'],'positive_offspring':r['positive_offspring'],'negative_offspring':r['negative_offspring'],'positive_gain':pos['gain_mean'],'negative_gain':neg['gain_mean'],'positive_post':pos['post_mean'],'negative_post':neg['post_mean']})
    ok=qualified>=q['minimum_qualified_sources']
    return {'schema':ASSESSMENT_SCHEMA,'status':'QUALIFIED-HERITABLE-BIDIRECTIONAL-VALUE-INTERPRETATION-SUBSTRATE' if ok else 'NOT-QUALIFIED-HERITABLE-BIDIRECTIONAL-VALUE-INTERPRETATION-SUBSTRATE','qualified':ok,'qualified_sources':qualified,'required_qualified_sources':q['minimum_qualified_sources'],'target_file':tp.name,'target_file_sha256':_sha256_file(tp),'study_file':sp.name,'study_file_sha256':_sha256_file(sp),'study_sha256':study['study_sha256'],'source_assessments':rows,'claim_scope':target['claim_scope'],'evolved_value_qualified':False,'catalytic_selection_qualified':False,'autonomous_attribution_qualified':False}

def main():
 p=argparse.ArgumentParser();p.add_argument('--target',required=True);p.add_argument('--study',required=True);p.add_argument('--output',required=True);a=p.parse_args();r=assess(a.target,a.study);_write_json(Path(a.output),r);print(json.dumps({'status':r['status'],'qualified_sources':r['qualified_sources']},ensure_ascii=False))
if __name__=='__main__':main()
