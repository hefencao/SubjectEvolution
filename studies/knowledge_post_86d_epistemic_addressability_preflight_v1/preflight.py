"""Mechanical preflight for post-86D epistemic heritable input addressability."""
from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
from typing import Callable

from se.subject_vm.config import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    subject_vm_input_port_width,
    validate_subject_vm_config,
)
from se.subject_vm.input_address_mutation import (
    SubjectVMInputPortDescriptor,
    sample_schema_factorized_input_port,
    subject_vm_input_port_descriptors,
)
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config

SCHEMA = "se-knowledge-post-86d-epistemic-addressability-preflight-v1"
CLASSIFICATION = (
    "POST_86D_EPISTEMIC_HERITABLE_INPUT_ADDRESSABILITY_MECHANICALLY_QUALIFIED_"
    "111D_BIJECTIVE_DISABLED_86D_EXACT_WIDTH_LOCAL_SHARED_IMPLEMENTATION_ADMISSION_REVIEW_NEXT"
)
NEXT = "REVIEW_POST_86D_EPISTEMIC_HERITABLE_INPUT_ADDRESSABILITY_SHARED_IMPLEMENTATION_ADMISSION"
STREAM_BASE = 700


def _root() -> Path:
    return Path(__file__).resolve().parents[2]


def _sha(path: str) -> str:
    return hashlib.sha256((_root() / path).read_bytes()).hexdigest()


def _configs():
    base = unified_subject_vm_capability_config()
    disabled = base.activation
    enabled = replace(
        disabled,
        epistemic_ingress=SubjectVMEpistemicIngressConfig(
            schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
            enabled=True,
        ),
    )
    validate_subject_vm_config(base)
    validate_subject_vm_config(replace(base, activation=enabled))
    return base, disabled, enabled


def _epistemic_path(name: str) -> tuple[str, ...]:
    if name == "epistemic-packet-present":
        return ("epistemic", "evidence", "presence")
    prefix = "epistemic-thought-token-"
    if name.startswith(prefix):
        coordinate = int(name[len(prefix) :])
        if coordinate < 0:
            raise ValueError(f"negative epistemic token coordinate: {name}")
        return ("epistemic", "evidence", "thought-token", f"coordinate-{coordinate}")
    raise ValueError(f"unclassified epistemic input port: {name}")


def candidate_descriptors(*, token_width: int = 24) -> tuple[SubjectVMInputPortDescriptor, ...]:
    """Return the study-local candidate descriptor against the accepted 86D base."""

    if token_width <= 0:
        raise ValueError("token_width must be positive")
    _, disabled, enabled = _configs()
    base = subject_vm_input_port_descriptors(disabled)
    if token_width == 24:
        names = subject_vm_input_port_names(enabled)
        if len(names) != len(base) + 25:
            raise RuntimeError("accepted epistemic suffix width drifted")
        if tuple(item.name for item in base) != names[: len(base)]:
            raise RuntimeError("epistemic suffix no longer preserves accepted 86D prefix")
        epistemic_names = names[len(base) :]
    else:
        epistemic_names = (
            "epistemic-packet-present",
            *tuple(f"epistemic-thought-token-{i}" for i in range(token_width)),
        )
    descriptors = list(base)
    for offset, name in enumerate(epistemic_names, start=len(base)):
        descriptors.append(
            SubjectVMInputPortDescriptor(flat_port=offset, name=name, path=_epistemic_path(name))
        )
    result = tuple(descriptors)
    paths = tuple(item.path for item in result)
    if len(paths) != len(set(paths)):
        raise RuntimeError("candidate descriptor paths are not bijective")
    if tuple(item.flat_port for item in result) != tuple(range(len(result))):
        raise RuntimeError("candidate descriptor flat ports are not contiguous")
    return result


def _tree(descriptors: tuple[SubjectVMInputPortDescriptor, ...]) -> dict:
    root: dict = {}
    for descriptor in descriptors:
        node = root
        for component in descriptor.path:
            node = node.setdefault(component, {})
        if "__flat_port__" in node or any(k != "__flat_port__" for k in node):
            raise RuntimeError("candidate descriptor tree leaf collision")
        node["__flat_port__"] = int(descriptor.flat_port)
    return root


def _freeze_tree(node: dict) -> tuple:
    leaf = node.get("__flat_port__")
    children = [(key, value) for key, value in node.items() if key != "__flat_port__"]
    if leaf is not None:
        if children:
            raise RuntimeError("leaf cannot have candidate children")
        return ("leaf", int(leaf))
    if not children:
        raise RuntimeError("candidate tree contains empty branch")
    return ("branch", tuple((key, _freeze_tree(value)) for key, value in sorted(children)))


def candidate_sample(
    descriptors: tuple[SubjectVMInputPortDescriptor, ...],
    *,
    disable_probability: float,
    draw: Callable[[int], float],
    stream_base: int = STREAM_BASE,
) -> int:
    q = float(disable_probability)
    if not 0.0 <= q <= 1.0:
        raise ValueError("disable probability must be in [0,1]")
    if float(draw(stream_base)) < q:
        return -1
    node = _freeze_tree(_tree(descriptors))
    depth = 0
    while node[0] == "branch":
        children = node[1]
        value = float(draw(stream_base + 1 + depth))
        if not 0.0 <= value < 1.0:
            raise ValueError("proposal draw must be in [0,1)")
        index = int(value * len(children)) % len(children)
        node = children[index][1]
        depth += 1
    return int(node[1])


def _leaf_probabilities(descriptors: tuple[SubjectVMInputPortDescriptor, ...]) -> dict[int, float]:
    out: dict[int, float] = {}

    def walk(node: tuple, mass: float) -> None:
        if node[0] == "leaf":
            out[int(node[1])] = float(mass)
            return
        children = node[1]
        child_mass = float(mass) / len(children)
        for _, child in children:
            walk(child, child_mass)

    walk(_freeze_tree(_tree(descriptors)), 1.0)
    return out


def _path_target_draws(
    descriptors: tuple[SubjectVMInputPortDescriptor, ...], path: tuple[str, ...]
) -> tuple[dict[int, float], tuple[int, ...]]:
    node = _freeze_tree(_tree(descriptors))
    values = {STREAM_BASE: 0.5}
    streams = [STREAM_BASE]
    for depth, component in enumerate(path):
        if node[0] != "branch":
            raise RuntimeError("target path ended after candidate leaf")
        children = node[1]
        names = [name for name, _ in children]
        index = names.index(component)
        stream = STREAM_BASE + 1 + depth
        values[stream] = (index + 0.5) / len(children)
        streams.append(stream)
        node = children[index][1]
    if node[0] != "leaf":
        raise RuntimeError("target path did not resolve to a candidate leaf")
    return values, tuple(streams)


def _deterministic_draw(seed: int) -> Callable[[int], float]:
    def draw(stream: int) -> float:
        value = (int(seed) * 2654435761 + int(stream) * 2246822519 + 3266489917) & 0xFFFFFFFF
        return (value % (1 << 24)) / float(1 << 24)
    return draw


def build_preflight() -> dict[str, object]:
    base, disabled_cfg, enabled_cfg = _configs()
    disabled = subject_vm_input_port_descriptors(disabled_cfg)
    enabled = candidate_descriptors(token_width=24)
    expanded = candidate_descriptors(token_width=48)
    disabled_probs = _leaf_probabilities(disabled)
    enabled_probs = _leaf_probabilities(enabled)
    expanded_probs = _leaf_probabilities(expanded)

    # Every real 111D leaf must be reachable by one deterministic valid draw path.
    reachable: dict[int, dict[str, object]] = {}
    for descriptor in enabled:
        values, streams = _path_target_draws(enabled, descriptor.path)
        used: list[int] = []
        def draw(stream: int) -> float:
            used.append(int(stream))
            return float(values[int(stream)])
        resolved = candidate_sample(enabled, disable_probability=0.0, draw=draw)
        reachable[int(descriptor.flat_port)] = {
            "resolved": int(resolved),
            "streams": used,
            "expected_streams": list(streams),
        }

    disabled_exact_samples = []
    for q in (0.0, 0.17):
        for seed in range(128):
            draw = _deterministic_draw(seed)
            production = sample_schema_factorized_input_port(
                disabled_cfg,
                disable_probability=q,
                draw=draw,
                stream_base=STREAM_BASE,
            )
            candidate = candidate_sample(
                disabled,
                disable_probability=q,
                draw=draw,
                stream_base=STREAM_BASE,
            )
            disabled_exact_samples.append(production == candidate)

    names_enabled = subject_vm_input_port_names(enabled_cfg)
    epi = [d for d in enabled if d.path[0] == "epistemic"]
    presence = next(d for d in epi if d.path[-1] == "presence")
    token = [d for d in epi if "thought-token" in d.path]
    expanded_epi = [d for d in expanded if d.path[0] == "epistemic"]
    expanded_presence = next(d for d in expanded_epi if d.path[-1] == "presence")
    expanded_token = [d for d in expanded_epi if "thought-token" in d.path]

    old_ratios = [enabled_probs[d.flat_port] / disabled_probs[d.flat_port] for d in disabled]
    token_probs = [enabled_probs[d.flat_port] for d in token]
    expanded_token_probs = [expanded_probs[d.flat_port] for d in expanded_token]

    source_facts = {
        "accepted_base_is_86d_and_epistemic_total_is_111d": (
            subject_vm_input_port_width(disabled_cfg) == 86
            and subject_vm_input_port_width(enabled_cfg) == 111
            and len(names_enabled) == 111
        ),
        "shared_descriptor_still_rejects_epistemic_before_engineering": _shared_descriptor_error(enabled_cfg)
        == "unclassified SubjectVM input port: epistemic-packet-present",
        "design_selected_structured_evidence_paths": _design_contains_selected_paths(),
        "shared_runtime_source_unchanged_by_preflight": (
            _sha("src/se/subject_vm/input_address_mutation.py")
            == _design_review()["source_sha256"]["src/se/subject_vm/input_address_mutation.py"]
        ),
        "knowledge_reservoir_readback_remains_out_of_scope": _design_excludes_reservoir(),
    }

    contracts = {
        "disabled_descriptor_exact_86d": enabled[:86] == disabled,
        "disabled_draw_behavior_exact_256_samples": all(disabled_exact_samples),
        "enabled_candidate_bijective_111d": (
            len(enabled) == 111
            and len({d.path for d in enabled}) == 111
            and tuple(d.flat_port for d in enabled) == tuple(range(111))
        ),
        "every_111d_leaf_target_draw_resolves_exact_flat_port": all(
            port == item["resolved"] for port, item in reachable.items()
        ),
        "draw_stream_schedule_exact_by_descriptor_depth": all(
            item["streams"] == item["expected_streams"] for item in reachable.values()
        ),
        "enabled_root_has_five_symmetric_families": _root_children(enabled)
        == ("base", "entity-reference", "epistemic", "objective-item", "relation-reference"),
        "old_86_leaf_probability_common_ratio_four_fifths": _all_close(old_ratios, 0.8),
        "presence_mass_is_one_tenth": abs(enabled_probs[presence.flat_port] - 0.1) < 1e-12,
        "thought_token_branch_mass_is_one_tenth": abs(sum(token_probs) - 0.1) < 1e-12,
        "token24_coordinates_permutation_symmetric": _all_close(token_probs, 1.0 / 240.0),
        "synthetic_token48_preserves_presence_and_branch_mass": (
            abs(expanded_probs[expanded_presence.flat_port] - 0.1) < 1e-12
            and abs(sum(expanded_token_probs) - 0.1) < 1e-12
        ),
        "synthetic_token48_only_redistributes_token_subtree": _all_close(
            expanded_token_probs, 1.0 / 480.0
        ),
        "candidate_paths_are_configured_schema_only": all(
            d.path[:2] == ("epistemic", "evidence") for d in epi
        ),
        "flat_runtime_resolution_preserved": max(d.flat_port for d in enabled) < 32767,
    }

    return {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "next_p0": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism": False,
        "source_facts": source_facts,
        "source_fact_passed": sum(bool(v) for v in source_facts.values()),
        "source_fact_total": len(source_facts),
        "contracts": contracts,
        "contract_passed": sum(bool(v) for v in contracts.values()),
        "contract_total": len(contracts),
        "geometry": {
            "disabled_width": len(disabled),
            "enabled_width": len(enabled),
            "root_children": list(_root_children(enabled)),
            "presence_mass": enabled_probs[presence.flat_port],
            "thought_token_branch_mass": sum(token_probs),
            "token_coordinate_mass_24d": token_probs[0],
            "presence_mass_synthetic_48d": expanded_probs[expanded_presence.flat_port],
            "thought_token_branch_mass_synthetic_48d": sum(expanded_token_probs),
            "token_coordinate_mass_48d": expanded_token_probs[0],
            "old_leaf_common_ratio": old_ratios[0],
            "presence_draw_depth": len(presence.path),
            "thought_token_draw_depth": len(token[0].path),
        },
        "source_sha256": {
            path: _sha(path)
            for path in (
                "src/se/subject_vm/input_address_mutation.py",
                "src/se/subject_vm/ports.py",
                "src/se/subject_vm/profiles.py",
                "docs/迭代/v0.623_post_86d_epistemic_input_addressability_source-first设计.md",
                "docs/迭代/v0.555_generic_subject_vm_schema_factorized_input_address_sampler_mechanism_admission_source-first审查.md",
                "docs/KNOWLEDGE_ARCHITECTURE.md",
            )
        },
    }


def _shared_descriptor_error(cfg) -> str | None:
    try:
        subject_vm_input_port_descriptors(cfg)
    except ValueError as exc:
        return str(exc)
    return None


def _design_text() -> str:
    return (_root() / "docs/迭代/v0.623_post_86d_epistemic_input_addressability_source-first设计.md").read_text(encoding="utf-8")


def _design_review() -> dict[str, object]:
    return json.loads(
        (_root() / "studies/knowledge_post_86d_epistemic_addressability_design_v1/review.json").read_text(encoding="utf-8")
    )


def _design_contains_selected_paths() -> bool:
    text = _design_text()
    return (
        "epistemic/evidence/{presence, thought-token/coordinate}" in text
        and "ADMIT_MECHANICAL_PREFLIGHT" in text
    )


def _design_excludes_reservoir() -> bool:
    text = _design_text()
    return (
        "不实现stored-copy reservoir" in text
        and "当前stored packet仍没有production long-term payload readback caller" in text
        and "不新增selector、query scheduler、truth/reputation或第二Action router" in text
    )


def _root_children(descriptors: tuple[SubjectVMInputPortDescriptor, ...]) -> tuple[str, ...]:
    return tuple(sorted(_tree(descriptors)))


def _all_close(values, expected: float, tol: float = 1e-12) -> bool:
    return all(abs(float(value) - float(expected)) < tol for value in values)


def main() -> None:
    print(json.dumps(build_preflight(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
