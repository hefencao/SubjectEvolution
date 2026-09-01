from pathlib import Path
import hashlib,json,subprocess
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
RAW=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_production_f1_nglk_ecological_bridge_opportunity_v1/result.json')

def test_raw_result_and_tracked_summary_are_exact_zero_bridge():
    r=json.loads(RAW.read_text()); s=json.loads((HERE/'result_summary.json').read_text())
    assert r['canonical_sha256']=='4de27133bc4c25bb02afa2e693d188911ab963a486859a630a888df9d797b04a'
    assert hashlib.sha256(RAW.read_bytes()).hexdigest()=='5293a64937729d527f50d4d6306e2a6dffb978629a7c5ed1aac7526124d3440f'
    assert r['total_fixed_ecological_birth_opportunities']==37698 and r['all_fixed_opportunities_executed'] is True
    assert r['birth_counts']=={'query':1752,'downstream':164,'joint':0,'de_novo_joint':0} and r['sources_with_joint_birth']==0
    assert r['final_physical_lineages']=={'query':192,'downstream':18,'joint':0}
    assert s['initial_physical_lineages']=={'query':188,'downstream':18,'joint':0} and s['final_physical_lineages']=={'query':192,'downstream':18,'joint':0}
    assert s['transition_counts']=={'q0d0j0->q0d0j0':35781,'q0d0j0->q1d0j0':5,'q0d1j0->q0d1j0':164,'q1d0j0->q0d0j0':1,'q1d0j0->q1d0j0':1747}

def test_mutation_activity_is_nonzero_but_no_bridge_and_prereg_source_was_exact():
    s=json.loads((HERE/'result_summary.json').read_text())
    assert s['topology_mutation_totals']['inherited_births']==37698 and s['topology_mutation_totals']['mutated_births']==373 and s['topology_mutation_totals']['node_trace_mutations']==247 and s['topology_mutation_totals']['node_modulation_mutations']==260
    assert s['feedback_ingress_mutation_totals']['mutated_births']==253 and s['feedback_plasticity_mutation_totals']['mutated_births']==265
    assert s['NGLK_totals']['enabled_births']==s['NGLK_totals']['linked_host_births']==37698 and s['NGLK_totals']['empty_expressed_births']==0
    assert s['interpretation']['ecological_bridge_joint_observed'] is s['interpretation']['selection_supply_qualified'] is False
    t=json.loads((HERE/'target.json').read_text())
    for item in t['source_identity']:
        got=subprocess.check_output(['git','show',f"35333b53:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(got).hexdigest()==item['sha256'],item['path']
