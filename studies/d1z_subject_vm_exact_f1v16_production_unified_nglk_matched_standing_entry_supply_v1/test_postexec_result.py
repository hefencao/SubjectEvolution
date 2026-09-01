from pathlib import Path
import hashlib,json,subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1/result.json')

def test_v0460_raw_and_summary_are_exact():
    r=json.loads(RAW.read_text()); s=json.loads((HERE/'result_summary.json').read_text())
    assert r['canonical_sha256']=='e472cdd2f7adf2a64be6afef3d2700344df902f9292dae89d598ca57812dbaa9'
    assert hashlib.sha256(RAW.read_bytes()).hexdigest()=='0a1b2e6b954f8569c798459ca24e4a5dccc7e52b2eaa7bd5dc6b5940ce871fc7'
    assert s['final_generation_counts']=={'query_positive':94,'downstream_positive':9,'joint_positive':0}
    assert s['generation_counts']['1']=={'query_positive':27,'downstream_positive':1,'joint_positive':0,'edge_lt8':0}
    assert s['generation_counts']['2']=={'query_positive':60,'downstream_positive':5,'joint_positive':0,'edge_lt8':5}
    assert s['generation_counts']['3']=={'query_positive':94,'downstream_positive':9,'joint_positive':0,'edge_lt8':15}
    assert s['mate_structure_exact_copy_count']==2048 and s['independent_final_structures']==2048 and s['fixed_standing_mutation_births']==6144
    assert s['interpretation']['downstream_supply_observed'] is True and s['interpretation']['joint_supply_observed'] is False
    assert s['interpretation']['comparison_to_v0453']['causal_attribution_to_NGLK_authorized'] is False

def test_v0459_target_source_bytes_remain_exact_at_prereg_commit():
    t=json.loads((HERE/'target.json').read_text())
    assert t['canonical_sha256']=='eb708f157fe6f3d33fc0f9f5e175b2046bcf83fb579726d022da119aeaa5ad42'
    for item in t['source_identity']:
        got=subprocess.check_output(['git','show',f"a9df8a27:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(got).hexdigest()==item['sha256']
