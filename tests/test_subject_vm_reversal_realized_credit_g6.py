from pathlib import Path

from se.experiments.subject_vm_reversal_realized_credit_g6 import Parameters, run


def test_g6_observer_replays_without_subject_intervention(tmp_path: Path) -> None:
    report = run(
        "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json",
        tmp_path / "g6",
        parameters=Parameters(seeds=(20201,)),
        max_workers=1,
    )
    record = report["records"][0]
    assert record["subject_path_changed"] is False
    assert record["observer_writes_back"] is False
    assert record["terminal_or_latest_selector"] is False
    for payload in record["schemes"].values():
        diagnostic = payload["phase2_diagnostic"]
        assert diagnostic["decision_count"] == 12 * 24
        assert diagnostic["subject_path_changed"] is False
        assert diagnostic["observer_only"] is True
        fractions = (
            diagnostic["terminal_correct_fraction"]
            + diagnostic["terminal_old_mapping_fraction"]
            + diagnostic["terminal_other_action_fraction"]
        )
        assert abs(fractions - 1.0) < 1e-12


def test_g6_target_is_bound_to_source_and_g4_contract() -> None:
    import json
    from se.experiments.subject_vm_reversal_realized_credit_g6 import _parameters_from_target
    target = Path("protocols/targets/subject_vm_reversal_realized_credit_g6_v1.json")
    params, ident = _parameters_from_target(target, Path("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json").resolve())
    assert len(params.seeds) == 8
    assert ident["target_schema"].endswith("g6-target-v1")


def test_g6_target_shards_require_complete_exact_panel(tmp_path: Path, monkeypatch) -> None:
    import se.experiments.subject_vm_reversal_realized_credit_g6 as g6
    config = Path("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json").resolve()
    target = Path("protocols/targets/subject_vm_reversal_realized_credit_g6_v1.json").resolve()
    monkeypatch.setattr(g6, "_run_source", lambda _c, seed, _p: {"schema": g6.RECORD_SCHEMA, "seed": int(seed), "schemes": {}})
    shard = tmp_path / "one"
    g6._write_target_source_shard(config, target, 993048701, shard, overwrite=True)
    try:
        g6._assemble_target_shards(config, target, [str(shard)], tmp_path / "assembled", overwrite=True)
    except ValueError as exc:
        assert "panel incomplete" in str(exc)
    else:
        raise AssertionError("incomplete G6 formal panel must not assemble")
