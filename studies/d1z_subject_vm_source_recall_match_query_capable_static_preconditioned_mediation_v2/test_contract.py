from __future__ import annotations
import importlib.util,json
from pathlib import Path
import numpy as np
STUDY=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('v0424_query_capable_contract',STUDY/'contract.py'); assert spec and spec.loader
c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)

def test_fresh_budget_is_frozen_before_supply():
    a=json.loads((STUDY/'fresh_seed_audit.json').read_text())
    assert a['audit_head']=='ec0e876f' and a['selected_family']=='163xxx'
    assert a['selected_range_git_exact_integer_token_hits']==a['selected_range_external_result_text_exact_integer_token_hits']==0
    assert a['selected_seeds']=={k:list(v) for k,v in c.PANEL_SEEDS.items()}
    assert len(c.PANEL_SEEDS['P1'])==len(c.PANEL_SEEDS['P2'])==32 and c.INITIAL_ENTITIES==24
    if c.RESULT_ROOT.exists():
        assert (c.RESULT_ROOT/'result.json').is_file()

def test_query_ports_are_derived_from_active_config():
    cfg=c.subject_vm_config(); assert tuple(cfg.thought_event.recall.request_emission.query_token_ports)==c.active_query_token_ports()==(20,)

def test_v1_known_positive_without_query_writer_is_rejected_by_v2():
    rt=c.candidate_runtime(146124); st=rt.storage; assert st is not None
    v1=c.V1.classifier_record(st,4); v2=c.classifier_record(st,4)
    assert v1['static_preconditioned_positive'] is True
    assert v2['query_coordinate_writer_present'] is False and v2['query_production_affordance'] is False
    assert v2['static_preconditioned_positive_v2'] is False

def test_query_affordance_accepts_configured_writer_with_ordinary_drive():
    rt=c.candidate_runtime(146124); st=rt.storage; assert st is not None; row=4
    expressed=np.flatnonzero(st.node_expressed[row]); assert expressed.size
    node=int(expressed[0]); st.node_trace_port[row,node]=np.int16(c.active_query_token_ports()[0]); st.node_trace_gate[row,node]=np.float32(1.0); st.node_bias[row,node]=np.float32(0.25)
    q=c.query_production_record(st,row)
    assert node in q['query_writer_node_indices'] and node in q['structurally_driven_query_writer_node_indices'] and q['query_production_affordance'] is True

def test_selection_rule_keeps_zero_and_caps_without_widening():
    assert c.select_descriptors([])==[]
    items=[{'candidate_seed':i,'source_row':0,'structural_sha256':f'h{i}'} for i in range(20)]
    assert len(c.select_descriptors(items))==8
