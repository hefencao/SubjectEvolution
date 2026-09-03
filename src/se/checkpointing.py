"""Portable project-generated full-world checkpoint bundles.

The bundle is a ZIP container with human-readable metadata and a Python pickle
payload.  Pickle is used only for trusted checkpoints produced by this project;
loading arbitrary third-party checkpoint files is unsafe and intentionally not
supported as a secure interchange format.
"""

from __future__ import annotations

from dataclasses import asdict, fields, is_dataclass
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import pickle
import sys
import zipfile
from typing import Any

import numpy as np

from . import __version__
from .subject_vm.config import SubjectVMConfig, strip_disabled_subject_vm_section
from .config_identity import strip_checkpoint_inactive_extensions


CHECKPOINT_SCHEMA = "se-full-checkpoint-v1"
_METADATA_NAME = "metadata.json"
_STATE_NAME = "state.pkl"


class CheckpointError(RuntimeError):
    """Raised when a full-world checkpoint is missing, corrupt, or incompatible."""


_RESOURCE_METABOLISM_CONFIG_FIELDS = (
    "resource_store_base_capacity",
    "resource_conversion_per_tick",
    "resource_store_decay_per_tick",
    "resource_processing_energy_per_unit",
)


def _pickle_checkpoint_state(state: dict[str, Any]) -> bytes:
    """Serialize legacy schemas without adding v0.53-only config fields.

    Older full checkpoints physically stored no D3-A fields.  Temporarily
    removing neutral defaults preserves their trusted state payload byte-for-
    byte while normal dataclass pickling elsewhere remains untouched.
    """
    config = state.get("config")
    physiology = getattr(config, "physiology", None)
    physiology_stored = vars(physiology) if physiology is not None else {}
    neutral = all(
        tuple(physiology_stored.get(name, (0.0, 0.0, 0.0, 0.0)))
        == (0.0, 0.0, 0.0, 0.0)
        for name in _RESOURCE_METABOLISM_CONFIG_FIELDS
    )
    removed: list[tuple[dict[str, Any], str, Any]] = []
    if neutral:
        for name in _RESOURCE_METABOLISM_CONFIG_FIELDS:
            if name in physiology_stored:
                removed.append((physiology_stored, name, physiology_stored.pop(name)))

    entities = getattr(config, "entities", None)
    entity_stored = vars(entities) if entities is not None else {}
    natal_neutral = (
        entity_stored.get("natal_dispersal_schema", "disabled") == "disabled"
        and float(entity_stored.get("natal_dispersal_max_distance", 0.0)) == 0.0
        and float(entity_stored.get("natal_dispersal_energy_per_distance", 0.0)) == 0.0
    )
    if natal_neutral:
        for name in (
            "natal_dispersal_schema",
            "natal_dispersal_max_distance",
            "natal_dispersal_energy_per_distance",
        ):
            if name in entity_stored:
                removed.append((entity_stored, name, entity_stored.pop(name)))
    try:
        return pickle.dumps(state, protocol=pickle.HIGHEST_PROTOCOL)
    finally:
        for owner, name, value in removed:
            owner[name] = value


def _config_sha256(config: Any) -> str:
    added_subject_vm = False
    if is_dataclass(config) and not hasattr(config, "subject_vm"):
        object.__setattr__(config, "subject_vm", SubjectVMConfig())
        added_subject_vm = True
    try:
        config_payload = asdict(config)
    finally:
        if added_subject_vm:
            object.__delattr__(config, "subject_vm")
    config_payload = strip_disabled_subject_vm_section(config_payload)
    config_payload = strip_checkpoint_inactive_extensions(config_payload)
    payload = json.dumps(config_payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _stored_dataclass_payload(value: Any) -> Any:
    """Reconstruct the dataclass payload that was physically stored in pickle.

    When an older checkpoint is unpickled against a newer dataclass, newly
    added fields are visible through class-level defaults even though they were
    not present when the checkpoint hash was created.  Walking ``__dict__``
    membership lets us reproduce the older ``asdict`` payload without
    weakening the state-payload checksum.
    """
    if is_dataclass(value) and not isinstance(value, type):
        stored = vars(value)
        return {
            field.name: _stored_dataclass_payload(stored[field.name])
            for field in fields(value)
            if field.name in stored
        }
    if isinstance(value, dict):
        return {key: _stored_dataclass_payload(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return tuple(_stored_dataclass_payload(item) for item in value)
    if isinstance(value, list):
        return [_stored_dataclass_payload(item) for item in value]
    return value


def config_sha256(config: Any) -> str:
    """Return the canonical checkpoint-compatible configuration identity."""
    return _config_sha256(config)


def _stored_config_sha256(config: Any) -> str:
    stored_payload = _stored_dataclass_payload(config)
    if isinstance(stored_payload, dict):
        strip_disabled_subject_vm_section(stored_payload)
    payload = json.dumps(
        stored_payload, ensure_ascii=False, sort_keys=True
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def write_checkpoint_bundle(
    path: str | Path,
    *,
    config: Any,
    tick: int,
    state: dict[str, Any],
    execution_backend: str,
    requested_backend: str,
) -> Path:
    """Atomically write one trusted full-world checkpoint bundle."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    state_payload = _pickle_checkpoint_state(state)
    metadata = {
        "schema": CHECKPOINT_SCHEMA,
        "project_version": __version__,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "tick": int(tick),
        "config_sha256": _config_sha256(config),
        "state_sha256": hashlib.sha256(state_payload).hexdigest(),
        "execution_backend": str(execution_backend),
        "requested_backend": str(requested_backend),
        "python": sys.version,
        "numpy": np.__version__,
        "trusted_pickle_payload": True,
    }
    temporary = destination.with_name(destination.name + ".tmp")
    with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            _METADATA_NAME,
            json.dumps(metadata, ensure_ascii=False, indent=2).encode("utf-8"),
        )
        archive.writestr(_STATE_NAME, state_payload)
    os.replace(temporary, destination)
    return destination


def read_checkpoint_bundle(path: str | Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Read and verify a trusted project-generated checkpoint bundle."""
    source = Path(path)
    if not source.is_file():
        raise CheckpointError(f"checkpoint does not exist: {source}")
    try:
        with zipfile.ZipFile(source, "r") as archive:
            metadata = json.loads(archive.read(_METADATA_NAME).decode("utf-8"))
            state_payload = archive.read(_STATE_NAME)
    except (KeyError, OSError, ValueError, zipfile.BadZipFile) as exc:
        raise CheckpointError(f"invalid checkpoint bundle: {source}") from exc
    if metadata.get("schema") != CHECKPOINT_SCHEMA:
        raise CheckpointError(
            f"unsupported checkpoint schema {metadata.get('schema')!r}; "
            f"expected {CHECKPOINT_SCHEMA!r}"
        )
    actual_hash = hashlib.sha256(state_payload).hexdigest()
    if actual_hash != metadata.get("state_sha256"):
        raise CheckpointError("checkpoint state checksum mismatch")
    try:
        state = pickle.load(io.BytesIO(state_payload))
    except Exception as exc:  # trusted project file, but report version/corruption clearly
        raise CheckpointError("checkpoint state payload could not be loaded") from exc
    if not isinstance(state, dict) or "config" not in state or "simulation" not in state:
        raise CheckpointError("checkpoint state payload is missing required sections")
    expected_config_hash = metadata.get("config_sha256")
    current_config_hash = _config_sha256(state["config"])
    if current_config_hash != expected_config_hash:
        stored_config_hash = _stored_config_sha256(state["config"])
        if stored_config_hash != expected_config_hash:
            raise CheckpointError("checkpoint embedded configuration checksum mismatch")
    if int(state["simulation"].get("tick", -1)) != int(metadata.get("tick", -2)):
        raise CheckpointError("checkpoint tick metadata does not match state payload")
    return metadata, state


__all__ = [
    "CHECKPOINT_SCHEMA",
    "CheckpointError",
    "config_sha256",
    "read_checkpoint_bundle",
    "write_checkpoint_bundle",
]
