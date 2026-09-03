from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_descendant_ancestry_fitness_v2')
TARGET=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2_formal/target.json'
RUNNER=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2_formal/run_panel.py'
BIRTH_RUNTIME=PROJECT/'src/se/runtime/birth_runtime.py'
ANCESTRY=PROJECT/'src/se/runtime/birth_ancestry.py'
OLD=PROJECT/'studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/run_panel.py'
JOINT_TEST=PROJECT/'tests/test_joint_reproduction_transaction.py'
HALT_CANONICAL='62bbee6476cb3b758ad996d4b6b3597d65cd5361c2e79844cba1fb4f3ff267d8'
HALT_FILE='ab56455a8aed1a2a98b854e807e2fe7a32b2e503d32b37234a1703cda79a076b'
TARGET_CANONICAL='8291621e2bbd820c46033c73cb3a1bc8dae359bf3946ef5ef2816e51390c6c89'
TARGET_FILE='9294ea123246e7f15d8cf20c433af13fff9666f7b92a9242365b78ddbf43e710'
RUNNER_FILE='7a0ad3f5a8d48ff69e371bc16d5fc59081819032d242e9fc841ee60a2c431e13'

def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(value:Any)->str:return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build()->dict[str,Any]:
    halt_path=ROOT/'halt_manifest.json'
    halt=json.loads(halt_path.read_text()); stored=halt.pop('manifest_canonical_sha256')
    if sha(halt_path)!=HALT_FILE or stored!=HALT_CANONICAL or canonical(halt)!=stored: raise ValueError('halt manifest identity drift')
    target=json.loads(TARGET.read_text())
    if sha(TARGET)!=TARGET_FILE or target.get('canonical_sha256')!=TARGET_CANONICAL: raise ValueError('target identity drift')
    if sha(RUNNER)!=RUNNER_FILE: raise ValueError('retired formal runner drift')
    br=BIRTH_RUNTIME.read_text(); ba=ANCESTRY.read_text(); runner=RUNNER.read_text(); old=OLD.read_text(); jt=JOINT_TEST.read_text()
    tokens={
      'stage_resets_endpoint_empty':'simulation.last_birth_ancestry_events = empty_birth_ancestry_events' in br,
      'runtime_endpoint_guard_exchange_or_parentage':('allocation.requests.genetic_parentage is not None' in br and 'REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA' in br),
      'materializer_single_parent_default':('parent_count = np.ones(count, dtype=np.uint8)' in ba and 'physical_parent_entities' in ba),
      'retired_v2_observer_unconditional_endpoint_compare':("endpoint=sim.last_birth_ancestry_events" in runner and "if endpoint.size!=event.size" in runner),
      'old_panel_endpoint_compare_is_conditional':('if sim.cfg.entities.reproduction_genetic_exchange_schema == PAIRING_ENABLED_SCHEMA:' in old),
      'joint_runtime_endpoint_two_parent_tested':('sim.last_birth_ancestry_events.genetic_parent_count.tolist() == [2]' in jt),
    }
    if not all(tokens.values()): raise ValueError(f'source token audit failed: {tokens}')
    return {
      'schema':'subjectevolution-joint-reproduction-ancestry-endpoint-scope-review-v1',
      'evidence_class':'SOURCE_FIRST_MECHANICAL_HALT_REPAIR_REVIEW',
      'classification':'MECHANICAL_ANALYSIS_MATERIALIZER_VS_RUNTIME_ENDPOINT_PUBLICATION_SCOPE_MISMATCH_STUDY_LOCAL_GUARD_REPAIR_ADMITTED',
      'simulation_runs':0,'simulation_step_calls':0,'partial_scientific_outcome_read':False,
      'halt':{'canonical_sha256':HALT_CANONICAL,'file_sha256':HALT_FILE,'started_source_count':16,'final_source_count':0,'partial_source_count':16,'seed_result_count':0,'assessment_exists':False,'failed_seed':411110,'411xxx_retired':True},
      'source_contract':{
        'stage_birth_allocation_resets_runtime_ancestry_endpoint_empty':True,
        'materializer_can_construct_single_parent_analysis_event_for_ordinary_birth':True,
        'runtime_publishes_ancestry_endpoint_only_when_exchange_enabled_or_explicit_genetic_parentage_present':True,
        'joint_explicit_parentage_runtime_endpoint_is_two_parent':True,
        'analysis_materializability_does_not_imply_runtime_endpoint_publication':True,
        'shared_runtime_bug':False,
      },
      'failure':{
        'retired_runner_compared_runtime_endpoint_for_every_nonempty_birth_batch':True,
        'independent_disabled_exchange_ordinary_birth_can_have_materialized_single_parent_event_while_runtime_endpoint_remains_empty':True,
        'failure_is_study_observer_false_parity_gate':True,
        'scientific_negative':False,
      },
      'admitted_repair':{
        'scope':'study-local-only',
        'always_materialize_birth_events_for_descendant_credit_analysis':True,
        'runtime_endpoint_parity_expected_guard':'exchange schema != disabled OR allocation.requests.genetic_parentage is not None',
        'when_runtime_endpoint_expected_compare_all_event_identity_and_parentage_arrays':True,
        'when_runtime_endpoint_not_expected_require_empty_endpoint':True,
        'shared_runtime_change':False,'scientific_estimand_change':False,'ecology_change':False,
        'historical_nonfresh_mechanical_preflight_required_before_new_freshness':True,
        'preflight_must_cover_ordinary_single_parent_endpoint_absence':True,
        'preflight_must_cover_explicit_joint_parentage_endpoint_parity':True,
      },
      'disposition':{
        '411xxx_resume_rerun_reassessment_authorized':False,
        'new_fresh_identity_before_preflight_authorized':False,
        'new_target_before_preflight_authorized':False,
        'next_component':'REPAIR_AND_PREFLIGHT_JOINT_REPRODUCTION_ANCESTRY_ENDPOINT_SCOPE_RUNNER_V3',
        'selection_qualification':False,'V7_authorized':False,
      },
      'source_sha256':{
        'birth_runtime.py':sha(BIRTH_RUNTIME),'birth_ancestry.py':sha(ANCESTRY),'retired_v2_formal_run_panel.py':sha(RUNNER),'old_reciprocal_v2_run_panel.py':sha(OLD),'test_joint_reproduction_transaction.py':sha(JOINT_TEST),
      },
      'source_token_audit':tokens,
      'claim_boundary':'Mechanical observer-scope disposition only. It does not interpret 411 partial science, alter production ancestry semantics, establish a joint-reproduction effect, or qualify Selection/V7.'
    }

def main()->None:
    out=build(); out['review_canonical_sha256']=canonical(out); path=STUDY/'review.json'
    if path.exists(): raise FileExistsError('review already exists')
    path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'classification':out['classification'],'review_canonical_sha256':out['review_canonical_sha256'],'file_sha256':sha(path),'simulation_runs':0},ensure_ascii=False))
if __name__=='__main__':main()
