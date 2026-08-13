from __future__ import annotations

import json
from pathlib import Path

import pytest

from se.experiments.subject_vm_reversal_oracle_exposure_isolation_g8 import (
    BASE_CONFIG,
    RECORD_SCHEMA,
    SHARD_SCHEMA,
    _assemble_target_shards,
    _parameters_from_target,
)
from se.experiments.subject_vm_short_paired_study import _canonical_sha256


TARGET = Path("protocols/targets/subject_vm_reversal_oracle_exposure_isolation_g8_v1.json")
CONFIG = Path(BASE_CONFIG)


def _synthetic_shard(path: Path, *, seed: int, target_identity: dict, panel: tuple[int, ...]) -> Path:
    payload = {
        "schema": SHARD_SCHEMA,
        "project_version": "0.193.0",
        "config": CONFIG.name,
        "config_file_sha256": json.loads(TARGET.read_text())["config_file_sha256"],
        "target_identity": target_identity,
        "formal_panel_seeds": list(panel),
        "record": {"schema": RECORD_SCHEMA, "seed": int(seed), "schemes": {}},
    }
    payload["shard_sha256"] = _canonical_sha256(payload)
    path.mkdir(parents=True)
    output = path / "source_record.json"
    output.write_text(json.dumps(payload, indent=2) + "\n")
    return output


def test_g8_target_reuses_frozen_panel_without_development_seeds() -> None:
    parameters, identity = _parameters_from_target(TARGET, CONFIG.resolve())
    assert parameters.seeds == (
        993048701,
        135340609,
        44616390,
        375396826,
        1440730150,
        279780215,
        1023628507,
        626360507,
    )
    assert not ({20301, 20302} & set(parameters.seeds))
    assert identity["target_file"] == TARGET.name


def test_g8_strict_assembler_requires_exact_target_bound_panel(tmp_path: Path) -> None:
    parameters, identity = _parameters_from_target(TARGET, CONFIG.resolve())
    shards = [
        _synthetic_shard(tmp_path / str(seed), seed=seed, target_identity=identity, panel=parameters.seeds)
        for seed in parameters.seeds
    ]
    report = _assemble_target_shards(
        CONFIG.resolve(), TARGET, [str(p) for p in reversed(shards)], tmp_path / "assembled", overwrite=False
    )
    assert [record["seed"] for record in report["records"]] == list(parameters.seeds)
    assert report["execution"]["assembled_source_shards"] == 8


def test_g8_strict_assembler_rejects_incomplete_or_duplicate_panel(tmp_path: Path) -> None:
    parameters, identity = _parameters_from_target(TARGET, CONFIG.resolve())
    shards = [
        _synthetic_shard(tmp_path / str(seed), seed=seed, target_identity=identity, panel=parameters.seeds)
        for seed in parameters.seeds
    ]
    with pytest.raises(ValueError, match="panel incomplete"):
        _assemble_target_shards(
            CONFIG.resolve(), TARGET, [str(p) for p in shards[:-1]], tmp_path / "missing", overwrite=False
        )
    with pytest.raises(ValueError, match="duplicate source shard"):
        _assemble_target_shards(
            CONFIG.resolve(), TARGET, [str(p) for p in shards[:-1]] + [str(shards[0]), str(shards[-1])],
            tmp_path / "duplicate", overwrite=False,
        )
