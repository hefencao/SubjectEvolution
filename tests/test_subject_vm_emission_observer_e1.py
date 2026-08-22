"""Smoke tests for the SUBJECT-NN-E1 read-only emission observer."""
from __future__ import annotations

import json

import pytest

from se.experiments import subject_vm_emission_observer_e1 as exp


@pytest.fixture(scope="module")
def record():
    return exp.run_record(project=None, seed=76101)


def test_record_structure_and_isolation(record) -> None:
    assert record["schema"] == exp.SCHEMA
    assert record["sample_count"] > 0
    assert len(record["samples"][0]["token"]) == record["token_width"]
    assert record["gates"]["observer_isolated"] is True
    assert record["isolation_hash_before"] == record["isolation_hash_after"]


def test_gates_present_and_supported(record) -> None:
    for gate in (
        "exposure_enough",
        "role_separation_energy_vs_partner_supply",
        "shuffle_null_separated_for_exposed",
        "observer_isolated",
    ):
        assert gate in record["gates"]
    assert record["supported"] is True
    exposed = record["exposed_coordinates"]
    assert 0 in exposed["intact"]
    assert set(exposed["take_p0"]) | set(exposed["take_p1"])
    assert not (set(exposed["intact"]) & (set(exposed["take_p0"]) | set(exposed["take_p1"])))


def test_assemble_aggregates_seed_reports(tmp_path, record) -> None:
    raw = tmp_path / "raw"
    raw.mkdir()
    payload = dict(record)
    (raw / "seed_76101.json").write_text(json.dumps(payload), encoding="utf-8")
    target = tmp_path / "target.json"
    target.write_text(json.dumps({"development_seeds": [76101]}), encoding="utf-8")
    report = exp.assemble(target=target, input_root=raw, output=tmp_path / "report.json")
    assert report["all_supported"] is True
    assert report["supported_sources"] == [76101]
