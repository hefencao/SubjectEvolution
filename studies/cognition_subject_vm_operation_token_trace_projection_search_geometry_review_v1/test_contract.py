import json,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent;V=json.loads((H/'review.json').read_text())
def c(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_identity():assert c({k:v for k,v in V.items() if k!='canonical_sha256'})==V['canonical_sha256']
def test_abi():
 a=V['consumer_abi'];assert (a['trace_width'],a['mutation_choice_count_including_disabled'],a['assigned_coordinate_count'],a['spare_coordinate_count'])==(24,25,22,2);assert a['all_consumer_families_disjoint'] is True
def test_uniform_geometry():
 g=V['uniform_trace_mutation_geometry'];assert g['per_active_coordinate_conditional_mass']==0.04;assert g['disabled_conditional_mass']==0.04;assert g['full_coordinate_permutation_symmetry'] is True;assert g['one_coordinate_width_expansion_dilution_fraction']<0.04
def test_no_structural_anticoincidence_claim():
 s=V['fresh426_frozen_sidecars'];assert s['structural_move_and_external_endpoints']==8;assert s['observed_to_independent_expected_ratio']>1.0;assert s['candidate_time_structure_persisted'] is False
def test_mechanism_not_admitted():
 m=V['mechanism_review'];assert m['general_trace_width_dilution_gap_supported'] is False;assert m['family_factorized_trace_sampler_authorized'] is False;assert m['rate_or_generation_tuning_authorized'] is False;assert m['standing_scaffold_repair_authorized'] is False
def test_observer_next():
 o=V['existing_observation_authority'];assert o['runtime_contribution_trace_rows_available'] and o['simulation_activation_contribution_trace_writer_available'];assert o['token_projection_contributions_already_serialized'] is False;assert o['shared_runtime_change_required_for_preflight'] is False;assert V['next_p0']=='PREFLIGHT_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_OBSERVER'
