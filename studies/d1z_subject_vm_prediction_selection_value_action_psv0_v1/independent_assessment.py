from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

A = 0
B = 1


def sha(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


def main():
    p = argparse.ArgumentParser(); p.add_argument('--project', default='.'); p.add_argument('--target', required=True); p.add_argument('--input-root', required=True); p.add_argument('--output', required=True); a = p.parse_args()
    project = Path(a.project).resolve(); t = json.loads(Path(a.target).read_text(encoding='utf-8')); par = t['parameters']; fixture = json.loads((project / t['carrier_fixture']).read_text(encoding='utf-8'))
    if hashlib.sha256((project / t['carrier_fixture']).read_bytes()).hexdigest() != t['carrier_fixture_sha256']: raise ValueError('PRED-SV0 frozen carrier fixture SHA mismatch')
    failed = []; records = []
    for source_index, seed in enumerate(t['development_seeds']):
        r = json.loads((Path(a.input_root) / f'seed_{seed}.json').read_text(encoding='utf-8')); digest = r.pop('record_sha256')
        if sha(r) != digest: raise ValueError(f'PRED-SV0 raw record SHA mismatch {seed}')
        r['record_sha256'] = digest; source = fixture['sources'][source_index]; population = source['final_population']; carriers = r['carriers']
        fixture_identity = len(carriers) == len(population) and all(
            int(c['population_index']) == int(f['population_index'])
            and int(c['entity_id']) == int(f['entity_id'])
            and int(c['subject_id']) == int(f['lineage_subject_id'])
            and int(c['generation']) == int(f['generation'])
            and c['hereditary_readout_vector_sha256'] == f['hereditary_readout_vector_sha256']
            and float(c['carrier_gate']) == float(f['resource0_hereditary_modulation_gate'])
            for c, f in zip(carriers, population)
        )
        per_carrier = True; reciprocal = True; signflip = True; controls = True; policy_owner = True; live_exact = True
        for c in carriers:
            gate = float(c['carrier_gate']); sign = 1.0 if gate > 0 else -1.0 if gate < 0 else 0.0
            for name, expected_rec in (('a0_plus', (1.0, -1.0)), ('a1_plus', (-1.0, 1.0))):
                rc = c['recodings'][name]; intact = rc['intact']; sf = rc['carrier_sign_flip']; zero = rc['all_zero_carrier']; cut = rc['output_cut']; swap = rc['candidate_port_swap']
                expected_scores = (sign * expected_rec[0], sign * expected_rec[1])
                scores = intact['interpretation']; pots = np.asarray(intact['action_potentials'], float); expected_p = np.zeros(8); expected_p[A] = expected_scores[0] * par['output_gate']; expected_p[B] = expected_scores[1] * par['output_gate']
                per_carrier &= abs(scores[A]-expected_scores[0]) <= par['interpretation_abs_error_max'] and abs(scores[B]-expected_scores[1]) <= par['interpretation_abs_error_max'] and np.max(np.abs(pots-expected_p)) <= par['logit_abs_error_max']
                if sign != 0:
                    margin = float(intact['policy']['categorical_probabilities'][A]) - float(intact['policy']['categorical_probabilities'][B])
                    reciprocal &= (np.sign(margin) == (sign if name == 'a0_plus' else -sign))
                sfa = np.asarray(sf['policy']['categorical_probabilities'], float); ia = np.asarray(intact['policy']['categorical_probabilities'], float)
                signflip &= abs(sfa[A]-ia[B]) <= par['logit_abs_error_max'] and abs(sfa[B]-ia[A]) <= par['logit_abs_error_max']
                controls &= np.max(np.abs(np.asarray(cut['action_potentials'], float))) <= par['cut_abs_max'] and abs(float(zero['policy']['categorical_probabilities'][A])-float(zero['policy']['categorical_probabilities'][B])) <= par['cut_abs_max'] and abs(float(swap['action_potentials'][A])-float(intact['action_potentials'][B])) <= par['logit_abs_error_max'] and abs(float(swap['action_potentials'][B])-float(intact['action_potentials'][A])) <= par['logit_abs_error_max']
                for arm in (intact, sf, zero, cut, swap):
                    policy = arm['policy']; policy_owner &= np.max(np.abs(np.asarray(policy['subject_vm_logits'], float)-np.asarray(arm['action_potentials'], float))) <= par['logit_abs_error_max'] and np.count_nonzero(np.asarray(policy['genetic_logits'], float)) == 0 and np.count_nonzero(np.asarray(policy['knowledge_logits'], float)) == 0
                    live_exact &= arm['interpretation_live_before'] == arm['interpretation_live_after'] and arm['route_live_before'] == arm['route_live_after']
        margins = r['source_margins']; source_preference = margins['a0_plus']['intact_mean'] >= par['source_preference_margin_min'] and margins['a1_plus']['intact_mean'] <= -par['source_preference_margin_min'] and margins['a0_plus']['sign_flip_mean'] <= -par['source_preference_margin_min'] and margins['a1_plus']['sign_flip_mean'] >= par['source_preference_margin_min'] and abs(margins['a0_plus']['zero_mean']) <= par['cut_abs_max'] and abs(margins['a1_plus']['zero_mean']) <= par['cut_abs_max']
        gates = {k: bool(v) for k, v in {
            'fixture_identity_whole_population': fixture_identity,
            'per_carrier_selection_sign_interpretation_route': per_carrier,
            'reciprocal_action_recoding': reciprocal,
            'carrier_sign_flip': signflip,
            'zero_cut_port_controls': controls,
            'existing_policy_owner_only': policy_owner,
            'source_live_state_exact': live_exact,
            'source_equal_weight_preference': source_preference,
        }.items()}
        ok = all(gates.values());
        if not ok: failed.append(int(seed))
        records.append({'seed': int(seed), 'source_index': int(source_index), 'selection_seed': int(r['selection_seed']), 'population_count': len(carriers), 'gates': gates, 'supported': bool(ok), 'a0_plus_margin': float(margins['a0_plus']['intact_mean']), 'a1_plus_margin': float(margins['a1_plus']['intact_mean'])})
    out = {'schema': 'se-subject-vm-pred-sv0-independent-assessment-v1', 'target_sha256': t['canonical_sha256'], 'record_count': len(records), 'failed_seeds': failed, 'supported_sources': sum(int(x['supported']) for x in records), 'required_sources': int(par['supported_source_min']), 'all_gates': bool(not failed and len(records) >= int(par['supported_source_min'])), 'records': records}
    out['assessment_sha256'] = sha(out); Path(a.output).write_text(json.dumps(out, indent=2, ensure_ascii=False)+'\n', encoding='utf-8'); print(json.dumps(out, ensure_ascii=False))


if __name__ == '__main__': main()
