from pathlib import Path
import hashlib
import json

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


def test_sg38_v2_frozen_development_closes_original_physical_chain():
    import json
    report = json.loads(Path("studies/d1z_subject_vm_original_thought_attribution_sg38_v1/development_v2_report.json").read_text(encoding="utf-8"))
    assert report["schema"] == "se-subject-vm-original-thought-attribution-sg38-development-v2"
    assert report["record_count"] == 40
    assert report["qualified_development_sources"] == 2
    for source in report["sources"]:
        assert source["qualified_development"] is True
        for world in source["worlds"].values():
            for recoding in world.values():
                assert recoding["qualified_development"] is True
                assert recoding["gates"]["pre_delayed_value_carrier_isolated"] is True
                assert recoding["gates"]["no_selector_shortcut"] is True


def test_sg38_formal_strength_reuses_sg30_contract():
    from se.experiments.subject_vm_original_thought_attribution_sg38 import FormalCriteria
    criteria = FormalCriteria()
    criteria.validate()
    assert criteria.causal_gain_floor == 0.20
    assert criteria.attribution_margin_floor == 0.15
    assert criteria.causal_edge_alignment_floor == 0.25
    assert criteria.noncausal_gain_abs_ceiling == 0.20
    assert criteria.required_source_count == 7


def test_sg38_frozen_formal_evidence_keeps_scientific_sources_while_chain_doc_may_evolve():
    target_path = Path("protocols/targets/subject_vm_original_thought_attribution_sg38_v1.json")
    target = json.loads(target_path.read_text(encoding="utf-8"))
    report = json.loads(Path("studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_report.json").read_text(encoding="utf-8"))
    bindings = target["bindings"]
    frozen_paths = {
        "experiment_source_sha256": Path("src/se/experiments/subject_vm_original_thought_attribution_sg38.py"),
        "development_v2_report_sha256": Path("studies/d1z_subject_vm_original_thought_attribution_sg38_v1/development_v2_report.json"),
        "sg30_formal_target_sha256": Path("protocols/targets/subject_vm_controlled_value_temporal_attribution_sg30_v1.json"),
        "r10_source_sha256": Path("src/se/experiments/subject_vm_thought_event_sg11r10_dual_locus_manifestation.py"),
        "r13_source_sha256": Path("src/se/experiments/subject_vm_thought_event_sg11r13_physical_reencounter_manifestation.py"),
        "sg30_source_sha256": Path("src/se/experiments/subject_vm_controlled_value_temporal_attribution_sg30.py"),
    }
    for key, path in frozen_paths.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == bindings[key], key
    assert report["target_sha256"] == hashlib.sha256(target_path.read_bytes()).hexdigest()
    assert report["record_count"] == 160
    assert report["source_count"] == 8
    assert len(bindings["chain_authority_sha256"]) == 64
    chain = Path("docs/迭代/v0.193_思维链分层归因主实验链路.md").read_text(encoding="utf-8")
    assert "直接持有物品" in chain
    assert "SG-38 v2" in chain
    assert "不得替代本主实验" in chain
    assert target["claim_boundary"]["a7_or_selector_subject_path"] is False
    assert target["claim_boundary"]["proxy_experiment_substitution_allowed"] is False


def test_sg38_frozen_formal_failure_is_only_layer_specificity() -> None:
    import json
    report=json.loads(Path("studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_report.json").read_text(encoding="utf-8"))
    assessment=json.loads(Path("studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_assessment.json").read_text(encoding="utf-8"))
    assert report["record_count"] == 160
    assert assessment["status"] == "NOT-QUALIFIED-ORIGINAL-PHYSICAL-THOUGHTEVENT-LAYERED-ATTRIBUTION"
    assert assessment["qualified_source_count"] == 0
    failed={}
    combos=0
    for source in report["sources"]:
        for combo in source["combinations"].values():
            combos += 1
            for gate,ok in combo["gates"].items():
                if not ok: failed[gate]=failed.get(gate,0)+1
    assert combos == 32
    assert failed == {"noncausal_physical_gain_bounded":17,"attribution_margin":7}
    assert all(c["intact"]["causal_physical_gain"] >= 0.20 and c["intact"]["causal_edge_alignment"] >= 0.25 for s in report["sources"] for c in s["combinations"].values())
