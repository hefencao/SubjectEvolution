from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.knowledge.epistemic_packet import WIRE_BYTES
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

HERE = Path(__file__).resolve().parent
PREFLIGHT = Path('studies/knowledge_first_newborn_energy_outflow_ledger_observer_preflight_v1/preflight.json')
PREFLIGHT_SHA = '11a1955f8b4bb6f9a654cca573d2ab4a2c6439805176487e4628a107ad541efb'
CLASSIFICATION = 'FIRST_NEWBORN_LEVEL2_OWNER_TAXONOMY_INCOMPLETE_PACKET_RX_AND_OBJECT_ECOLOGY_SEAMS_MUST_BE_ADDED_BEFORE_FRESH'
NEXT = 'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_OUTFLOW_OWNER_LEDGER_REFINEMENT'


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def build_review() -> dict[str, Any]:
    preflight = json.loads(PREFLIGHT.read_text())
    cfg = cfg_for(5204, f1.Parameters())
    epistemic_source = Path('src/se/knowledge/epistemic.py').read_text()
    signalling_source = Path('src/se/runtime/signalling.py').read_text()
    sim_source = Path('src/se/runtime/sim.py').read_text()
    interaction_source = Path('src/se/runtime/subject_object_interaction.py').read_text()
    custody_source = Path('src/se/env/object_custody.py').read_text()
    metabolism_source = Path('src/se/runtime/resource_metabolism.py').read_text()
    embodied_source = Path('src/se/runtime/embodied.py').read_text()

    packet_receive_cost = float(cfg.knowledge.epistemic_packet.receive_energy_per_byte) * int(WIRE_BYTES)
    packet_send_cost = float(cfg.knowledge.epistemic_packet.send_base_energy_cost) + (
        float(cfg.knowledge.epistemic_packet.send_energy_per_byte) * int(WIRE_BYTES)
    )
    dev = {int(row['seed']): row for row in preflight['development_results']}
    r5204 = float(dev[5204]['sums']['unattributed_effective_outflow'])
    r5205 = float(dev[5205]['sums']['unattributed_effective_outflow'])

    facts = {
        'v0697_preflight_exact': preflight['canonical_sha256'] == PREFLIGHT_SHA,
        'v0697_level1_closed': preflight['mechanical_contract_passed'] == preflight['mechanical_contract_total'] == 21,
        'packet_wire_bytes_exact64': int(WIRE_BYTES) == 64,
        'packet_receive_cost_exact0p64': abs(packet_receive_cost - 0.64) < 1e-12,
        'packet_sender_cost_exact1p14': abs(packet_send_cost - 1.14) < 1e-12,
        'packet_receive_debits_receiver_energy': 'energy_values[world_row] = np.float32' in epistemic_source and 'stats.receiver_energy += receive_cost' in epistemic_source,
        'packet_receive_occurs_before_policy': sim_source.find('receive_epistemic_packets(') < sim_source.find('subject_vm_potentials = subject_vm_action_potentials('),
        'v0697_signal_wrapper_covers_sender_side': 'simulation.knowledge.last_epistemic_sender_energy += cost' in signalling_source,
        'v0697_did_not_attribute_packet_receive': 'packet' not in ' '.join(dev[5204]['sums'].keys()).lower(),
        'object_interaction_energy_nonzero': abs(float(cfg.environment.environment_subject_object_energy_cost_per_material_unit) - 0.02) < 1e-12,
        'object_interaction_debits_per_subject': 'entities.energy[int(row)] = np.float32' in interaction_source and 'energy_cost[rows_for_subject].sum()' in interaction_source,
        'custody_transition_energy_nonzero': abs(float(cfg.environment.environment_object_custody_transition_energy_cost) - 0.005) < 1e-12,
        'custody_transition_debits_actor': 'entities.energy[actor] = np.float32(float(entities.energy[actor]) - attempt_cost)' in custody_source,
        'contained_maintenance_energy_nonzero': abs(float(cfg.environment.environment_object_contained_maintenance_energy_cost) - 0.02) < 1e-12,
        'contained_maintenance_debits_carrier': 'entities.energy[row] = np.float32(max(available - paid, 0.0))' in custody_source,
        'object_costs_occur_outside_central_bundle': sim_source.find('_settle_subject_object_custody_actions(') < sim_source.find('cost = float(cfg.entities.maintenance_cost)') and sim_source.find('_settle_endogenous_subject_object_intents(') < sim_source.find('cost = float(cfg.entities.maintenance_cost)'),
        'resource_processing_energy_zero': all(abs(float(x)) < 1e-12 for x in cfg.physiology.resource_processing_energy_per_unit),
        'harvest_contest_energy_zero': abs(float(cfg.entities.resource_contest_energy_cost_per_pressure)) < 1e-12,
        'working_memory_disabled': not bool(cfg.knowledge.working_memory_enabled),
        'routing_cost_disabled': not bool(cfg.knowledge.routing_cost_enabled),
        'knowledge_learning_disabled': not bool(cfg.knowledge.learning_enabled),
        'knowledge_maintenance_zero': abs(float(cfg.knowledge.maintenance_energy_per_byte)) < 1e-12,
        'differentiation_disabled': not bool(cfg.differentiation.enabled),
        'embodied_repair_energy_zero': abs(float(cfg.functional_modules.repair_energy_per_material)) < 1e-12 and 'repair_energy = used * energy_per_material' in embodied_source,
        'v0697_seed5204_residual_can_fit_one_packet': r5204 + 1e-12 >= packet_receive_cost and r5204 < 2.0 * packet_receive_cost,
        'v0697_seed5205_residual_too_small_for_one_packet': r5205 + 1e-12 < packet_receive_cost,
    }

    diagnostic = {
        'v0697_seed5204_unattributed': r5204,
        'v0697_seed5205_unattributed': r5205,
        'packet_receive_cost_per_accepted_packet': packet_receive_cost,
        'packet_sender_cost_per_emitted_packet': packet_send_cost,
        'seed5204_residual_after_hypothetical_one_packet': r5204 - packet_receive_cost,
        'seed5204_fraction_explained_by_hypothetical_one_packet': packet_receive_cost / r5204,
        'seed5205_packet_receive_upper_bound_from_residual': 0,
        'interpretation': 'The arithmetic makes packet reception a high-information omitted owner for 5204, but the review does not infer that a packet was actually accepted. A development-only per-source ledger refinement must measure it directly.',
    }

    owner_audit = {
        'already_covered': [
            'signal including sender-side epistemic packet cost and projection costs',
            'outgoing SHARE actual',
            'central operating bundle including base/movement/load/functional-maintenance/SubjectVM/readback/resource-sensing/terrain',
            'physiology settlement',
            'SubjectVM association',
        ],
        'enabled_missing_high_information': [
            'accepted epistemic packet receiver debit',
            'subject-object material interaction debit',
            'object-custody transition attempt debit',
            'contained-object maintenance debit',
        ],
        'present_but_zero_or_disabled_here': [
            'resource-metabolism processing energy',
            'harvest-contest energy',
            'working-memory energy',
            'knowledge routing/legacy transfer/maintenance energy',
            'differentiation capacity energy',
            'embodied material-repair energy',
        ],
        'required_refinement': 'Add exact study-local per-source packet-receive and object-ecology debit bundles while preserving Level1 authority and explicit residual. Do not add shared instrumentation unless the refined residual remains material.',
    }

    contracts = {
        'zero_simulation_review': True,
        'fresh656_never_rerun': True,
        'level1_authority_preserved': True,
        'v0697_level2_not_rejected_as_incorrect': True,
        'v0697_level2_rejected_as_incomplete_for_fresh_owner_attribution': True,
        'packet_receive_not_inferred_from_arithmetic_only': True,
        'object_ecology_not_assumed_causal_before_measurement': True,
        'zero_cost_paths_excluded_from_current_explanation': True,
        'no_energy_parameter_tuning': True,
        'no_readback_parameter_tuning': True,
        'no_shared_runtime_instrumentation_yet': True,
        'development_refinement_next': True,
    }

    result = {
        'schema': 'se-first-newborn-energy-outflow-owner-information-value-review-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(v) for v in facts.values()),
        'source_fact_total': len(facts),
        'diagnostic_arithmetic': diagnostic,
        'owner_audit': owner_audit,
        'review_contracts': contracts,
        'review_contract_passed': sum(bool(v) for v in contracts.values()),
        'review_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'simulation_step_calls': 0,
        'shared_runtime_change': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed', 'source_fact_total', 'diagnostic_arithmetic', 'owner_audit',
        'review_contract_passed', 'review_contract_total', 'classification', 'next_component', 'canonical_sha256'
    )}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
