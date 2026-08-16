from pathlib import Path
import json
from se.experiments import catalytic_hidden_aperiodic_plasticity_trait_cross_garden_sg52 as e

def test_sg52e_cross_panel_is_exact_swap_and_no_selection():
    p=e.Parameters(); p.validate()
    assert p.sources == ((52201,52302),(52202,52301))
    a=e.route_audit()
    assert a['new_mutation_generated'] is False
    assert a['variant_filtering'] is False
    assert a['selection_or_fitness_tested'] is False
    assert a['common_garden_trait_is_fitness'] is False

def test_sg52e_frozen_diagonal_report_sha_and_structure_panel():
    project=Path(__file__).resolve().parents[1]
    r=e.load_diagonal_report(project)
    idx=e._diagonal_index(r)
    assert len(idx)==16
    assert {k[0] for k in idx}=={52201,52202}
    assert all(len(str(v['structure_sha256']))==64 for v in idx.values())

def test_sg52e_report_is_diagnostic_only(tmp_path):
    # Build lightweight synthetic cross records from the frozen diagonal identities;
    # assembler semantics, not the heavy F1 world, are tested here.
    project=Path(__file__).resolve().parents[1]
    diagonal=e._diagonal_index(e.load_diagonal_report(project))
    rd=tmp_path/'records'; rd.mkdir()
    for source,cross_eval in e.Parameters().sources:
        for v in range(8):
            d=diagonal[(source,v)]
            row={
              'schema':e.RECORD_SCHEMA,'source_seed':source,'variant':v,
              'cross_evaluation_seed':cross_eval,'structure_sha256':d['structure_sha256'],
              'diagonal_mechanism_healthy':bool(d['mechanism_healthy']),
              'cross_mechanism_healthy':False,
              'diagonal_contrast':d['contrast'],'cross_contrast':None,
              'comparable_across_gardens':False,'persistent_beneficial':False,
              'persistent_harmful':False,'sign_flip':False,
              'cross_raw_sg52d_record':{'beneficial_retained_plasticity':False},
            }
            (rd/f'{source}__v{v}.json').write_text(json.dumps(row))
    out=tmp_path/'report.json'
    r=e.assemble_development(project=project,record_dir=rd,output=out)
    assert r['record_count']==16
    assert r['diagnostic_only'] is True
    assert r['selection_authorized_by_this_report'] is False
