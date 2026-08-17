from __future__ import annotations
import json
from pathlib import Path

from se.experiments import subject_vm_sg57_physical_seed_replication_psr01 as psr
from se.analysis.subject_vm_sg57_physical_seed_replication_assessor import _pair

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'studies/d1z_subject_vm_sg57_physical_seed_replication_psr01_v1/target.json'
MANIFEST=ROOT/'studies/d1z_subject_vm_sg57_physical_seed_replication_psr01_v1/frozen/sg57_final_population_carriers.json'

def test_target_verifies_and_freezes_all_165_entities() -> None:
    out=psr.verify_target(project=ROOT,target=TARGET)
    assert out['status']=='VERIFIED'
    target=json.loads(TARGET.read_text()); manifest=json.loads(MANIFEST.read_text())
    assert sum(len(x['final_population']) for x in manifest['sources'])==165
    assert all(len(x['fresh_physical_seeds'])==2 for x in target['sources'])
    originals={int(x['original_physical_seed']) for x in target['sources']}
    fresh={int(v) for x in target['sources'] for v in x['fresh_physical_seeds']}
    assert originals.isdisjoint(fresh)

def test_data_only_pair_formula_reweights_early_to_late() -> None:
    exposure={'causal_edge_alignment':0.6,'noncausal_edge_alignment':0.1,'causal_contained_gain':0.7,'noncausal_contained_gain':0.0}
    defense={'causal_edge_alignment':0.5,'noncausal_edge_alignment':0.0,'causal_contained_gain':0.6,'noncausal_contained_gain':0.1}
    m=_pair(exposure,defense)
    assert m['edge_reweight_exposure_to_defense']>0
    assert m['physical_reweight_exposure_to_defense']>0
