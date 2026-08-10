from __future__ import annotations

from pathlib import Path

from se.experiments.catalytic_endogenous_initiator_i0 import (
    Parameters,
    SEEDS,
    TICK_OFFSETS,
    _run_sources,
    _source,
    verify_target,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/catalytic_endogenous_initiator_i0_v1.json"


def test_cat_i0_target_is_frozen_and_offsets_are_unique() -> None:
    checked = verify_target(TARGET)
    assert checked["valid"], checked
    assert len(set(SEEDS)) == 8
    assert len(set(TICK_OFFSETS)) == 8
    assert "max_workers" not in TARGET.read_text(encoding="utf-8")


def test_cat_i0_ordinary_owner_exposes_gain_loss_and_noninitiation(tmp_path: Path) -> None:
    source = _source(
        source_index=0,
        seed=SEEDS[0],
        tick_offset=TICK_OFFSETS[0],
        runtime_root=tmp_path,
        p=Parameters(),
    )
    assert source["source_qualified"], source["gates"]
    exposed = source["arms"]["transfer-exposed"]
    contained = source["arms"]["transfer-contained"]
    none = source["arms"]["none-contained"]
    assert exposed["actor_intents"] == contained["actor_intents"] == Parameters().episodes
    assert contained["actor_not_detected"] == 0
    assert contained["actor_contested_losses"] >= Parameters().minimum_contained_lost_attempts
    assert contained["requester_integrity_damage_total"] > exposed["requester_integrity_damage_total"]
    assert exposed["material_gain_channel0"] >= Parameters().minimum_exposed_material_gain
    assert contained["material_gain_channel0"] < exposed["material_gain_channel0"]
    assert none["actor_intents"] == 0
    assert none["requester_integrity_damage_total"] == 0.0
    assert all(arm["explicit_staging_settlements"] == 0 for arm in source["arms"].values())


def test_cat_i0_parallel_sources_are_canonically_ordered(monkeypatch, tmp_path: Path) -> None:
    import se.experiments.catalytic_endogenous_initiator_i0 as mod

    def fake_source(*, source_index, seed, tick_offset, runtime_root, p):
        return {"source_index": int(source_index), "seed": int(seed)}

    class FakeExecutor:
        def __init__(self, *, max_workers):
            self.max_workers = max_workers

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def map(self, fn, jobs):
            return [fn(job) for job in reversed(list(jobs))]

    monkeypatch.setattr(mod, "_source", fake_source)
    sequential = _run_sources(runtime_root=tmp_path / "seq", p=Parameters(), max_workers=1)
    monkeypatch.setattr(mod, "ProcessPoolExecutor", FakeExecutor)
    parallel = _run_sources(runtime_root=tmp_path / "par", p=Parameters(), max_workers=8)
    assert [row["source_index"] for row in sequential] == list(range(8))
    assert [row["source_index"] for row in parallel] == list(range(8))
    assert [(row["source_index"], row["seed"]) for row in parallel] == list(enumerate(SEEDS))
