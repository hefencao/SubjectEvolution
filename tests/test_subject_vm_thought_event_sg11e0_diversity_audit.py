from pathlib import Path
import hashlib
import json
import pytest

from se.policy import Action
from se.subject_vm.attribution_diversity import audit_payload
from se.experiments.subject_vm_thought_event_sg11e0_diversity_audit import CANDIDATE_NAMES, run_smoke

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture(scope="module")
def report(tmp_path_factory):
    return run_smoke(output=tmp_path_factory.mktemp("sg11e0")/"smoke")

def test_sg11e0_selects_causal_candidate_among_five(report):
    e=report["worlds"]["exposure-causal"]; d=report["worlds"]["defense-causal"]
    assert e["candidate_count"]==d["candidate_count"]==5
    assert e["distractor_count"]==d["distractor_count"]==3
    assert e["intact"]["selected_candidate"]=="exposure-state"
    assert d["intact"]["selected_candidate"]=="defense-state"
    assert e["intact"]["candidate_scores"]["exposure-state"]>0.99
    assert d["intact"]["candidate_scores"]["defense-state"]>0.99
    for name in ("pre-context-distractor","transition-distractor","post-context-distractor"):
        assert e["intact"]["candidate_scores"][name]<0.01
        assert d["intact"]["candidate_scores"][name]<0.01

def test_sg11e0_candidate_order_is_not_tie_break(report):
    for world,expected in (("exposure-causal","exposure-state"),("defense-causal","defense-state")):
        a=report["worlds"][world]["intact"]; b=report["worlds"][world]["candidate_order_permuted"]
        assert a["selected_candidate"]==b["selected_candidate"]==expected
        assert a["candidate_scores"]==b["candidate_scores"]

def test_sg11e0_causal_cut_returns_none_not_distractor(report):
    for world in ("exposure-causal","defense-causal"):
        r=report["worlds"][world]["causal_candidate_cut"]
        assert r["selected"] is False and r["selected_candidate"]=="none"
        assert r["reason"]=="no-qualified-candidate"

def test_sg11e0_parent_linked_multi_event_candidate_chains(report):
    assert len(CANDIDATE_NAMES)==5
    for world in ("exposure-causal","defense-causal"):
        assert report["worlds"][world]["thought_event_parent_links"]==32

def test_sg11e0_audits_underlying_breadth_without_expanding_action_enum(report):
    a=report["underlying_substrate_audit"]
    assert a["thought_event_token_width"]==32
    assert a["thought_event_max_parent_count"]==4
    assert a["global_action_count"]==len(Action)==8
    assert a["sg11a_to_d_historical_candidate_count"]==2
    assert a["sg11d_experiment_actuator_count"]==2
    g=report["behavior_diversity_gate"]
    assert g["minimum_competing_behavior_candidates_for_next_qualification"]==5
    assert g["global_action_enum_expansion_required"] is False
    assert g["ordinary_runtime_owner_built"] is False

def test_sg11e0_audit_denies_write_and_behavior_authority():
    a=audit_payload()
    assert a["minimum_candidate_count"]==3
    assert a["positional_tie_break"] is False
    assert a["live_write_authorized"] is False
    assert a["behavior_authority"] is False

def test_sg11e0_decision_identity_is_canonical():
    for name in ("subject_vm_thought_event_sg11e0_attribution_action_diversity_v1.json","subject_vm_thought_event_causal_attribution_behavioral_rewrite_design_v1.json"):
        p=ROOT/"protocols/decisions"/name; o=json.loads(p.read_text(encoding="utf-8")); recorded=o.pop("decision_sha256")
        encoded=json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
        assert hashlib.sha256(encoded).hexdigest()==recorded
