from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
SCHEMA = 'subjectevolution-role-neutral-structural-mixing-owner-admission-v1'
PREVIOUS_REPORT = PROJECT / 'studies/heredity_joint_reproduction_structural_local_mixing_autocorrelation_v1/report.json'
PREVIOUS_CANONICAL = 'd7e09aa48ea87710001e31c87a42eebc3237c9030e569603256773de1729bc53'
PREVIOUS_FILE_SHA = '83faaadfc016aeff6de98d46a9fa055504acaed521c773402b1192db9aa915b8'
CLASSIFICATION = 'INHERITED_ENERGY_COSTED_ISOTROPIC_NATAL_DISPERSAL_ADMITTED_FOR_MECHANICAL_PREFLIGHT_ADULT_SPEED_EXPANSION_AND_ACTIVE_SEARCH_NOT_ADMITTED'
NEXT = 'PREFLIGHT_INHERITED_ENERGY_COSTED_NATAL_DISPERSAL_OWNER'
SOURCE_PATHS = (
    'src/se/runtime/state.py',
    'src/se/runtime/sim.py',
    'src/se/runtime/embodied.py',
    'src/se/policy.py',
    'src/se/cfg.py',
    'src/se/evolution/recombination.py',
    'src/se/intents.py',
    'src/se/env/niches.py',
    'src/se/env/object_custody.py',
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _source_contract() -> list[dict[str, str]]:
    texts = {p: (PROJECT / p).read_text() for p in SOURCE_PATHS}
    markers = {
        'src/se/runtime/state.py': (
            'inherited_genotype = self.genotype[parents].copy()',
            'self.x[slots] = self.x[parents] + normal(ctx, ids, 0.0, 0.35, 0)',
            'self.genotype[slots, trait] = np.clip(',
        ),
        'src/se/runtime/sim.py': (
            '0.35 + 0.10 * np.clip(ent.genotype[movers, 5], -1.0, 1.0)',
            'movement_cost_with_power(',
        ),
        'src/se/runtime/embodied.py': (
            'baseline = moved_values * float(base_cost)',
            'actual = baseline * np.square(power)',
        ),
        'src/se/policy.py': (
            'def genome_size_for_config',
            'return base + (',
            'MORPHOLOGY_TRAITS = 8',
        ),
        'src/se/evolution/recombination.py': (
            'locus_count=int(parent_a.size)',
            'child = np.empty_like(parent_a)',
        ),
        'src/se/intents.py': ('success=np.ones(intents.intent_id.size, dtype=bool)',),
        'src/se/env/object_custody.py': ('entities.genotype[row, 5]',),
    }
    for path, needles in markers.items():
        missing = [n for n in needles if n not in texts[path]]
        if missing:
            raise ValueError(f'source contract drift {path}: {missing}')
    return [{'path': p, 'sha256': sha(PROJECT / p)} for p in SOURCE_PATHS]


def build() -> dict[str, Any]:
    if sha(PREVIOUS_REPORT) != PREVIOUS_FILE_SHA:
        raise ValueError('v0.508 report file drift')
    prev = json.loads(PREVIOUS_REPORT.read_text())
    unsigned_prev = {k: v for k, v in prev.items() if k != 'report_canonical_sha256'}
    if prev.get('report_canonical_sha256') != PREVIOUS_CANONICAL or canonical(unsigned_prev) != PREVIOUS_CANONICAL:
        raise ValueError('v0.508 report canonical drift')
    sources = _source_contract()
    unsigned = {
        'schema': SCHEMA,
        'classification': CLASSIFICATION,
        'execution_boundary': {
            'simulation_runs': 0,
            'simulation_step_calls': 0,
            'formal_source_reruns': 0,
            'shared_runtime_changes': 0,
            'parameter_changes': 0,
            'selection_qualification': False,
            'V7_authorized': False,
        },
        'upstream_evidence': {
            'v0_508_report_canonical_sha256': PREVIOUS_CANONICAL,
            'v0_508_report_file_sha256': PREVIOUS_FILE_SHA,
            'local_same_class_fraction_median': prev['summary']['local_same_class_fraction']['median'],
            'random_label_same_class_expectation_median': prev['summary']['random_label_same_class_expectation']['median'],
            'acting_parent_nearest_different_class_cell_distance_median': prev['summary']['acting_parent_nearest_different_class_cell_distance']['median'],
            'movement_action_fraction_median': prev['summary']['movement_action_fraction']['median'],
            'descendant_descendant_same_class_fraction': prev['summary']['descendant_descendant_same_class_fraction'],
            'current_reproduction_eligible_descendant_age_min': prev['summary']['current_reproduction_eligible_descendant_age']['min'],
        },
        'source_contract': sources,
        'owner_comparison': [
            {
                'candidate': 'fixed_newborn_jitter_increase',
                'decision': 'REJECT_RESULT_TUNED_PARAMETER_RESCUE',
                'reason': 'Existing sigma=0.35 is a fixed placement compatibility noise. Increasing it after the null would hard-code more mixing, has no evolvable owner/cost trade-off, and changes newborn ecology globally.',
            },
            {
                'candidate': 'adult_locomotion_envelope_expansion',
                'decision': 'REJECT_AS_FIRST_MIXING_OWNER',
                'reason': 'Adult locomotion already exists. Gene5 changes base displacement but the baseline movement debit is fixed per moved tick; widening the gene5 range would magnify an incompletely cost-coupled speed advantage and alter resource search, flee/social contact and object agility across the whole ecology.',
            },
            {
                'candidate': 'reproduction_maturity_delay',
                'decision': 'HOLD_DISTINCT_LIFE_HISTORY_OWNER',
                'reason': 'A maturity trait changes generation timing and may give existing locomotion more time, but it is not itself spatial transport. It should not be introduced merely to force decorrelation.',
            },
            {
                'candidate': 'active_mate_search_or_mutual_target',
                'decision': 'HOLD_MORE_COMPLEX_COGNITION_ACTION_OWNER',
                'reason': 'It requires observable discovery, target retention, trajectories, time/energy cost and failure semantics. It is unnecessary to establish a simpler role-neutral lifecycle mixing capability and may never read hidden genetic distance.',
            },
            {
                'candidate': 'inherited_energy_costed_isotropic_natal_dispersal',
                'decision': 'ADMIT_MECHANICAL_PREFLIGHT_ONLY',
                'reason': 'Natal placement is a lifecycle phase distinct from adult locomotion and directly owns parent-child spatial correlation. A default-off append-only inherited trait can be role-neutral, isotropic, physically costly and selectable without knowing structural class or desired mates.',
            },
        ],
        'admitted_preflight_contract': {
            'schema_default': 'disabled',
            'candidate_schema_name': 'inherited-energy-costed-isotropic-natal-dispersal-v1',
            'genome_ownership': 'one append-only life-history scalar locus after all current optional genome blocks when enabled; zero loci when disabled so archived offsets remain exact',
            'two_parent_ownership': 'generic fixed-locus entity recombination must compose the appended scalar with the same caller-order-neutral parent-origin rule; no compatibility-carrier bias',
            'birth_expression_timing': 'preflight must explicitly choose and test whether birth placement reads the already-composed inherited allele before same-birth mutation or safely factors mutation planning before placement; no silent timing ambiguity',
            'direction_owner': 'stateless isotropic RNG keyed only by ordinary run/tick/child stable identity and a dedicated namespace; no entity/class/lineage/fitness target',
            'distance_owner': 'bounded inherited phenotype mapped to a versioned physical distance envelope; exact numeric science levels remain unfrozen until a later preregistration',
            'physical_cost': 'nonzero dispersal energy debit must be tied monotonically to requested/realized displacement and settled from offspring endowment (or an explicitly conserved equivalent); high distance cannot be a free all-positive trait',
            'disabled_exactness': 'disabled schema must preserve current parent+Gaussian(0,0.35) placement, genotype size, RNG identities and all archived config behavior byte-exact',
            'boundary_semantics': 'periodic wrap and nonperiodic boundary/clipping effort/cost semantics must be explicit and deterministic',
            'parallelism': 'no global mutable sampler; stable child-local random identity must make batch order/worker count irrelevant',
            'checkpointing': 'no dynamic hidden state is required beyond ordinary genotype/position/energy; enabled config/genotype shape must roundtrip through existing checkpoint identity validation',
            'observability': 'report requested displacement, realized displacement and energy debit as role-neutral mechanics; never report/use hidden class as runtime control',
            'ecological_scope': 'future science must measure survival/resource/contact/group side effects, not only heredity contrast; the mechanism is not qualified by increasing cross-class mating alone',
            'shared_runtime_implementation_authorized': False,
            'fresh_scientific_panel_authorized': False,
        },
        'rejected_shortcuts': [
            'hidden structural/genotype-distance/lineage/ancestry/fitness selector',
            'free pairing-radius expansion',
            'fixed population/density rescue',
            'structural mutation increase as mixing substitute',
            'generic fixed random-walk action',
            'unpriced adult speed-range increase',
        ],
        'next_component': NEXT,
        'claim_boundary': 'This review admits only a study-local mechanical preflight of a generic inherited energy-costed isotropic natal-dispersal owner. It does not implement the mechanism, choose a science effect size/distance parameter, prove ecological benefit, rerun 413xxx, or qualify Selection/V7.',
    }
    return {**unsigned, 'review_canonical_sha256': canonical(unsigned)}


def main() -> None:
    result = build()
    out = STUDY / 'review.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'classification': result['classification'],
        'review_canonical_sha256': result['review_canonical_sha256'],
        'review_file_sha256': sha(out),
        'next_component': result['next_component'],
    }))


if __name__ == '__main__':
    main()
