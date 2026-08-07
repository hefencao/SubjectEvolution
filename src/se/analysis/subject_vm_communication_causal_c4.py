"""Assess C4 causal communication factorial."""
from __future__ import annotations
import argparse,json
from collections import defaultdict
from pathlib import Path
from typing import Any
import numpy as np
from .. import __version__
from ..experiments.subject_vm_communication_causal_c4 import ARMS, CONDITIONS, SCHEMA, SEEDS
from ..experiments.subject_vm_short_paired_study import _canonical_sha256,_write_json

ASSESSMENT_SCHEMA='se-subject-vm-communication-causal-c4-assessment-v1'


def assess(study_report:str|Path)->dict[str,Any]:
    path=Path(study_report).resolve(); study=json.loads(path.read_text())
    if study.get('schema')!=SCHEMA: raise ValueError('unsupported C4 study schema')
    unsigned=dict(study); recorded=unsigned.pop('study_sha256')
    if recorded!=_canonical_sha256(unsigned): raise ValueError('C4 study checksum mismatch')
    p=study['parameters']; pairs=int(p['pairs'])
    by={(int(r['seed']),r['condition'],r['arm']):r for r in study['records']}
    expected={(s,c,a) for s in SEEDS for c in CONDITIONS for a in ARMS}
    if set(by)!=expected: raise ValueError('C4 record panel mismatch')
    fractions={}
    for condition in CONDITIONS:
        fractions[condition]={}
        for arm in ARMS:
            correct=sum(by[(s,condition,arm)]['correct_count'] for s in SEEDS)
            fractions[condition][arm]=correct/(len(SEEDS)*pairs)
    reactive_all=all(fractions['receiver-current-visible'][arm]>=0.99 for arm in ARMS)
    asymmetric_intact=fractions['sender-only-asymmetric']['intact-communication']>=0.99
    gap=fractions['sender-only-asymmetric']['intact-communication']-fractions['sender-only-asymmetric']['shuffled-sender-content-equal-cost']
    interaction=gap-(fractions['receiver-current-visible']['intact-communication']-fractions['receiver-current-visible']['shuffled-sender-content-equal-cost'])
    control_caps={arm:fractions['sender-only-asymmetric'][arm] for arm in ARMS if arm!='intact-communication'}
    controls_below=all(value<=0.75 for value in control_caps.values())
    per_seed=[]
    cost_exact=True; path_exact=True; cuts_exact=True
    for seed in SEEDS:
        content=by[(seed,'sender-only-asymmetric','intact-communication')]
        shuffle=by[(seed,'sender-only-asymmetric','shuffled-sender-content-equal-cost')]
        zero=by[(seed,'sender-only-asymmetric','zero-content-equal-cost')]
        transport=by[(seed,'sender-only-asymmetric','transport-cut-equal-sender-cost')]
        receiver=by[(seed,'sender-only-asymmetric','receiver-cut-equal-sender-transport')]
        no_direct=by[(seed,'sender-only-asymmetric','no-direct-communication-no-projection-cost')]
        projection_costs=[int(x['projection_cost_units']) for x in (content,shuffle,zero,transport,receiver)]
        projection_energies=[float(x['projection_energy']) for x in (content,shuffle,zero,transport,receiver)]
        seed_cost=bool(len(set(projection_costs))==1 and projection_costs[0]==pairs*int(p['active_path_cost_units']) and np.allclose(projection_energies, projection_energies[0]) and no_direct['projection_cost_units']==0 and no_direct['projection_energy']==0.0)
        seed_path=bool(content['direct_message_count']==pairs and content['pending_count_before_transport_cut']==pairs and content['receiver_event_count']==pairs and len(content['receiver_event_carriers'])==pairs)
        seed_cuts=bool(transport['pending_count_before_transport_cut']==pairs and transport['receiver_event_count']==0 and receiver['receiver_event_count']==pairs and np.allclose(receiver['decision_signals'],0.0) and no_direct['direct_message_count']==0 and no_direct['receiver_event_count']==0)
        cost_exact &= seed_cost; path_exact &= seed_path; cuts_exact &= seed_cuts
        per_seed.append({'seed':seed,'cost_exact':seed_cost,'intact_transport_exact':seed_path,'cuts_exact':seed_cuts})
    contract=bool(study['fixed_protocol_is_scientific_instrument_not_evolved_language'] and study['carrier_coordinates_semantically_unowned'] and not study['communication_ecological_outcome_run'] and not study['structured_ingress_enabled'] and not study['language_claim_authorized'])
    passed=bool(reactive_all and asymmetric_intact and gap>=0.25 and interaction>=0.25 and controls_below and cost_exact and path_exact and cuts_exact and contract)
    result={
      'schema':ASSESSMENT_SCHEMA,'project_version':__version__,'passed':passed,
      'status':'qualified-c4-causal-thought-to-signal-to-receiver-action-communication' if passed else 'c4-causal-communication-factorial-not-qualified',
      'study_sha256':recorded,'seed_count':len(SEEDS),'pairs_per_seed':pairs,
      'correct_choice_fraction':fractions,
      'factorial':{'reactive_all_arms_at_least_0_99':reactive_all,'asymmetric_intact_at_least_0_99':asymmetric_intact,'asymmetric_intact_minus_shuffled':gap,'delayed_minus_reactive_intact_minus_shuffled_interaction':interaction,'all_asymmetric_controls_at_most_0_75':controls_below},
      'causal_controls':{'sender_projection_cost_equal_across_communication_controls':cost_exact,'intact_physical_transport_exact':path_exact,'transport_receiver_and_no_direct_cuts_exact':cuts_exact},
      'per_seed':per_seed,
      'authorized_claims':([
        'under the complete preregistered C4 control panel, sender-only ThoughtEvent content causally changes receiver real policy action through C3 projection, physical direct SignalEvent transport and C1 receiver ingress',
        'the complete communication effect is task-demand specific under the receiver-current-visible control',
      ] if passed else []),
      'observed_evidence_not_qualified':({
        'asymmetric_intact_correct_fraction': fractions['sender-only-asymmetric']['intact-communication'],
        'asymmetric_generic_shuffle_correct_fraction': fractions['sender-only-asymmetric']['shuffled-sender-content-equal-cost'],
        'asymmetric_zero_transport_receiver_no_direct_correct_fraction': {
          arm: fractions['sender-only-asymmetric'][arm]
          for arm in ('zero-content-equal-cost','transport-cut-equal-sender-cost','receiver-cut-equal-sender-transport','no-direct-communication-no-projection-cost')
        },
        'generic_shuffle_manipulation_sufficient': bool(gap>=0.25 and fractions['sender-only-asymmetric']['shuffled-sender-content-equal-cost']<=0.75),
      } if not passed else None),
      'forbidden_claims':['the fixed carrier amplitude protocol is an evolved language','communication has ecological or fitness benefit','natural selection favors communication','structured sensory ingress or ST-0 is implemented','object reference, syntax or compositional language is qualified'],
      'controlled_communication_mechanism_qualified':passed,
      'ecological_communication_factorial_authorized':passed,
      'language_claim_authorized':False,
      'next_stage':'C5 preregister an ecological communication off/on factorial using asymmetric observability while keeping the fixed C4 protocol only as an instrument, not as language.' if passed else 'Do not run ecological communication experiments; repair C4 without semantic carrier labels or outcome-driven tuning.'
    }
    result['assessment_sha256']=_canonical_sha256(result); return result


def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--study-report',required=True); p.add_argument('--output',required=True); p.add_argument('--summary-output'); a=p.parse_args(); r=assess(a.study_report); _write_json(Path(a.output),r)
    if a.summary_output: Path(a.summary_output).write_text(f"# COMM-C4 causal communication factorial\n\n- status: `{r['status']}`\n- passed: `{str(r['passed']).lower()}`\n- asymmetric intact-shuffled gap: `{r['factorial']['asymmetric_intact_minus_shuffled']}`\n",encoding='utf-8')
    print(json.dumps({'passed':r['passed'],'status':r['status'],'assessment_sha256':r['assessment_sha256']},ensure_ascii=False))


if __name__=='__main__': main()
