from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import run_review as R


def review():
    return R.build_review()


def test_zero_simulation_and_frozen_identities() -> None:
    x=review()
    assert x['simulation_runs']==0 and x['simulation_step_calls']==0 and x['source_reruns']==0
    assert x['formal_reassessment_performed'] is False
    assert x['assessment_canonical_sha256']==R.ASSESSMENT_CANONICAL
    assert x['raw_record_identity_digest_recorded_v0519']==R.RAW_IDENTITY_DIGEST
    assert x['artifact_manifest_raw_files_verified']==32


def test_plus256_decorrelation_is_contact_dilution_not_heterotypic_creation() -> None:
    x=review()['spatial_checkpoints']['256']
    assert x['alive_count_each_arm_each_source']==64
    assert x['totals']['T_local_edges']==1111.0 and x['totals']['C_local_edges']==1367.0
    assert x['totals']['T_heterotypic_edges']==113.0 and x['totals']['C_heterotypic_edges']==108.0
    assert x['parent_child_mean_cell_distance_delta']['positive']==26
    assert x['different_class_neighbor_fraction_delta']['positive']==13
    assert x['different_class_neighbor_fraction_delta']['negative']==16


def test_heterotypic_edges_do_not_sustain_gain() -> None:
    x=review()['spatial_checkpoints']
    assert x['512']['totals']['T_heterotypic_edges']==75.0 and x['512']['totals']['C_heterotypic_edges']==93.0
    assert x['1024']['totals']['T_heterotypic_edges']==62.0 and x['1024']['totals']['C_heterotypic_edges']==68.0


def test_joint_transaction_remains_active_but_cross_structural_does_not_increase() -> None:
    r=review()['reproduction_funnel']
    assert r['births_equals_successful_reproduce_intents_minus_two_parent_events_source_exact_count']==32
    assert r['totals']['T_reproduction_accepted']==1731 and r['totals']['C_reproduction_accepted']==1770
    assert r['totals']['T_two_parent']==62 and r['totals']['C_two_parent']==50
    assert r['totals']['T_cross_structural_two_parent']==3 and r['totals']['C_cross_structural_two_parent']==3
    assert r['aggregate_joint_acting_parent_participation_fraction_T'] > r['aggregate_joint_acting_parent_participation_fraction_C']


def test_candidacy_instrumentation_gap_is_explicit() -> None:
    s=review()['source_contract']
    assert s['frozen_raw_has_per_tick_reproduction_eligible'] is False
    assert s['frozen_raw_has_per_tick_reproduction_proposals'] is False
    assert s['frozen_raw_has_successful_reproduce_intent_total'] is True
    assert 'cannot be reconstructed exactly' in s['candidacy_gap']


def test_no_result_conditioned_retuning_or_mechanism_admission() -> None:
    x=review()
    assert x['parameter_changes']==0
    assert x['next_p0']==R.NEXT
    assert x['selection_qualification'] is False and x['V7_authorized'] is False
    assert 'directly admit reproduction-specific active mate search' in x['rejected_shortcuts']
