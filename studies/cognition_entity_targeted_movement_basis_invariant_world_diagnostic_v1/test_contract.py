from __future__ import annotations
import json
from pathlib import Path
import pytest
import contract
import pipeline
import run_panel
import independent_assessment


def test_fresh_identity_audit_and_reserved_ranges_are_exact():
    a=json.loads((contract.STUDY/'fresh_identity_audit.json').read_text());assert a['candidate_seed_range']==[426101,426132] and a['standing_entity_id_range']==[426400001,426402304] and a['standing_subject_id_range']==[426500001,426502304]
    assert all(a[k]==0 for k in ('git_text_collision_count','git_path_collision_count','external_bounded_text_collision_count','external_path_collision_count'));assert a['first_clean_family'] and not a['later_family_search_performed']
    assert pipeline.standing_identity(0,1,0)==(426400001,426500001);assert pipeline.standing_identity(31,3,23)==(426402304,426502304)

def test_current_world_profile_and_budget_are_frozen():
    c=pipeline.world_config(426101,1);assert len(pipeline.subject_vm_input_port_names(c.subject_vm.activation))==462 and c.subject_vm.trace.token_width==24
    assert c.subject_vm.topology_evolution.mutation_probability==0.01 and pipeline.subject_vm_profile('standing').topology_evolution.mutation_probability==0.75
    assert contract.SEEDS==tuple(range(426101,426133)) and contract.WORLD_STEPS==1024 and contract.MAX_WORLD_STEPS==32768

def test_sidecar_and_raw_assessment_contract_are_nongating():
    u=contract.unsigned_target();s=u['basis_invariant_sidecar'];assert s['sample_limit_per_source']==24 and s['maximum_panel_endpoints']==768 and s['carrier_shape']==[4,192] and s['pass_fail_threshold'] is None and s['cannot_redefine_primary'];assert u['raw_computes_basis_rank'] is False and u['raw_scientific_assessment_performed'] is False

def test_all_target_source_paths_exist_before_freeze():
    missing=[p for p in contract.SOURCE_PATHS if not (contract.PROJECT/p).is_file()];assert not missing

def test_result_and_log_roots_are_absent_before_execution():
    assert not contract.RESULT_ROOT.exists() and not contract.LOG_ROOT.exists()

def test_target_after_freeze_or_skip():
    target=contract.STUDY/'target.json'
    if not target.exists():pytest.skip('immutable target not frozen yet')
    info=contract.verify_target(target);assert info['source_identity_count']==len(contract.SOURCE_PATHS)


def test_frozen_runner_and_assessor_modules_import_without_execution():
    assert callable(run_panel.launch_panel) and callable(independent_assessment.assess)
