from pathlib import Path


from se.experiments.subject_vm_original_thought_attribution_sg38 import (
    ARMS,
    Parameters,
    _action_map,
    _contained_action,
    _exposed_action,
    _run_record,
    CONTROLLED_LOSS_FEEDBACK_PORT,
)
from se.env.object_custody import ObjectCustodyTransition
from se.policy import Action


def test_sg38_action_recoding_is_symmetric_and_semantic_free():
    for recoding in ("rest-contained", "signal-contained"):
        mapping = _action_map(recoding)
        assert mapping[_contained_action(recoding)] == int(ObjectCustodyTransition.ATTACHED_CONTAINED)
        assert mapping[_exposed_action(recoding)] == int(ObjectCustodyTransition.ATTACHED_EXPOSED)
        assert {_contained_action(recoding), _exposed_action(recoding)} == {int(Action.REST), int(Action.SIGNAL)}


def test_sg38_contract_keeps_selector_out_of_positive_path():
    Parameters().validate()
    assert "intact" in ARMS
    assert "causal-recall-cut" in ARMS
    source = Path("src/se/experiments/subject_vm_original_thought_attribution_sg38.py").read_text(encoding="utf-8")
    assert '"a7_or_selector_enters_subject_update": False' in source
    assert "SubjectVMInteractionAttributionBinder" not in source
    assert "commit_exact_historical_write" not in source
    assert '"correct_action_enters_subject_path": False' in source


def test_original_attribution_chain_document_is_not_proxy_replaceable():
    text = Path("docs/迭代/v0.193_思维链分层归因主实验链路.md").read_text(encoding="utf-8")
    assert "直接持有物品" in text
    assert "被攻击 / 发生争夺" in text
    assert "SG-30 已经拆掉 A7" in text
    assert "不得替代本主实验" in text
    assert "R10" in text and "R13" in text and "SG-30" in text


def test_sg38_defense_world_keeps_thought_parent_strictly_earlier(tmp_path):
    record = _run_record(
        seed=38001,
        world="defense-causal",
        recoding="rest-contained",
        arm="zero-value",
        runtime_dir=tmp_path / "defense",
        p=Parameters(seeds=(38001,)),
    )
    assert record["causal_ground_truth_exact"] is True
    assert record["causal_thought_found"] is True
    assert record["causal_stage"] == "stage-b"


def test_sg38_v2_isolates_delayed_material_loss_value_coordinate():
    from se.experiments.subject_vm_unified_graph_delayed_learning_g0 import RESOURCE_DELTA_0_FEEDBACK_PORT
    assert CONTROLLED_LOSS_FEEDBACK_PORT == RESOURCE_DELTA_0_FEEDBACK_PORT
    source = Path("src/se/experiments/subject_vm_original_thought_attribution_sg38.py").read_text(encoding="utf-8")
    assert '"pre_delayed_value_carrier_isolated"' in source
    assert "existence_integrity_debit" in source
    assert "actual-settled-material-loss" in source
