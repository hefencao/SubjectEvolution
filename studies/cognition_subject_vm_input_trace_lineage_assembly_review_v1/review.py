from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RAW = Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_input_binding_operation_ecological_source_health_v1/raw.json')
SCHEMA = 'se-subject-vm-input-trace-lineage-assembly-source-review-v1'


def file_sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''): h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def require_text(path: str, snippets: tuple[str,...]) -> dict[str,Any]:
    p=PROJECT/path; text=p.read_text()
    missing=[s for s in snippets if s not in text]
    if missing: raise RuntimeError(f'{path} missing expected source contract: {missing}')
    return {'path':path,'sha256':file_sha256(p),'snippets_verified':list(snippets)}


def build_review() -> dict[str,Any]:
    raw=json.loads(RAW.read_text())
    trace=op=both=0; trace_sources=set(); op_sources=set(); both_sources=set(); by_generation={}
    for src in raw['sources']:
        seed=int(src['source_seed'])
        for r in src['records']:
            t=int(r['node_trace_mutations'])>0
            o=bool(r['input_operation_gate_activity'])
            g=int(r['generation'])
            b=by_generation.setdefault(str(g),{'births':0,'trace_mutation_births':0,'input_operation_births':0,'same_birth_input_plus_trace':0})
            b['births']+=1; b['trace_mutation_births']+=int(t); b['input_operation_births']+=int(o); b['same_birth_input_plus_trace']+=int(t and o)
            trace+=int(t); op+=int(o); both+=int(t and o)
            if t: trace_sources.add(seed)
            if o: op_sources.add(seed)
            if t and o: both_sources.add(seed)

    # The fresh neutral schedule is shallow: 140 lineages get 3 births, the rest 2.
    three_depth=12*5 + 20*4
    two_depth=32*24-three_depth

    sources={
        'activation': require_text('src/se/subject_vm/activation.py',(
            'input_contribution = input_gate * input_value',
            'storage.edge_target[row] == node',
            'source_value = (',
            'current[source] if delay == 0 else previous[source]',
            'tokens[batch_index, port] += np.float32(',
            'storage.node_state[row, expressed, 0] = current[expressed].astype(np.float32)',
        )),
        'recombination': require_text('src/se/subject_vm/recombination.py',(
            'node_origins = fixed_locus_origin_mask(',
            'names=child_storage.node_structural_array_names()',
            'origins=node_origins',
        )),
        'storage': require_text('src/se/subject_vm/storage.py',(
            '"node_input_port"', '"node_input_gate"', '"node_trace_port"', '"node_trace_gate"',
            '"""Heritable whole-node allele fields in stable locus order."""',
        )),
        'nglk': require_text('src/se/subject_vm/lifecycle.py',(
            'Select one role-neutral expressed-node host for this child birth.',
            'linked_node_host=linked_host',
        )),
        'f1_scaffold': require_text('src/se/experiments/catalytic_feedback_network_incubation_f1.py',(
            'A role-neutral eight-node/eight-edge scaffold is reused only as study standing',
            'Before ecological selection, each founder lineage undergoes three',
        )),
    }

    review: dict[str,Any]={
        'schema':SCHEMA,
        'evidence_class':'SOURCE_FIRST_ARCHITECTURE_REVIEW',
        'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
        'frozen423_sidecar':{
            'raw_sha256':file_sha256(RAW),
            'trace_mutation_births':trace,
            'input_operation_births':op,
            'same_birth_input_plus_trace_births':both,
            'trace_source_support':len(trace_sources),
            'input_operation_source_support':len(op_sources),
            'same_birth_input_plus_trace_source_support':len(both_sources),
            'same_birth_input_plus_trace_support_seeds':sorted(both_sources),
            'by_generation':by_generation,
            'interpretation':'NGLK guarantees same-birth node-local mutations use one linked host, so generic input+trace host colocation is already observed and is not the missing owner.',
        },
        'lineage_geometry':{
            'sources':32,'lineages_per_source':24,'total_lineages':768,
            'two_birth_lineages':two_depth,'three_birth_lineages':three_depth,'maximum_birth_depth':3,
            'nglk_host_is_selected_per_child_birth_not_persistent_across_generations':True,
        },
        'heredity_geometry':{
            'node_recombination_origin_mask_is_per_node':True,
            'whole_node_structural_arrays_share_one_parent_origin_per_node':True,
            'input_and_trace_cannot_be_recombined_from_different_parents_within_one_node':True,
            'already_colocated_input_trace_node_can_be_preserved_by_recombination':True,
        },
        'functional_graph_contract':{
            'same_node_input_trace_required':False,
            'node_input_enters_local_accumulator':True,
            'incoming_edges_add_source_state_to_target_accumulator':True,
            'delay_zero_uses_current_source_state':True,
            'positive_delay_uses_previous_source_state':True,
            'node_state_persists_across_activations':True,
            'trace_projects_final_current_node_state':True,
            'therefore_cross_node_and_cross_tick_input_to_trace_paths_are_valid':True,
        },
        'carrier_boundary':{
            'v0565_eight_node_carrier_is_a_neutral_study_fixture':True,
            'production_f1_eight_node_scaffold_is_study_standing_variation_not_unassisted_natural_founder':True,
            'do_not_infer_natural_functional_prevalence_from_carrier_connectivity':True,
        },
        'source_contracts':sources,
        'decision':{
            'direct_same_host_matching_motif_as_primary_gate':False,
            'lineage_depth_expansion_to_obtain_direct_motif':False,
            'repeat_fresh_generic_supply_panel':False,
            'functional_input_to_trace_causal_transfer_assay_preflight_authorized':True,
            'assay_must_accept_any_legal_graph_path':True,
            'assay_must_include_wrong_input_and_slot_permutation_controls':True,
            'assay_must_distinguish_same_tick_delay0_and_cross_tick_delayed_paths':True,
            'next_p0':'PREFLIGHT_GENERIC_SUBJECT_VM_INPUT_TO_TRACE_CAUSAL_TRANSFER_ASSAY',
            'selection_qualification':False,'V7_authorized':False,
        },
        'classification':'DIRECT_MATCHING_MOTIF_NOT_FUNCTIONALLY_REQUIRED_GENERIC_SAME_HOST_ASSEMBLY_OBSERVED_CAUSAL_TRANSFER_ASSAY_PREFLIGHT_NEXT',
    }
    review['canonical_sha256']=canonical_sha256(review)
    return review


def main()->None:
    r=build_review(); (STUDY/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'canonical_sha256':r['canonical_sha256'],'classification':r['classification']},ensure_ascii=False))

if __name__=='__main__': main()
