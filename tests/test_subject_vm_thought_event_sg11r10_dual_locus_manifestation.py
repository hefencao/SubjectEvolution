from pathlib import Path

from se.experiments.subject_vm_thought_event_sg11r10_dual_locus_manifestation import (
    DEVELOPMENT_SEEDS,
    DEVELOPMENT_TICK_OFFSETS,
    Parameters,
    SEEDS,
    TICK_OFFSETS,
    _source,
    target_payload,
    verify_target,
)

TARGET = Path("protocols/targets/subject_vm_thought_event_sg11r10_dual_locus_manifestation_v1.json")


def test_sg11r10_target_is_frozen_and_development_is_excluded():
    report = verify_target(TARGET)
    assert report["valid"]
    assert report["source_count"] == 8
    assert report["development_seeds_excluded"]
    assert report["development_ticks_excluded"]
    assert len(set(SEEDS)) == len(SEEDS) == 8
    assert len(set(TICK_OFFSETS)) == len(TICK_OFFSETS) == 8
    assert set(SEEDS).isdisjoint(DEVELOPMENT_SEEDS)
    assert set(TICK_OFFSETS).isdisjoint(DEVELOPMENT_TICK_OFFSETS)
    assert target_payload()["parameters"] == Parameters().__dict__


def test_sg11r10_development_source_dual_locus_and_controls(tmp_path):
    source = _source(
        source_index=90,
        seed=DEVELOPMENT_SEEDS[0],
        tick_offset=DEVELOPMENT_TICK_OFFSETS[0],
        runtime_root=tmp_path,
        p=Parameters(),
    )
    assert source["source_qualified"]
    assert all(source["gates"].values())
    intact = [r for r in source["records"] if r["arm"] == "intact-chain"]
    exposure = [r for r in intact if r["world"] == "exposure-causal"]
    defense = [r for r in intact if r["world"] == "defense-causal"]
    assert {r["selected_stage_from_identity"] for r in exposure} == {"early"}
    assert {r["selected_event_depth_from_latest"] for r in exposure} == {4}
    assert {r["selected_stage_from_identity"] for r in defense} == {"late"}
    assert {r["selected_event_depth_from_latest"] for r in defense} == {2}
    assert all(not r["audit"]["event_id_parity_or_affine_target_mapping"] for r in intact)
    assert all(not r["audit"]["helper_target_to_actuator_mapping"] for r in intact)
    assert all(not r["audit"]["reward_value_fitness_input"] for r in intact)
