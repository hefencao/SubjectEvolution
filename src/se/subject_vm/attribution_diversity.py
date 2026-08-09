"""SG-11E0 multi-locus attribution diversity substrate."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Iterable, Mapping, Sequence
import numpy as np

ATTRIBUTION_DIVERSITY_SCHEMA = "se-subject-vm-attribution-diversity-sg11e0-v1"

@dataclass(frozen=True)
class SubjectVMMultiLocusEpisodeRecord:
    episode_id: int
    consequence_tick: int
    candidate_event_ids: tuple[int, ...]
    candidate_eligible: tuple[bool, ...]
    objective_consequence: np.ndarray

@dataclass(frozen=True)
class SubjectVMMultiLocusCreditSelection:
    requested: bool
    selected: bool
    selected_candidate: str
    selected_event_ids: tuple[int, ...]
    candidate_scores: Mapping[str, float]
    candidate_sample_counts: Mapping[str, int]
    reason: str

def _assoc(features: np.ndarray, consequences: np.ndarray) -> float:
    x=np.asarray(features,dtype=np.float64); y=np.asarray(consequences,dtype=np.float64)
    if x.ndim!=2 or y.ndim!=2 or x.shape[0]!=y.shape[0]: raise ValueError("SG-11E0 panels must align")
    if x.shape[0]<2 or x.shape[1]<1 or y.shape[1]<1: return 0.0
    if np.any(~np.isfinite(x)) or np.any(~np.isfinite(y)): raise ValueError("SG-11E0 panels must be finite")
    xc=x-x.mean(0,keepdims=True); yc=y-y.mean(0,keepdims=True)
    xn=float(np.linalg.norm(xc)); yn=float(np.linalg.norm(yc))
    if xn<=1e-12 or yn<=1e-12: return 0.0
    return float(np.clip(np.linalg.norm(xc.T@yc)/(xn*yn),0.0,1.0))

def select_multilocus_historical_credit(records: Iterable[SubjectVMMultiLocusEpisodeRecord], *, candidate_names: Sequence[str], token_lookup: Callable[[int], np.ndarray], min_score: float=.25, min_margin: float=.10, min_samples: int=4) -> SubjectVMMultiLocusCreditSelection:
    panel=tuple(records); names=tuple(map(str,candidate_names))
    if len(names)<3 or len(set(names))!=len(names): raise ValueError("SG-11E0 requires at least three unique candidates")
    if not panel: return SubjectVMMultiLocusCreditSelection(False,False,"none",(),{n:0.0 for n in names},{n:0 for n in names},"no-episodes")
    if min_samples<2 or not 0<=min_score<=1 or not 0<=min_margin<=1: raise ValueError("SG-11E0 thresholds/samples invalid")
    for r in panel:
        if len(r.candidate_event_ids)!=len(names) or len(r.candidate_eligible)!=len(names): raise ValueError("SG-11E0 candidate width mismatch")
    scores={}; counts={}; ids={}
    for i,name in enumerate(names):
        xs=[]; ys=[]; event_ids=[]
        for r in panel:
            if not r.candidate_eligible[i]: continue
            t=np.asarray(token_lookup(int(r.candidate_event_ids[i])),dtype=np.float64)
            c=np.asarray(r.objective_consequence,dtype=np.float64)
            if t.ndim!=1 or c.ndim!=1 or np.any(~np.isfinite(t)) or np.any(~np.isfinite(c)): raise ValueError("SG-11E0 vectors invalid")
            xs.append(t.copy()); ys.append(c.copy()); event_ids.append(int(r.candidate_event_ids[i]))
        counts[name]=len(xs); ids[name]=tuple(event_ids)
        scores[name]=_assoc(np.stack(xs),np.stack(ys)) if len(xs)>=min_samples else 0.0
    qualified=[(n,scores[n]) for n in names if counts[n]>=min_samples and scores[n]>=min_score]
    if not qualified: return SubjectVMMultiLocusCreditSelection(True,False,"none",(),scores,counts,"no-qualified-candidate")
    qualified.sort(key=lambda item:item[1],reverse=True)
    best,bscore=qualified[0]; runner=max((v for n,v in scores.items() if n!=best),default=0.0)
    if bscore-runner<min_margin: return SubjectVMMultiLocusCreditSelection(True,False,"none",(),scores,counts,"ambiguous-margin")
    return SubjectVMMultiLocusCreditSelection(True,True,best,ids[best],scores,counts,"selected")

def audit_payload() -> dict[str, object]:
    return {"schema":ATTRIBUTION_DIVERSITY_SCHEMA,"minimum_candidate_count":3,"positional_tie_break":False,"single_episode_causal_identification":False,"live_write_authorized":False,"behavior_authority":False,"objective_consequence_is_scalar_reward":False}
