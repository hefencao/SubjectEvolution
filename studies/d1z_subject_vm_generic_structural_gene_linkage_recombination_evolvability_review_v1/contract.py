from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def _json(p): return json.loads(Path(p).read_text())
def canonical(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def verify():
 a=_json(HERE/'source_audit.json'); u=dict(a); got=u.pop('summary_sha256'); assert got==canonical(u)
 assert a['current_inheritance']['birth_request_parent_count']==1 and a['current_inheritance']['cross_parent_recombination_abi_present'] is False
 assert a['current_inheritance']['structural_arrays_inherited_together'] is True and a['current_inheritance']['formation_hosts_independently_selected_across_mutation_families'] is True
 g=a['independent_host_geometry']; assert g['two_field_same_host_probability']==1/8 and g['two_independent_pair_colocations_probability']==1/64
 assert abs(g['v0454_observed_reader_to_local_locus_fraction']-(4/36))<1e-15
 c=a['candidate_review']; assert c['generic_node_local_mutation_host_linkage']['verdict']=='ADMIT_ENGINEERING' and c['cross_parent_recombination_now']['verdict']==c['latent_ownership_now']['verdict']=='DEFER'
 m=a['admitted_mechanism_contract']; assert m['default_enabled'] is m['second_parent_or_crossover'] is m['latent_ownership'] is m['source_or_query_semantics'] is False
 assert m['owner_gate_probabilities_unchanged'] is m['field_gate_probabilities_unchanged'] is m['mutation_value_streams_unchanged'] is m['individual_host_marginal_uniform_unchanged'] is True
 assert m['node_expression_probability_must_be_zero_when_enabled'] is m['feedback_plasticity_FPLA_namespace_preserved'] is m['default_off_exact_parity_required'] is m['shared_runtime_version_advance_required'] is m['full_validation_required'] is True
 life=(ROOT/'src/se/evolution/lifecycle.py').read_text(); state=(ROOT/'src/se/runtime/state.py').read_text(); svm=(ROOT/'src/se/subject_vm/lifecycle.py').read_text(); storage=(ROOT/'src/se/subject_vm/storage.py').read_text()
 assert 'parent_indices: np.ndarray' in life and 'second_parent' not in life
 assert 'self.genotype[parents, trait]' in state
 assert 'storage.inherit_structure(parents, children' in svm
 assert 'for name in self.structural_array_names()' in storage
 return True
