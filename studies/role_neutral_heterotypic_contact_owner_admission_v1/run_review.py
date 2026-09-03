from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
PARENT_REVIEW = PROJECT / 'studies/heredity_natal_dispersal_decorrelation_heterotypic_contact_attribution_v1/review.json'
PARENT_CANONICAL = '440950f3ad5f952307534044e5b6b1f146170c5c363750a7c0b31f6ebc9132a8'
PARENT_FILE_SHA = '463588b20d1ae4ed33dddec6dcf451de037fe3a1433bf338191c8e61808c19c1'
CLASSIFICATION = 'GENERAL_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_MEDIATION_PREFLIGHT_ADMITTED_NO_MATE_ORACLE_NO_IMPLEMENTATION'
NEXT = 'PREFLIGHT_SUBJECT_GRAPH_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_MEDIATION'
MECHANISM_ID = 'MECH-SUBJECT-GRAPH-CURRENT-OBSERVED-ENTITY-TARGETED-MOVE-SOCIAL-MEDIATION'

SOURCES = (
    'src/se/policy.py',
    'src/se/intents.py',
    'src/se/execution.py',
    'src/se/runtime/sim.py',
    'src/se/information.py',
    'src/se/env/spatial.py',
    'src/se/subjects/social.py',
    'src/se/subjects/object_movement_mediation.py',
    'src/se/runtime/subject_vm_activation.py',
    'docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md',
    'docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md',
)


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _require(path: str, tokens: tuple[str, ...]) -> None:
    text = (PROJECT / path).read_text()
    for token in tokens:
        if token not in text:
            raise ValueError(f'missing source token {token!r} in {path}')


def source_contract() -> dict[str, Any]:
    if file_sha(PARENT_REVIEW) != PARENT_FILE_SHA:
        raise ValueError('parent review file drift')
    parent = json.loads(PARENT_REVIEW.read_text())
    if parent.get('review_canonical_sha256') != PARENT_CANONICAL:
        raise ValueError('parent review canonical drift')

    _require('src/se/policy.py', ('MOVE_SOCIAL', 'group_direction', 'selected_partner'))
    _require('src/se/intents.py', ('target_entity_id', 'candidate_route', 'candidate_action != int(policy_intents.action[position])'))
    _require('src/se/execution.py', ('materialize_intent_targets', 'Missing, dead or remapped identities', 'INVALID_TARGET'))
    _require('src/se/runtime/sim.py', ('movable_actions', 'intents.direction_x[movable_rows] * speed', 'movement_cost_with_power'))
    _require('src/se/information.py', ('partner_entity_id', 'partner_mask', 'partner_detect_ctx'))
    _require('src/se/env/spatial.py', ('sample_partners', 'offsets =', '(-1, -1)', '(1, 1)'))
    _require('src/se/subjects/social.py', ('relation_trust', 'resource_grad_x', 'group_direction_x'))
    _require('src/se/subjects/object_movement_mediation.py', ('does not create a new action category', 'relative_position', '_MOVEMENT_ACTIONS'))
    _require('src/se/runtime/subject_vm_activation.py', ('stable partner identities', 'entity_reference_entity_ids', 'record_candidate_references'))
    _require('docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md', ('active mate search', 'lineage', 'fitness'))

    return {
        'source_shas': {p: file_sha(PROJECT / p) for p in SOURCES},
        'existing_target_identity_transport': True,
        'candidate_action_resampling_by_parameterized_route': False,
        'target_lifecycle_materialization': 'same-tick stable-id dead/remap fail-closed',
        'move_social_current_owner': 'trust-connected-group common resource-gradient direction; not arbitrary entity pursuit',
        'movement_target_identity_currently_affects_direction': False,
        'ordinary_movement_already_energy_costed': True,
        'current_partner_identity_observed': True,
        'current_partner_bearing_neural_feature_exists': False,
        'partner_sampling_scope': 'current 3x3 spatial neighborhood with channel-loss detection',
        'object_bearing_direction_mediation_precedent': True,
        'objective_item_and_working_set_can_retain_entity_address': True,
    }


def candidates() -> list[dict[str, Any]]:
    return [
        {
            'id':'A_EXISTING_RANDOM_NATAL_ADULT_AND_GROUP_MOVEMENT_ONLY',
            'decision':'REJECT_AS_SUFFICIENT_OWNER',
            'reason':'v0.521 shows early decorrelation mainly dilutes same-class/overall contact; MOVE_SOCIAL follows group common resource-gradient direction and cannot action an arbitrary observed entity address.',
            'generality':5,'cost_integrity':5,'parallelism':5,'staleness':5,'probeability':4,'ecology_blast_radius':5,'contact_owner_fit':1,
        },
        {
            'id':'B_CURRENT_OBSERVED_ENTITY_TARGETED_PARAMETERIZED_MOVE_SOCIAL_MEDIATION',
            'decision':'ACCEPT_MECHANICAL_PREFLIGHT_ONLY',
            'reason':'Completes an existing generic seam: Subject Graph stable target + unchanged sampled MOVE_SOCIAL + current detected partner membership -> physical bearing, while reusing current target lifecycle and paid movement. No new Action, target selector, genome role, mating rule or sensing radius.',
            'generality':5,'cost_integrity':5,'parallelism':5,'staleness':5,'probeability':5,'ecology_blast_radius':4,'contact_owner_fit':5,
        },
        {
            'id':'C_INHERITED_PARTNER_BEARING_SELECTOR_ANALOGOUS_TO_OBJECT_MEDIATOR',
            'decision':'DEFER_DUPLICATE_SELECTOR',
            'reason':'Mechanically plausible but would add a second inherited partner selector/gene block even though Subject Graph stable entity targeting already exists; less unified than completing parameterized Action transport.',
            'generality':4,'cost_integrity':4,'parallelism':5,'staleness':5,'probeability':5,'ecology_blast_radius':4,'contact_owner_fit':4,
        },
        {
            'id':'D_PERSISTENT_LAST_SEEN_ENTITY_PURSUIT_OR_ACTIVE_SEARCH',
            'decision':'REJECT_FOR_NOW',
            'reason':'Would require a distinct tracking/search owner, explicit expiry and search cost, and risks converting retained stable identity into hidden global-position tracking. Current evidence only motivates contact maintenance after observed encounters.',
            'generality':4,'cost_integrity':2,'parallelism':3,'staleness':2,'probeability':3,'ecology_blast_radius':2,'contact_owner_fit':4,
        },
        {
            'id':'E_REPRODUCTION_SPECIFIC_ACTIVE_MATE_SEARCH_OR_PREFERENCE',
            'decision':'REJECT_NARROW_OWNER',
            'reason':'Duplicates a general entity-interaction problem as a heredity-only system and risks semantic mate/genetic-distance selection. Generic entity-targeted interaction movement must be considered first.',
            'generality':1,'cost_integrity':2,'parallelism':2,'staleness':3,'probeability':3,'ecology_blast_radius':2,'contact_owner_fit':4,
        },
        {
            'id':'F_HIDDEN_STRUCTURE_GENOTYPE_LINEAGE_OR_FITNESS_DIRECTED_CONTACT',
            'decision':'REJECT_ORACLE',
            'reason':'Uses observer/hidden variables as a subject selector and invalidates the emergence question.',
            'generality':0,'cost_integrity':0,'parallelism':3,'staleness':0,'probeability':1,'ecology_blast_radius':1,'contact_owner_fit':0,
        },
        {
            'id':'G_DISTANCE_COST_RADIUS_DENSITY_MUTATION_RESCUE',
            'decision':'REJECT_RESULT_CONDITIONED_PARAMETER_RESCUE',
            'reason':'The formal panel does not identify a better parameter value and v0.521 localizes the gap to contact conversion, not lack of physical expression.',
            'generality':1,'cost_integrity':1,'parallelism':5,'staleness':5,'probeability':4,'ecology_blast_radius':1,'contact_owner_fit':1,
        },
    ]


def build_review() -> dict[str, Any]:
    contract = source_contract()
    matrix = candidates()
    accepted = [x for x in matrix if x['decision'] == 'ACCEPT_MECHANICAL_PREFLIGHT_ONLY']
    if [x['id'] for x in accepted] != ['B_CURRENT_OBSERVED_ENTITY_TARGETED_PARAMETERIZED_MOVE_SOCIAL_MEDIATION']:
        raise RuntimeError('candidate decision drift')
    review = {
        'schema':'subjectevolution-role-neutral-heterotypic-contact-owner-admission-v1',
        'classification':CLASSIFICATION,
        'parent_review_canonical_sha256':PARENT_CANONICAL,
        'simulation_runs':0,
        'simulation_step_calls':0,
        'fresh_scientific_runs':0,
        'shared_runtime_changes':0,
        'parameter_changes':0,
        'source_contract':contract,
        'candidate_matrix':matrix,
        'accepted_mechanism_id':MECHANISM_ID,
        'accepted_scope':{
            'status':'PREFLIGHT_ONLY_NOT_IMPLEMENTED',
            'canonical_action':'MOVE_SOCIAL',
            'candidate_route_required':True,
            'action_resampling':False,
            'target_source':'existing stable target_entity_id emitted by Subject Graph parameterized candidate transport',
            'current_observation_requirement':'target entity id must occur in the owner row current detected partner_entity_id slots after partner_mask/channel-loss gating',
            'retained_but_not_currently_observed_target':'FAIL_CLOSED_NO_POSITION_TRACKING',
            'hidden_structure_genotype_lineage_fitness_input':False,
            'unparameterized_move_social':'UNCHANGED_GROUP_DIRECTION',
            'sensing_or_pairing_radius_change':False,
            'movement_energy_cost':'reuse ordinary MOVE_SOCIAL movement/terrain/load/functional cost; no free extra translation',
            'opportunity_cost':'occupies the already-sampled MOVE_SOCIAL world action for the tick',
            'bearing_geometry':'current world positions only after exact current-observation identity match; periodic minimum-image direction; no coordinate neural feature required',
            'target_death_remap_self':'FAIL_CLOSED',
            'contact_discovery_claim':'NONE; current 3x3 detection is required, so mechanism can maintain/action an observed contact but cannot discover a nonlocal entity',
            'scientific_effect_claim':'NONE',
        },
        'preflight_requirements':[
            'disabled path exact and unparameterized MOVE_SOCIAL byte-equivalent',
            'parameterized candidate cannot alter sampled Action category',
            'exact stable target must be currently detected; missing/dead/remapped/self/not-current target fails closed without fallback to group direction',
            'periodic/nonperiodic target bearing is deterministic and batch-order independent',
            'existing movement distance and energy settlement remain the sole physical movement cost owners',
            'interaction with existing subject-object movement mediation has explicit precedence; no silent double steering',
            'CPU/GPU current-partner identity and direction semantics are parity-testable without global matching',
            'checkpoint/clone/reporting can expose mediation accounting without target correctness/reward semantics',
        ],
        'generality_boundary':'The route is an entity-interaction transport primitive usable by communication/cooperation/competition/heredity when the Subject Graph independently chooses an observed entity and MOVE_SOCIAL. It is not a mate selector and does not know structural class.',
        'unresolved_after_admission':[
            'Whether maintaining currently observed contacts materially increases heterotypic contact duration or cross-structural reproduction is a later scientific question.',
            'Whether future nonlocal search/tracking or bearing-carrying signals are needed is not established.',
        ],
        'next_p0':NEXT,
        'selection_qualification':False,
        'V7_authorized':False,
    }
    review['review_canonical_sha256'] = canonical_sha(review)
    return review


def main() -> None:
    review=build_review()
    (STUDY/'review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'PASS','classification':review['classification'],'canonical_sha256':review['review_canonical_sha256'],'accepted_mechanism_id':review['accepted_mechanism_id'],'next_p0':review['next_p0'],'simulation_step_calls':0},ensure_ascii=False))

if __name__=='__main__': main()
