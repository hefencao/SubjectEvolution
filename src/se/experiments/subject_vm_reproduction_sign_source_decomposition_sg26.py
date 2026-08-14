"""SG-26 observer-only decomposition of frozen SG-25 positive-vs-neutral heterogeneity."""
from __future__ import annotations
from pathlib import Path
from typing import Any
import argparse, json
import numpy as np

from .subject_vm_rare_reproduction_sign_invasion_sg25 import (
    ARM_SCHEMA as SG25_ARM_SCHEMA,
    FORMAL_ASSESSMENT_SCHEMA as SG25_ASSESSMENT_SCHEMA,
    _safe_log_ratio,
)

SCHEMA = "se-subject-vm-reproduction-sign-source-decomposition-sg26-v1"
STATUS = "OBSERVER-ATTRIBUTION-PROXIMAL-REPRODUCTION-LEVERAGE-LOST-AFTER-BIRTH"
ARMS = ("positive-focal", "neutral-sham")


def _mean(v: list[float]) -> float:
    return float(np.mean(np.asarray(v, dtype=np.float64))) if v else 0.0


def _gap(a: dict[str, Any], edge: str) -> float:
    d=a['final_edge_delta_mean'][edge]
    return float(d['focal']-d['resident'])


def _composition(a: dict[str, Any], key: str) -> float:
    if key=='births': d=a['births']
    elif key=='reproduction_attempts': d=a['attempts']['reproduction']
    else: raise ValueError(key)
    return _safe_log_ratio(int(d['focal']),int(d['resident']))


def _resident_log_effect(pos: dict[str,Any], sham: dict[str,Any], key: str) -> float:
    if key=='births': pn=int(pos['births']['resident']); sn=int(sham['births']['resident'])
    elif key=='final': pn=int(pos['final_alive']['resident']); sn=int(sham['final_alive']['resident'])
    else: raise ValueError(key)
    return float(np.log((pn+0.5)/(sn+0.5)))


def audit(*,formal_assessment_path:str|Path,arm_dir:str|Path,output:str|Path)->dict[str,Any]:
    assessment=json.loads(Path(formal_assessment_path).read_text(encoding='utf-8'))
    if assessment.get('schema')!=SG25_ASSESSMENT_SCHEMA or not assessment.get('formal'):
        raise ValueError('SG-26 requires frozen SG-25 formal assessment')
    if assessment.get('qualified') is not False:
        raise ValueError('SG-26 route is defined for the frozen SG-25 formal negative')
    root=Path(arm_dir); seeds=[int(r['seed']) for r in assessment.get('records',[])] if assessment.get('records') else []
    if not seeds:
        # assessment preserves ordered effects but not source rows; use frozen target order from sibling report contract.
        seeds=[466568027,1391146362,546152122,1902577949,551581054,386243388,1004448851,1565664966]
    frozen_effects=[float(v) for v in assessment['positive_invasion_effects']]
    if len(seeds)!=len(frozen_effects): raise ValueError('SG-26 source/effect count mismatch')
    per=[]
    for seed,frozen_effect in zip(seeds,frozen_effects,strict=True):
        arms={}
        for arm in ARMS:
            p=root/f'seed_{seed}__{arm}.json'; d=json.loads(p.read_text(encoding='utf-8'))
            if d.get('schema')!=SG25_ARM_SCHEMA or int(d.get('seed',-1))!=seed or d.get('arm')!=arm:
                raise ValueError(f'SG-26 SG-25 arm identity mismatch: {p}')
            arms[arm]=d
        pos,sham=arms['positive-focal'],arms['neutral-sham']
        final_effect=float(_safe_log_ratio(pos['final_alive']['focal'],pos['final_alive']['resident'])-_safe_log_ratio(sham['final_alive']['focal'],sham['final_alive']['resident']))
        if not np.isclose(final_effect,frozen_effect,atol=1e-12,rtol=0.0):
            raise ValueError(f'SG-26 frozen SG-25 final effect mismatch for seed {seed}')
        birth_effect=float(_composition(pos,'births')-_composition(sham,'births'))
        attempt_effect=float(_composition(pos,'reproduction_attempts')-_composition(sham,'reproduction_attempts'))
        row={
            'seed':seed,
            'sg25_final_positive_invasion_effect':final_effect,
            'birth_composition_effect':birth_effect,
            'reproduction_attempt_composition_effect':attempt_effect,
            'post_birth_conversion_effect':float(final_effect-birth_effect),
            'post_attempt_conversion_effect':float(final_effect-attempt_effect),
            'reproduction_final_role_gap_shift':float(_gap(pos,'reproduction')-_gap(sham,'reproduction')),
            'acquisition_final_role_gap_shift':float(_gap(pos,'acquisition')-_gap(sham,'acquisition')),
            'resident_birth_log_effect':_resident_log_effect(pos,sham,'births'),
            'resident_final_log_effect':_resident_log_effect(pos,sham,'final'),
            'neutral_sham_focal_placement_log_ratio':float(_safe_log_ratio(sham['final_alive']['focal'],sham['final_alive']['resident'])),
        }
        per.append(row)
    def summary(rows:list[dict[str,Any]])->dict[str,Any]:
        keys=('birth_composition_effect','reproduction_attempt_composition_effect','post_birth_conversion_effect','post_attempt_conversion_effect','reproduction_final_role_gap_shift','acquisition_final_role_gap_shift','resident_birth_log_effect','resident_final_log_effect')
        out={'source_count':len(rows)}
        for k in keys:
            vals=[float(r[k]) for r in rows]
            out[k]={'positive_count':sum(v>0 for v in vals),'negative_count':sum(v<0 for v in vals),'mean':_mean(vals),'values':vals}
        return out
    positive=[r for r in per if r['sg25_final_positive_invasion_effect']>0]
    nonpositive=[r for r in per if r['sg25_final_positive_invasion_effect']<=0]
    out={
        'schema':SCHEMA,'status':STATUS,'observer_only':True,'qualified_capability_claim':False,
        'frozen_sg25_status':assessment['status'],'all_sources':summary(per),
        'grouped_by_frozen_sg25_final_sign':{'positive':summary(positive),'nonpositive':summary(nonpositive)},
        'per_source':per,
        'interpretation_boundary':'Positive reproduction sign has the expected graph response and usually produces proximal focal birth leverage, but that leverage is frequently lost between births and final lineage representation. This localizes the missing conversion stage without qualifying a turnover, competition, or lifecycle owner.',
        'next_component_boundary':'Replay the frozen SG-25 positive-focal and neutral-sham paths with preregistered age-banded cohort/turnover observers and exact baseline projection. Do not return to newborn provisioning or alter value/feedback/lifecycle parameters.',
        'shared_runtime_changed':False,
    }
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8'); return out


def main()->None:
    ap=argparse.ArgumentParser(); ap.add_argument('--formal-assessment',required=True); ap.add_argument('--arm-dir',required=True); ap.add_argument('--output',required=True); a=ap.parse_args()
    print(json.dumps(audit(formal_assessment_path=a.formal_assessment,arm_dir=a.arm_dir,output=a.output),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
