from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

STUDY = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("static_preconditioned_mediation_contract", STUDY / "contract.py")
assert SPEC is not None and SPEC.loader is not None
c = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(c)


def test_fresh_identity_and_budget_are_frozen_before_supply() -> None:
    audit=json.loads((STUDY/"fresh_seed_audit.json").read_text(encoding="utf-8"))
    assert audit["audit_head"]=="8b1b8dd7"
    assert audit["selected_family"]=="146xxx"
    assert audit["selected_family_git_exact_integer_token_hits"]==0
    assert audit["selected_family_external_result_text_exact_integer_token_hits"]==0
    assert audit["selected_seeds"]=={k:list(v) for k,v in c.PANEL_SEEDS.items()}
    assert len(c.PANEL_SEEDS["P1"])==len(c.PANEL_SEEDS["P2"])==32
    assert c.INITIAL_ENTITIES==24 and c.MAX_SELECTED_PER_PANEL==8
    if c.STATIC_SCREEN_RESULT_ROOT.exists():
        assert (c.STATIC_SCREEN_RESULT_ROOT / "result.json").is_file()


def test_source_recall_config_preserves_natural_k2_and_keeps_birth_mutation_off() -> None:
    cfg=c.subject_vm_config()
    assert cfg.thought_event.recall.multi_evidence_max_results==2
    assert cfg.thought_event.max_parent_count==2
    assert cfg.activation.objective_item_capacity==4
    assert len(c.effective_match_port_indices(cfg.activation))==8
    assert c.subject_vm_input_port_width(cfg.activation)==462
    assert cfg.topology_evolution.enabled is False
    assert cfg.feedback_ingress.evolution.enabled is False
    assert cfg.feedback_plasticity.evolution.enabled is False


def test_future_policy_reachability_admits_delay1_without_same_tick_phase_order() -> None:
    s=SimpleNamespace(
        node_capacity=3,
        edge_capacity=1,
        node_expressed=np.asarray([[True,True,False]],dtype=bool),
        node_output_port=np.asarray([[-1,0,-1]],dtype=np.int16),
        node_output_gate=np.asarray([[0.0,1.0,0.0]],dtype=np.float32),
        node_activation_phase=np.asarray([[5,1,0]],dtype=np.uint8),
        edge_expressed=np.asarray([[True]],dtype=bool),
        edge_source=np.asarray([[0]],dtype=np.int16),
        edge_target=np.asarray([[1]],dtype=np.int16),
        edge_phase_mask=np.asarray([[1]],dtype=np.uint8),
        edge_delay=np.asarray([[1]],dtype=np.uint8),
        edge_bandwidth=np.asarray([[1.0]],dtype=np.float32),
        edge_forward_gate=np.asarray([[0.5]],dtype=np.float32),
    )
    reachable=c.future_policy_reachable_nodes(s,0)
    assert reachable.tolist()==[True,True,False]
    s.edge_delay[0,0]=0
    assert c.future_policy_reachable_nodes(s,0).tolist()==[False,True,False]


def test_selection_rule_is_deterministic_capped_unique_and_zero_valid() -> None:
    assert c.select_descriptors([])==[]
    items=[]
    for i in range(12):
        items.append({"candidate_seed":146102 if i%2 else 146101,"source_row":11-i,"structural_sha256":f"h{i:02d}"})
    items.append(dict(items[0]))
    selected=c.select_descriptors(items)
    assert len(selected)==8
    assert len({x["structural_sha256"] for x in selected})==8
    assert selected==sorted(selected,key=lambda x:(x["candidate_seed"],x["source_row"],x["structural_sha256"]))


def test_candidate_target_is_exact_and_contains_no_fresh_supply_result() -> None:
    target=STUDY/"candidate_target.json"
    payload=json.loads(target.read_text(encoding="utf-8"))
    # After formal execution the repository may advance while the frozen target
    # continues to identify the exact prereg source bytes by Git commit.
    unsigned={k:v for k,v in payload.items() if k!="canonical_sha256"}
    assert c.canonical_sha256(unsigned)==payload["canonical_sha256"]
    assert payload["candidate_panels"]=={k:list(v) for k,v in c.PANEL_SEEDS.items()}
    assert payload["structures_per_panel"]==768 and payload["total_fixed_structures"]==1536
    assert payload["selection_rule"]["minimum_selected_per_panel"]==0
    assert payload["selection_rule"]["no_pool_widening"] is True
    assert payload["execution_contract"]["simulation_runs"]==payload["execution_contract"]["simulation_step_calls"]==0
    assert payload["future_natural_mediation_contract"]["not_executed_in_this_unit"] is True
    assert "positive_descriptors" not in json.dumps(payload,ensure_ascii=False)
    import subprocess
    for item in payload["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"2e17536b:{item['path']}"],cwd=c.PROJECT)
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]
