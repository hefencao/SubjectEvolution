from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import hashlib
import subprocess

import numpy as np

STUDY=Path(__file__).resolve().parent
sys.path.insert(0,str(STUDY))
import natural_contract as c
import run_natural_panel as r


def _load_candidate():
    spec=importlib.util.spec_from_file_location("v0421_candidate_contract",STUDY/"contract.py")
    assert spec is not None and spec.loader is not None
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def test_fresh_world_identity_mapping_and_horizon_are_frozen() -> None:
    audit=json.loads((STUDY/"fresh_world_seed_audit.json").read_text(encoding="utf-8"))
    assert audit["audit_head"]=="ab9064dd" and audit["selected_block"]=="162201..162212"
    assert audit["git_exact_integer_token_hits"]==audit["external_result_text_exact_integer_token_hits"]==0
    assert list(range(162201,162213))==audit["selected_world_seeds"]
    assert len(c.PAIR_SPECS)==12 and c.PANEL_TICKS==512
    assert sum(1 for x in c.PAIR_SPECS if x["structure_id"]=="S1_P1_146124_r4")==4
    if c.RESULT_ROOT.exists():
        assert len(list(c.RESULT_ROOT.glob("pair_*")))==12
        assert len(list(c.RESULT_ROOT.glob("_partial_pair_*")))==0
        assert (c.RESULT_ROOT/"panel_report.json").is_file()


def test_selected_structure_bundle_is_exact_and_has_two_edge_one_node_locus() -> None:
    payload=c.load_selected_bundle(); assert payload["bundle_sha256"]==c.SELECTED_BUNDLE_CANONICAL
    by=c.selected_structure_map(); assert tuple(by)==c.STRUCTURE_IDS
    assert sum(bool(x["designated_edge_loci"]) for x in by.values())==2
    assert sum(bool(x["designated_node_loci"]) for x in by.values())==1
    assert by["S1_P1_146124_r4"]["reader_bindings"][0]["input_port"]==357
    assert by["S2_P2_146140_r14"]["reader_bindings"][0]["input_port"]==155
    assert by["S3_P2_146149_r22"]["reader_bindings"][0]["input_port"]==459


def test_materialization_is_byte_exact_on_real_storage() -> None:
    old=_load_candidate(); selected=c.selected_structure_map()
    for sid in c.STRUCTURE_IDS:
        item=selected[sid]
        rt=old.candidate_runtime(int(item["candidate_seed"])); st=rt.storage; assert st is not None
        r.inject_selected_structure(st,0,item)
        assert r._structural_hash(st,0)==item["structural_sha256"]



def test_designated_locus_snapshots_support_edge_and_node() -> None:
    old=_load_candidate(); by=c.selected_structure_map()
    edge=by["S1_P1_146124_r4"]; rt=old.candidate_runtime(edge["candidate_seed"]); st=rt.storage; assert st is not None; r.inject_selected_structure(st,0,edge)
    assert [x["kind"] for x in r._locus_snapshots(st,0,edge)]==["edge"]
    node=by["S3_P2_146149_r22"]; rt=old.candidate_runtime(node["candidate_seed"]); st=rt.storage; assert st is not None; r.inject_selected_structure(st,0,node)
    assert [x["kind"] for x in r._locus_snapshots(st,0,node)]==["node"]

def test_neural_cut_changes_only_treated_owner_match_coordinates() -> None:
    old=_load_candidate(); item=c.selected_structure_map()["S3_P2_146149_r22"]
    rt=old.candidate_runtime(int(item["candidate_seed"])); st=rt.storage; assert st is not None
    r.inject_selected_structure(st,0,item)
    treated_entity=int(st.owner_entity_id[0]); treated_subject=int(st.owner_subject_id[0])
    collector=r.TreatedActivationCollector("source_recall_match_neural_cut",treated_entity,treated_subject,item)
    width=r.subject_vm_input_port_width(st.cfg.activation); all_indices,_=r._match_indices(st.cfg.activation)
    raw=np.arange(2*width,dtype=np.float32).reshape(2,width)/1000.0
    raw[:,all_indices]=1.0
    seen={}
    def original(storage,*args,**kwargs):
        seen["input"]=np.asarray(kwargs["input_values"]).copy()
        return SimpleNamespace(action_potentials=np.zeros((2,8),dtype=np.float32),feedback_plasticity=None)
    collector.wrapper(original)(st,rows=np.asarray([0,1],dtype=np.int32),input_values=raw.copy(),tick=2,output_width=8,cognition_ordinal=1,recalled_tokens=None,feedback_values=None)
    executed=seen["input"]
    np.testing.assert_array_equal(executed[0,all_indices],0.0)
    np.testing.assert_array_equal(executed[1],raw[1])
    nonmatch=[i for i in range(width) if i not in set(all_indices)]
    np.testing.assert_array_equal(executed[0,nonmatch],raw[0,nonmatch])
    assert collector.records[0]["neural_cut_on_treated_owner_only"] is True


def _record(serial: int, *, due: int=0, elig: str="e0", learned: str="l0", other: str="o0", base: str="b0", action: str="a0", changed: bool=False, full_elig: str="E0"):
    return {
        "record_serial":serial,"activation_call_serial":serial,"tick":serial+1,"cognition_ordinal":1,
        "owner_entity_id":1,"owner_subject_id":2,"raw_input_sha256":f"raw{serial}","nonmatch_input_sha256":f"nm{serial}","raw_context_sha256":f"ctx{serial}",
        "pre_base_state_sha256":base,"pre_learned_state_sha256":"FULL0" if serial<2 else ("FULL1" if learned!="l0" else "FULL0"),"pre_eligibility_state_sha256":full_elig,
        "pre_designated_eligibility_sha256":"e0" if serial==0 else ("e1" if serial==1 else full_elig),
        "pre_designated_learned_sha256":"l0" if serial<2 else learned,"pre_learned_excluding_designated_sha256":other,
        "raw_match_values":[1.0]+[0.0]*15,"designated_reader_due_match_count":due,
        "post_designated_eligibility_sha256":elig,"post_designated_learned_sha256":learned,"post_learned_excluding_designated_sha256":other,
        "post_base_state_sha256":base,"action_potential_sha256":action,"designated_locus_learned_changed":changed,
    }


def test_assessor_identifies_designated_locus_write_and_strict_later_output_readback() -> None:
    # record0: prefix-exact due match changes designated eligibility only.
    i0=_record(0,due=1,elig="e1",learned="l0",base="b0",action="a0")
    c0=_record(0,due=1,elig="e0",learned="l0",base="b0",action="a0")
    # record1: raw/base/learned align, eligibility may differ; ordinary designated write creates only designated learned divergence.
    i1=_record(1,elig="e1",learned="l1",other="o0",base="b1",changed=True,full_elig="E1")
    c1=_record(1,elig="e0",learned="l0",other="o0",base="b1",changed=False,full_elig="E0")
    i1["pre_learned_state_sha256"]=c1["pre_learned_state_sha256"]="FULL0"
    i1["pre_designated_learned_sha256"]=c1["pre_designated_learned_sha256"]="l0"
    # record2: learned-only reentry; everything else aligns, graph and output diverge.
    i2=_record(2,elig="e0",learned="l1",other="o0",base="b2",action="a1",full_elig="E2")
    c2=_record(2,elig="e0",learned="l0",other="o0",base="b2",action="a0",full_elig="E2")
    i2["pre_learned_state_sha256"]="FULL1"; c2["pre_learned_state_sha256"]="FULL0"
    i2["pre_designated_learned_sha256"]="l1"; c2["pre_designated_learned_sha256"]="l0"
    i2["post_base_state_sha256"]="b2x"; c2["post_base_state_sha256"]="b2y"
    base={"schema":c.ARM_SCHEMA,"pair_id":c.PAIR_SPECS[0]["pair_id"],"structure_id":c.PAIR_SPECS[0]["structure_id"],"world_seed":c.PAIR_SPECS[0]["world_seed"],"final_initial_graph_sha256":"g","treated_owner_entity_id":1,"treated_owner_subject_id":2}
    intact={**base,"condition":"intact","treated_activation_records":[i0,i1,i2]}
    cut={**base,"condition":"source_recall_match_neural_cut","treated_activation_records":[c0,c1,c2]}
    pair=c.assess_pair(intact,cut)
    assert pair["status"]=="FULL_DESIGNATED_LOCUS_OUTPUT_MEDIATION_OBSERVED"
    assert pair["prefix_exact_designated_eligibility_root"]["tick"]==1
    assert pair["designated_locus_later_write_divergence"]["tick"]==2
    assert pair["strict_later_designated_output_readback"]["tick"]==3


def test_target_exact_after_freeze() -> None:
    target=STUDY/"natural_target.json"
    payload=json.loads(target.read_text(encoding="utf-8"))
    unsigned={k:v for k,v in payload.items() if k!="canonical_sha256"}
    canonical=hashlib.sha256(json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    assert canonical==payload["canonical_sha256"]=="da384460ee1127bfc19e286ef223944f9dda14bcf47e7f8b2ee7a3947ed5aa1a"
    # Post-execution compatibility edits may change current study tests; frozen source identity is against prereg Git bytes.
    for item in payload["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"9f213eb8:{item['path']}"])
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]
    assert payload["pair_count"]==12 and payload["arm_count"]==24 and payload["planned_simulation_step_calls"]==12288
    assert payload["assessment"]["no_prevalence_or_effect_threshold"] is True
    assert payload["world_contract"]["other_initial_owners_remain_neutral_random_founders"]==23
