from __future__ import annotations
import copy
from pathlib import Path
import sys
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import runner_core as R
from se.execution import DeterministicActionConflictResolver


def test_v2_source_never_defines_or_injects_custom_conflict_resolver() -> None:
    text=(HERE/'runner_core.py').read_text()
    assert 'class RecordingConflictResolver' not in text
    assert 'conflict_resolver=' not in text
    assert 'resolver.resolve = wrapped' in text
    assert 'del resolver.__dict__["resolve"]' in text
    assert 'save_full_checkpoint' not in text  # checkpoint writes owned by preflight/formal runner outside observer context


def test_builtin_resolver_identity_survives_ephemeral_instance_override() -> None:
    resolver=DeterministicActionConflictResolver(R.build_config(409101,ticks=2))
    assert isinstance(resolver,DeterministicActionConflictResolver)
    original=resolver.resolve
    def wrapped(snapshot,intents,harvest_allocator): return original(snapshot,intents,harvest_allocator)
    resolver.resolve=wrapped
    assert isinstance(resolver,DeterministicActionConflictResolver)
    assert 'resolve' in resolver.__dict__
    del resolver.__dict__['resolve']
    assert 'resolve' not in resolver.__dict__
    assert getattr(resolver.resolve,'__func__',None) is getattr(original,'__func__',None)


def test_semantic_leaf_exact_comparator_still_rejects_value_and_dtype_drift() -> None:
    base={'f':np.asarray([1.0,np.nan],dtype=np.float32),'i':np.asarray([1,2],dtype=np.int32)}
    assert R.semantic_leaf_exact_report(base,copy.deepcopy(base))['passed'] is True
    value=copy.deepcopy(base);value['f'][0]=np.float32(1.0002)
    assert R.semantic_leaf_exact_report(base,value)['reason']=='semantic-leaf-value-mismatch'
    dtype=copy.deepcopy(base);dtype['i']=dtype['i'].astype(np.int64)
    assert R.semantic_leaf_exact_report(base,dtype)['reason']=='semantic-leaf-dtype-mismatch'


def test_preflight_hard_gate_precedes_any_fresh_identity() -> None:
    text=(HERE/'mechanical_preflight.py').read_text()
    assert 'HISTORICAL_SEED = 409101' in text
    assert 'fresh_seed_selection_performed": False' in text
    assert 'scientific_effect_assessment_performed": False' in text
    assert 'EXPECTED_FIRST_EFFECTIVE_TICK = 131' in text
    assert 'independent.save_full_checkpoint' in text
    assert 'joint.save_full_checkpoint' in text
    assert not (HERE/'fresh_seed_audit.json').exists()
    assert not (HERE/'target.json').exists()
