"""Role-neutral factorized proposal geometry for SubjectVM input addresses."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Callable

from .config import SubjectVMActivationConfig
from .ports import (
    SUBJECT_VM_INPUT_PORTS,
    subject_vm_input_port_names,
)


@dataclass(frozen=True)
class SubjectVMInputPortDescriptor:
    """Canonical structural address for one configured flat input port."""

    flat_port: int
    name: str
    path: tuple[str, ...]


def _input_port_path(name: str) -> tuple[str, ...]:
    if name in SUBJECT_VM_INPUT_PORTS:
        return ("base", name)
    if name.startswith("entity-reference-"):
        rest = name[len("entity-reference-") :]
        slot, feature = rest.split("-", 1)
        return ("entity-reference", f"slot-{slot}", feature)
    if name.startswith("relation-reference-"):
        rest = name[len("relation-reference-") :]
        slot, feature = rest.split("-", 1)
        prefix = ("relation-reference", f"slot-{slot}")
        if feature in {"present", "staleness-fraction"}:
            return prefix + ("meta", feature)
        if feature.startswith("source-slot-"):
            return prefix + ("source-slot", f"slot-{feature[len('source-slot-'):]}")
        if feature.startswith("target-slot-"):
            return prefix + ("target-slot", f"slot-{feature[len('target-slot-'):]}")
        raise ValueError(f"unclassified SubjectVM relation input port: {name}")
    if name == "epistemic-packet-present":
        return ("epistemic", "evidence", "presence")
    if name.startswith("epistemic-thought-token-"):
        coordinate = name[len("epistemic-thought-token-") :]
        if not coordinate.isdigit():
            raise ValueError(f"unclassified SubjectVM epistemic input port: {name}")
        return ("epistemic", "evidence", "thought-token", f"coordinate-{coordinate}")
    if not name.startswith("objective-item-"):
        raise ValueError(f"unclassified SubjectVM input port: {name}")
    rest = name[len("objective-item-") :]
    item_slot, feature = rest.split("-", 1)
    prefix = ("objective-item", f"slot-{item_slot}")
    if feature in {"item-present", "item-feasible", "item-residual", "item-age-fraction"}:
        return prefix + ("core-item", feature)
    if feature.startswith("world-feedback-"):
        return prefix + ("world-feedback", feature[len("world-feedback-") :])
    if feature.startswith("target-reference-slot-"):
        return prefix + ("target-address", f"entity-slot-{feature[len('target-reference-slot-'):]}")
    if feature.startswith("parent-reference-item-"):
        return prefix + ("parent-address", f"item-slot-{feature[len('parent-reference-item-'):]}")
    if feature.startswith("candidate-action-"):
        return prefix + ("candidate-action", f"action-{feature[len('candidate-action-'):]}")
    if feature.startswith("candidate-argument-"):
        tail = feature[len("candidate-argument-") :]
        argument_slot, component = tail.split("-", 1)
        if component.startswith("coordinate-"):
            return prefix + (
                "candidate-argument",
                f"argument-{argument_slot}",
                "coordinate",
                f"coordinate-{component[len('coordinate-'):]}",
            )
        if component == "value":
            return prefix + ("candidate-argument", f"argument-{argument_slot}", "value", "value")
        raise ValueError(f"unclassified SubjectVM candidate argument input port: {name}")
    if feature.startswith("relation-reference-slot-"):
        return prefix + ("relation-context", f"relation-slot-{feature[len('relation-reference-slot-'):]}")
    if feature.startswith("source-recall-position-") and feature.endswith("-match"):
        position = feature[len("source-recall-position-") : -len("-match")]
        return prefix + ("source-recall-match", f"position-{position}", "match")
    raise ValueError(f"unclassified SubjectVM objective input port: {name}")


@lru_cache(maxsize=64)
def subject_vm_input_port_descriptors(
    cfg: SubjectVMActivationConfig,
) -> tuple[SubjectVMInputPortDescriptor, ...]:
    """Return a config-derived structural descriptor bijective with flat ports."""

    names = subject_vm_input_port_names(cfg)
    descriptors = tuple(
        SubjectVMInputPortDescriptor(flat_port=index, name=name, path=_input_port_path(name))
        for index, name in enumerate(names)
    )
    paths = tuple(item.path for item in descriptors)
    if len(set(paths)) != len(paths):
        raise RuntimeError("SubjectVM input descriptor paths must be unique")
    return descriptors


@lru_cache(maxsize=64)
def _descriptor_tree(cfg: SubjectVMActivationConfig) -> tuple:
    root: dict[str, object] = {}
    for descriptor in subject_vm_input_port_descriptors(cfg):
        node = root
        for component in descriptor.path:
            child = node.setdefault(component, {})
            if not isinstance(child, dict):
                raise RuntimeError("SubjectVM input descriptor tree collision")
            node = child
        if "__flat_port__" in node or any(key != "__flat_port__" for key in node):
            raise RuntimeError("SubjectVM input descriptor leaf collision")
        node["__flat_port__"] = int(descriptor.flat_port)

    def freeze(node: dict[str, object]) -> tuple:
        leaf = node.get("__flat_port__")
        children = [(key, value) for key, value in node.items() if key != "__flat_port__"]
        if leaf is not None:
            if children:
                raise RuntimeError("SubjectVM input descriptor leaf cannot have children")
            return ("leaf", int(leaf))
        if not children:
            raise RuntimeError("SubjectVM input descriptor tree contains an empty node")
        return ("branch", tuple((key, freeze(value)) for key, value in sorted(children)))

    return freeze(root)


def sample_schema_factorized_input_port(
    cfg: SubjectVMActivationConfig,
    *,
    disable_probability: float,
    draw: Callable[[int], float],
    stream_base: int,
) -> int:
    """Sample one flat port via sibling-symmetric traversal of the ABI descriptor."""

    q = float(disable_probability)
    if not 0.0 <= q <= 1.0:
        raise ValueError("SubjectVM input disable probability must be in [0, 1]")
    if float(draw(int(stream_base))) < q:
        return -1
    node = _descriptor_tree(cfg)
    depth = 0
    while node[0] == "branch":
        children = node[1]
        if not children:
            raise RuntimeError("SubjectVM input descriptor branch cannot be empty")
        value = float(draw(int(stream_base) + 1 + depth))
        if not 0.0 <= value < 1.0:
            raise ValueError("SubjectVM input proposal draw must be in [0, 1)")
        index = int(value * len(children)) % len(children)
        node = children[index][1]
        depth += 1
    return int(node[1])


__all__ = [
    "SubjectVMInputPortDescriptor",
    "sample_schema_factorized_input_port",
    "subject_vm_input_port_descriptors",
]
