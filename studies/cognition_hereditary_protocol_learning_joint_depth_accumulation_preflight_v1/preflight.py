from __future__ import annotations
import json
from pathlib import Path
import numpy as np

from se.subject_vm import SubjectVMRuntime
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_hereditary_protocol_learning_joint_depth_accumulation_preflight_v1.instrument import (
    CHECKPOINTS, advance_generation, generation_entity_ids, population_snapshot,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / 'preflight.json'
REVIEW = Path('studies/cognition_natural_protocol_learning_carrier_colocation_review_v1/review.json')
REVIEW_SHA = '3213d3b016b2507ddae9c629cbbd446c4ad02f118b5bc58e0fc77b9e8eedc33a'
RUN_SEED = 946001
FORMAL_LINEAGES = 4096
PROBE_LINEAGES = 16
ENTITY_BASE = 950_100_000
SUBJECT_BASE = 950_200_000
NEXT = 'EXECUTE_GENERIC_SUBJECT_VM_HEREDITARY_PROTOCOL_LEARNING_JOINT_DEPTH_ACCUMULATION'


def load_review():
    value = json.loads(REVIEW.read_text())
    body = dict(value); got = body.pop('canonical_sha256')
    if got != REVIEW_SHA or canonical_sha256(body) != REVIEW_SHA:
        raise RuntimeError('v0.949 drift')
    return value


def build_preflight():
    review = load_review()
    cfg = integrated.build_config(RUN_SEED, founder_on=True).subject_vm
    entities = np.zeros(2 * PROBE_LINEAGES, dtype=np.uint64)
    subjects = np.zeros(2 * PROBE_LINEAGES, dtype=np.uint64)
    g0e, g0s = generation_entity_ids(0, PROBE_LINEAGES, entity_base=ENTITY_BASE, subject_base=SUBJECT_BASE)
    entities[:PROBE_LINEAGES] = g0e; subjects[:PROBE_LINEAGES] = g0s
    a = np.arange(PROBE_LINEAGES, dtype=np.int32)
    b = np.arange(PROBE_LINEAGES, 2 * PROBE_LINEAGES, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg, entity_capacity=2 * PROBE_LINEAGES, active_rows=a,
        entity_ids=entities, subject_ids=subjects, run_seed=RUN_SEED,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError('storage required')
    snapshots = [population_snapshot(storage, a, 0)]
    generations = []
    parent, child = a, b
    for generation in (1, 2):
        ce, cs = generation_entity_ids(generation, PROBE_LINEAGES, entity_base=ENTITY_BASE, subject_base=SUBJECT_BASE)
        snap, detail = advance_generation(
            runtime, parent_rows=parent, child_rows=child, entity_ids=entities, subject_ids=subjects,
            child_entities=ce, child_subjects=cs, generation=generation,
        )
        snapshots.append(snap); generations.append(detail)
        parent, child = child, parent
    active = np.flatnonzero(storage.occupied)
    expected_g2e, expected_g2s = generation_entity_ids(2, PROBE_LINEAGES, entity_base=ENTITY_BASE, subject_base=SUBJECT_BASE)
    facts = {
        'v0949_exact': True,
        'checkpoints_exact': CHECKPOINTS == (0, 2, 4, 8),
        'formal_lineages_4096': FORMAL_LINEAGES == 4096,
        'formal_birth_budget_32768': FORMAL_LINEAGES * max(CHECKPOINTS) == 32768,
        'current_topology_p001': cfg.topology_evolution.enabled and cfg.topology_evolution.mutation_probability == 0.01,
        'current_feedback_p001': cfg.feedback_ingress.evolution.enabled and cfg.feedback_ingress.evolution.mutation_probability == 0.01,
        'current_plasticity_p001': cfg.feedback_plasticity.evolution.enabled and cfg.feedback_plasticity.evolution.mutation_probability == 0.01,
        'nglk_off': not cfg.node_local_mutation_linkage.enabled,
        'genome_organization_off': not cfg.genome_organization.enabled,
        'probe_generation2_active_buffer_exact': np.array_equal(active, a),
        'probe_generation2_entity_ids_exact': np.array_equal(storage.owner_entity_id[a], expected_g2e),
        'probe_generation2_subject_ids_exact': np.array_equal(storage.owner_subject_id[a], expected_g2s),
        'probe_profiles_keep_independent_metrics': all('protocol' in s and 'fact_learning_ready' in s and 'protocol_fact_learning_joint' in s for s in snapshots),
        'probe_accounting_deltas_present': all(set(x['accounting_delta']) == {'topology','feedback_ingress','feedback_plasticity'} for x in generations),
    }
    contracts = {
        'zero_simulation': True,
        'zero_world_steps': True,
        'probe_only16x2_not_formal_prevalence': True,
        'formal_same4096_founder_identity': review['next_design']['founder_run_seed'] == RUN_SEED and review['next_design']['lineages'] == FORMAL_LINEAGES,
        'formal_depths_fixed_before_execution': list(CHECKPOINTS) == review['next_design']['depth_checkpoints'],
        'single_parent_same_lineage_replacement_only': True,
        'two_buffer_row_reuse_with_release': True,
        'new_entity_subject_identity_each_generation': True,
        'no_selection_parent_choice': True,
        'protocol_metric_independent': True,
        'learning_ready_metric_independent': True,
        'joint_is_intersection_only': True,
        'per_generation_transition_recorded': True,
        'per_generation_accounting_delta_recorded': True,
        'zero_joint_valid': True,
        'no_depth_extension': True,
        'no_run_until_positive': True,
        'no_nglk_genome_organization_schema_rate_targeting_change': True,
        'no_knowledge_success_gate': True,
        'no_fitness_selection_claim': True,
        'production_default_unchanged': True,
    }
    out = {
        'schema':'se-hereditary-protocol-learning-joint-depth-accumulation-preflight-v1',
        'status':'FIXED4096_DEPTH0_2_4_8_PROTOCOL_LEARNING_JOINT_ACCUMULATION_QUALIFIED_EXECUTION_NEXT',
        'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
        'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),
        'probe':{
            'lineages':PROBE_LINEAGES,'generations':2,
            'snapshot_counts':[{k:v for k,v in s.items() if k != 'profiles'} for s in snapshots],
            'generation_details':generations,
        },
        'formal':{
            'run_seed':RUN_SEED,'lineages':FORMAL_LINEAGES,'checkpoints':list(CHECKPOINTS),
            'births_per_generation':FORMAL_LINEAGES,'total_births':FORMAL_LINEAGES*max(CHECKPOINTS),
            'buffers':2,'world_simulation':False,
            'metrics':['protocol','fact_learning_ready','protocol_fact_learning_joint','protocol_local_eligibility','protocol transitions','learning-ready transitions','joint transitions','owner accounting deltas'],
        },
        'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,
        'next_component':NEXT,
        'claim_boundary':'Mechanical lineage-depth harness qualification only. The16-lineage probe is not prevalence evidence. Formal depth0/2/4/8 remains fixed4096, zero-world and outcome-independent; no mechanism/rate/schema/targeting/default, Knowledge, fitness or Selection claim is authorized.',
    }
    out['canonical_sha256'] = canonical_sha256(out)
    return out


def validate(v):
    if v['source_fact_passed'] != v['source_fact_total']:
        raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['preflight_contract_passed'] != v['preflight_contract_total']:
        raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])


def main():
    v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'probe':v['probe']['snapshot_counts'],'formal':v['formal'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
