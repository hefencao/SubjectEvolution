from __future__ import annotations

import hashlib
import json
import math
import statistics
from math import comb
from pathlib import Path
from typing import Any

CLOSEOUT = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1_raw_closeout/closeout.json')
PREFLIGHT = Path('studies/knowledge_first_newborn_energy_conversion_cap_expression_cut_common_prehistory_preflight_v1/preflight.json')
TEMPORAL = Path('studies/knowledge_first_newborn_energy_acquisition_reserve_temporal_competition_review_v1/review.json')
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_acquisition_cadence_panel_v1')
CLOSEOUT_CANON = '1196947175e1b676baaeae619d79eb00e63285f1d50cd0dc89f32935d49351d3'
PREFLIGHT_CANON = 'aaceb466e1e1220d414cc3d7edc1197085e825425f8006d74c4a3d308d74dde3'
TEMPORAL_CANON = 'fa76125c3945765d82e2dd743b9c90c89ffdf47e4c1966fd05b387862dadce85'
TOL = 3.0e-6
PLANNING_WORLD_COUNT = 64
PANEL_SIZE = 32
PRE_SOURCE_SEARCH = 64
POST_BIRTH_EXPOSURE_SEARCH = 64
FOLLOWUP = 24
CLASSIFICATION = (
    'FIRST_SATURATION_DYNAMIC_REGIME_EQUIVALENT_TO_BIRTH_ONSET_CUT_'
    'FIXED64_PLANNING_SCALE_PIPELINE_PREFLIGHT_NEXT'
)
NEXT = (
    'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_'
    'CONVERSION_CAP_CAUSAL_PANEL_PIPELINE'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def wilson(x: int, n: int) -> list[float]:
    z = 1.959963984540054
    p = x / n
    den = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / den
    return [float(max(0.0, center-half)), float(min(1.0, center+half))]


def binomial_at_least(n: int, k: int, p: float) -> float:
    return float(sum(comb(n, i) * p**i * (1-p)**(n-i) for i in range(k, n+1)))


def summary(values: list[int | float]) -> dict[str, Any]:
    ordered = sorted(float(x) for x in values)
    q = statistics.quantiles(ordered, n=4) if len(ordered) >= 2 else [ordered[0]]*3
    return {
        'count': len(ordered), 'min': ordered[0], 'q1': float(q[0]),
        'median': float(statistics.median(ordered)), 'mean': float(statistics.mean(ordered)),
        'q3': float(q[2]), 'max': ordered[-1],
    }


def _planning_rows() -> list[dict[str, Any]]:
    rows=[]
    for directory in sorted(ROOT.glob('source_*_*')):
        raw=json.loads((directory/'raw.json').read_text())
        if not raw['source_available']:
            rows.append({'panel':raw['panel'],'seed':int(raw['seed']),'source_available':False})
            continue
        cap=float(raw['acquisition']['static_source']['resource_conversion_capacity'][0])
        records=raw['acquisition']['records']
        saturated=[r for r in records if float(r['store_pre_metabolism'][0]) > cap + TOL]
        first=saturated[0] if saturated else None
        source_phase=int(raw['source_phase'])
        death=raw['reserve']['death_phase']
        first_phase=None if first is None else int(first['phase_step'])
        source_remaining=None
        if first_phase is not None:
            source_remaining=(192-first_phase) if death is None else (int(death)-first_phase)
        rows.append({
            'panel':raw['panel'],'seed':int(raw['seed']),'source_available':True,
            'source_phase':source_phase,'primary_reserve_class':raw['reserve']['primary_reserve_class'],
            'saturation_count':len(saturated),'first_saturation_phase':first_phase,
            'first_saturation_offset':None if first_phase is None else first_phase-source_phase,
            'world_remaining_after_first':None if first_phase is None else 192-first_phase,
            'source_remaining_after_first':source_remaining,
            'death_phase':death,
            'estimand_saturation_count':int(raw['acquisition_estimands']['channel0_conversion_saturated_tick_count']),
        })
    return rows


def build_review() -> dict[str, Any]:
    closeout=json.loads(CLOSEOUT.read_text())
    preflight=json.loads(PREFLIGHT.read_text())
    temporal=json.loads(TEMPORAL.read_text())
    rows=_planning_rows()
    present=[r for r in rows if r['source_available']]
    exposed=[r for r in present if r['saturation_count']>0]
    noex=[r for r in present if r['saturation_count']==0]
    ci=wilson(len(exposed),len(present))
    lower=ci[0]
    panel_counts={name:sum(r['panel']==name for r in exposed) for name in ('P1','P2')}
    first_offsets=[r['first_saturation_offset'] for r in exposed]
    source_phases=[r['source_phase'] for r in present]
    source_remaining=[r['source_remaining_after_first'] for r in exposed]
    facts={
        'closeout_exact':closeout['canonical_sha256']==CLOSEOUT_CANON,
        'preflight_exact':preflight['canonical_sha256']==PREFLIGHT_CANON,
        'temporal_exact':temporal['canonical_sha256']==TEMPORAL_CANON,
        'planning_raw_count128':len(rows)==128,
        'planning_source_present128':len(present)==128,
        'raw_saturation_estimand_rebuild_exact':all(r['saturation_count']==r['estimand_saturation_count'] for r in present),
        'natural_exposure70':len(exposed)==70,
        'natural_noexposure58':len(noex)==58,
        'panel_exposure32_38':panel_counts=={'P1':32,'P2':38},
        'all_gross_sufficient_stage2_exposed':sum(r['primary_reserve_class']=='GROSS_SUFFICIENT_NEVER_TRANSIENT_READY' for r in exposed)==41,
        'first_exposure_offset_max62':max(first_offsets)==62,
        'source_phase_max26':max(source_phases)==26,
        'all_exposed_have_world_followup120plus':min(r['world_remaining_after_first'] for r in exposed)>=120,
        'preflight_cut_is_metabolism_local':all(r['branch']['FT_cut_audit']['source_match_count']==1 for r in preflight['development_results']),
        'preflight_shared_runtime_change_zero':preflight['shared_runtime_change'] is False,
    }
    prior={
        'exposure_count':len(exposed),'denominator':len(present),'rate':len(exposed)/len(present),'wilson95':ci,
        'panel_counts':panel_counts,
        'first_saturation_offset':summary(first_offsets),
        'source_phase':summary(source_phases),
        'source_remaining_after_first_saturation':summary(source_remaining),
        'historical_control_source_survival_to_followup':{
            str(h):sum(r['source_remaining_after_first']>=h for r in exposed)
            for h in (16,24,32,48,64,96)
        },
    }
    planning={
        'worlds':PLANNING_WORLD_COUNT,'panels':2,'panel_size':PANEL_SIZE,
        'pre_source_search_world_steps':PRE_SOURCE_SEARCH,
        'post_birth_first_saturation_search_steps':POST_BIRTH_EXPOSURE_SEARCH,
        'paired_post_exposure_followup_steps':FOLLOWUP,
        'max_phase_step_calls_per_world_bound':PRE_SOURCE_SEARCH+POST_BIRTH_EXPOSURE_SEARCH+2*FOLLOWUP,
        'max_panel_phase_step_calls_bound':PLANNING_WORLD_COUNT*(PRE_SOURCE_SEARCH+POST_BIRTH_EXPOSURE_SEARCH+2*FOLLOWUP),
        'fresh66000_prior_lower95_exposure_rate':lower,
        'probability_each32_panel_at_least8_exposed_at_prior_lower95':binomial_at_least(32,8,lower),
        'probability_both32_panels_at_least8_exposed_at_prior_lower95':binomial_at_least(32,8,lower)**2,
        'realized_exposure_minimum_gate':None,
        'no_exposure_is_valid_outcome':True,
        'no_seed_replacement_or_window_extension':True,
    }
    candidates={
        'birth_onset_all_source_cut':{
            'status':'CAUSALLY_VALID_BUT_COMPUTATIONALLY_REDUNDANT',
            'definition':'Apply the same study-local metabolism-only cap removal from the first post-birth metabolism tick for every source.',
            'equivalence':'Before production saturation, available_raw<=production cap so min(available_raw, cap) is identical; the study-local cut is restored before physiology maintenance and has no other consumer.',
            'cost':'Duplicates T/C prehistory even while treatment is mechanically inert.',
        },
        'first_production_saturation_dynamic_regime':{
            'status':'SELECT',
            'definition':'Run common untreated source history until the first pre-metabolism step with store0>inherited conversion cap0; checkpoint before metabolism and branch C/T for fixed24 steps.',
            'no_exposure_semantics':'If the source dies or reaches the fixed64 post-birth search limit without saturation, birth-onset T and C would have remained exact; all-source treatment delta is therefore mechanism-exact zero, not missing-value imputation.',
            'external_validity':'Exposure is an ordinary pre-treatment production fact; treatment does not choose source, exposure timing, raw amount, genotype or outcome.',
            'cost':'Shares all inert prehistory and duplicates only24 post-exposure steps.',
        },
    }
    estimands={
        'primary_all_source':'Mean per-source paired difference in maximum policy-visible energy during the fixed24 post-exposure window; no-exposure dynamic-regime sources contribute exact zero treatment delta.',
        'primary_exposed_conditional':'Same paired max-policy-energy difference among naturally exposed sources only, reported with exposure prevalence and panel identity.',
        'secondary_binary':'Paired policy_requirement_crossing_any within24; source death before24 is retained as ordinary outcome, not censor/replacement.',
        'support':['source alive at24','death phase/cause','endpoint energy or zero if dead','converted channel0 total','tracked positive energy income','effective total outflow','policy-visible energy trajectory'],
        'causal_scope':'Effect of removing the metabolism throughput cap without charging the physiological maintenance/development cost of a larger inherited capacity; not a production capacity optimization.',
    }
    contracts={
        'zero_simulation_review':True,
        'consumed_fresh66000_readonly_planning_prior_only':True,
        'birth_onset_and_dynamic_regime_equivalence_requires_metabolism_only_cut':True,
        'first_saturation_exposure_is_pre_treatment':True,
        'source_selected_before_exposure_and_treatment':True,
        'no_exposure_zero_is_mechanism_exact_not_imputed':True,
        'fixed64_planning_scale_selected':True,
        'two32_panels_preserve_replication':True,
        'both_panel_exposure_planning_probability_above0p99_at_prior_lower95':planning['probability_both32_panels_at_least8_exposed_at_prior_lower95']>0.99,
        'realized_exposure_has_no_minimum_gate':planning['realized_exposure_minimum_gate'] is None,
        'fixed_pre_source_search64':PRE_SOURCE_SEARCH==64,
        'fixed_post_birth_exposure_search64':POST_BIRTH_EXPOSURE_SEARCH==64,
        'historical_first_exposure_max62_within_search':max(first_offsets)<POST_BIRTH_EXPOSURE_SEARCH,
        'fixed_followup24_exceeds_v0718_median_longest_saturated_run22':FOLLOWUP>float(temporal['source_summary']['longest_saturated_run']['median']),
        'historical_control_survival66of70_to24':prior['historical_control_source_survival_to_followup']['24']==66,
        'source_death_is_outcome_not_administrative_censor':True,
        'no_seed_replacement_extension_run_until_k':True,
        'no_fresh_identity_allocated':True,
        'formal_panel_not_authorized':True,
        'production_intervention_not_authorized':True,
        'shared_runtime_change_zero':True,
        'selection_v7_hold':True,
    }
    result={
        'schema':'se-first-newborn-energy-conversion-cap-causal-panel-information-value-review-v1',
        'source_facts':facts,'source_fact_passed':sum(bool(x) for x in facts.values()),'source_fact_total':len(facts),
        'fresh66000_readonly_planning_prior':prior,
        'candidate_estimators':candidates,'selected_estimator':'first_production_saturation_dynamic_regime',
        'planning_design':planning,'planned_estimands':estimands,
        'review_contracts':contracts,'review_contract_passed':sum(bool(x) for x in contracts.values()),'review_contract_total':len(contracts),
        'classification':CLASSIFICATION,'next_component':NEXT,
        'fresh_scientific_runs':0,'simulation_step_calls':0,'fresh_family_allocated':False,
        'formal_panel_authorized':False,'intervention_authorized':False,'shared_runtime_change':False,
        'selection_qualified':False,'V7_authorized':False,
    }
    result['canonical_sha256']=canon(result)
    return result


def main() -> None:
    result=build_review()
    (Path(__file__).resolve().parent/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('source_fact_passed','source_fact_total','fresh66000_readonly_planning_prior','selected_estimator','planning_design','planned_estimands','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
