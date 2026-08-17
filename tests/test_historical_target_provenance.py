from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

import pytest

from se.historical_target_provenance import verify_historical_target_source_identity


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_historical_provenance_survives_later_live_source_evolution(tmp_path: Path) -> None:
    _git(tmp_path, "init")
    _git(tmp_path, "config", "user.name", "Test")
    _git(tmp_path, "config", "user.email", "test@example.invalid")
    source = tmp_path / "source.py"
    source.write_text("v1\n", encoding="utf-8")
    target = tmp_path / "target.json"
    payload = {
        "canonical_sha256": "fixture",
        "source_identity": [{"path": "source.py", "sha256": _sha(source.read_bytes())}],
    }
    target.write_text(json.dumps(payload, sort_keys=True) + "\n", encoding="utf-8")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-m", "freeze target")

    source.write_text("v2\n", encoding="utf-8")
    _git(tmp_path, "add", "source.py")
    _git(tmp_path, "commit", "-m", "evolve shared source")

    report = verify_historical_target_source_identity(project=tmp_path, target=target)
    assert report["status"] == "VERIFIED_HISTORICAL"
    assert report["source_count"] == 1
    assert report["live_source_identity_required_for_rerun"] is True


def test_historical_provenance_rejects_uncommitted_target_rewrite(tmp_path: Path) -> None:
    _git(tmp_path, "init")
    _git(tmp_path, "config", "user.name", "Test")
    _git(tmp_path, "config", "user.email", "test@example.invalid")
    source = tmp_path / "source.py"
    source.write_text("v1\n", encoding="utf-8")
    target = tmp_path / "target.json"
    target.write_text(
        json.dumps({"source_identity": [{"path": "source.py", "sha256": _sha(source.read_bytes())}]}) + "\n",
        encoding="utf-8",
    )
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-m", "freeze target")

    target.write_text('{"source_identity": [{"path": "source.py", "sha256": "' + ("0" * 64) + '"}]}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="not present in reachable Git history"):
        verify_historical_target_source_identity(project=tmp_path, target=target)
