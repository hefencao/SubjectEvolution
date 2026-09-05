"""Zero-Simulation design review for post-86D epistemic input addressability."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from typing import Iterable
import inspect

from se.subject_vm.config import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    subject_vm_input_port_width,
)
from se.subject_vm.input_address_mutation import subject_vm_input_port_descriptors
from se.subject_vm.ports import (
    SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES,
    subject_vm_input_port_names,
)
from se.subject_vm.profiles import unified_subject_vm_capability_config

SCHEMA = "se-knowledge-post-86d-epistemic-addressability-design-review-v1"
CLASSIFICATION = (
    "POST_86D_EPISTEMIC_EVIDENCE_DESCRIPTOR_DESIGNED_AS_FIFTH_ROOT_FAMILY_"
    "STRUCTURED_PRESENCE_TOKEN_SUBTREE_WIDTH_LOCAL_MECHANICAL_PREFLIGHT_NEXT"
)
NEXT = "PREFLIGHT_POST_86D_EPISTEMIC_HERITABLE_INPUT_ADDRESSABILITY"


def _root() -> Path:
    return Path(__file__).resolve().parents[2]


def _read(path: str) -> str:
    return (_root() / path).read_text(encoding="utf-8")


def _sha(path: str) -> str:
    return hashlib.sha256((_root() / path).read_bytes()).hexdigest()


def _activation_variants():
    base = unified_subject_vm_capability_config().activation
    enabled = replace(
        base,
        epistemic_ingress=SubjectVMEpistemicIngressConfig(
            schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
            enabled=True,
        ),
    )
    return base, enabled


def _current_descriptor_error(cfg) -> str | None:
    try:
        subject_vm_input_port_descriptors(cfg)
    except ValueError as exc:
        return str(exc)
    return None


def _structured_epistemic_path(name: str) -> tuple[str, ...]:
    if name == "epistemic-packet-present":
        return ("epistemic", "evidence", "presence")
    prefix = "epistemic-thought-token-"
    if name.startswith(prefix):
        coordinate = int(name[len(prefix) :])
        return (
            "epistemic",
            "evidence",
            "thought-token",
            f"coordinate-{coordinate}",
        )
    raise ValueError(f"unclassified epistemic port candidate: {name}")


def _flat_epistemic_path(name: str) -> tuple[str, ...]:
    if name not in SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES:
        raise ValueError(name)
    return ("epistemic", name)


def _synthetic_epistemic_paths(token_width: int, *, structured: bool) -> list[tuple[str, ...]]:
    names = ["epistemic-packet-present"] + [
        f"epistemic-thought-token-{index}" for index in range(int(token_width))
    ]
    path_fn = _structured_epistemic_path if structured else _flat_epistemic_path
    if not structured:
        # Synthetic names beyond production width remain structurally equivalent
        # flat siblings even though they are not current configured ABI names.
        return [("epistemic", name) for name in names]
    return [path_fn(name) for name in names]


def _tree(paths: Iterable[tuple[str, ...]]) -> dict[str, object]:
    root: dict[str, object] = {}
    for path in paths:
        node = root
        for component in path:
            child = node.setdefault(component, {})
            if not isinstance(child, dict):
                raise RuntimeError("descriptor collision")
            node = child
        if "__leaf__" in node:
            raise RuntimeError("duplicate descriptor path")
        node["__leaf__"] = True
    return root


def _leaf_probabilities(paths: Iterable[tuple[str, ...]]) -> dict[tuple[str, ...], float]:
    paths = tuple(paths)
    tree = _tree(paths)
    result: dict[tuple[str, ...], float] = {}

    def walk(node: dict[str, object], prefix: tuple[str, ...], probability: float) -> None:
        children = [(key, value) for key, value in node.items() if key != "__leaf__"]
        if node.get("__leaf__"):
            if children:
                raise RuntimeError("leaf with children")
            result[prefix] = probability
            return
        share = probability / len(children)
        for key, value in sorted(children):
            walk(value, prefix + (key,), share)

    walk(tree, (), 1.0)
    return result


def _base_paths(cfg) -> tuple[tuple[str, ...], ...]:
    return tuple(item.path for item in subject_vm_input_port_descriptors(cfg))


def _candidate_paths(cfg, *, structured: bool, token_width: int = 24) -> tuple[tuple[str, ...], ...]:
    base_paths = _base_paths(cfg)
    epi = _synthetic_epistemic_paths(token_width, structured=structured)
    return base_paths + tuple(epi)


def _root_masses(probabilities: dict[tuple[str, ...], float]) -> dict[str, float]:
    masses: defaultdict[str, float] = defaultdict(float)
    for path, probability in probabilities.items():
        masses[path[0]] += probability
    return dict(sorted(masses.items()))


def _conditional_old_leaf_ratios(
    disabled: dict[tuple[str, ...], float],
    enabled: dict[tuple[str, ...], float],
) -> list[float]:
    return [enabled[path] / disabled[path] for path in disabled]


def build_review() -> dict[str, object]:
    base, enabled = _activation_variants()
    base_paths = _base_paths(base)
    disabled_probs = _leaf_probabilities(base_paths)
    flat24_paths = _candidate_paths(base, structured=False, token_width=24)
    structured24_paths = _candidate_paths(base, structured=True, token_width=24)
    flat48_paths = _candidate_paths(base, structured=False, token_width=48)
    structured48_paths = _candidate_paths(base, structured=True, token_width=48)
    flat24 = _leaf_probabilities(flat24_paths)
    structured24 = _leaf_probabilities(structured24_paths)
    flat48 = _leaf_probabilities(flat48_paths)
    structured48 = _leaf_probabilities(structured48_paths)

    present_structured = ("epistemic", "evidence", "presence")
    token0_structured = ("epistemic", "evidence", "thought-token", "coordinate-0")
    present_flat = ("epistemic", "epistemic-packet-present")
    token0_flat = ("epistemic", "epistemic-thought-token-0")
    old_ratios = _conditional_old_leaf_ratios(disabled_probs, structured24)

    v555 = _read(
        "docs/迭代/v0.555_generic_subject_vm_schema_factorized_input_address_sampler_mechanism_admission_source-first审查.md"
    )
    v619 = _read(
        "docs/迭代/v0.619_post_packet_integration_order_and_epistemic_addressability_source-first审查.md"
    )
    knowledge = _read("docs/KNOWLEDGE_ARCHITECTURE.md")
    address_source = _read("src/se/subject_vm/input_address_mutation.py")

    source_facts = {
        "canonical_post_86d_fact_width_is_86": subject_vm_input_port_width(base) == 86,
        "accepted_epistemic_suffix_makes_111d": (
            subject_vm_input_port_width(enabled) == 111
            and len(subject_vm_input_port_names(enabled)) == 111
        ),
        "current_factorized_descriptor_still_fail_closes_on_epistemic": (
            _current_descriptor_error(enabled)
            == "unclassified SubjectVM input port: epistemic-packet-present"
        ),
        "factorized_mechanism_already_admits_sibling_symmetric_tree_prior": (
            "tree-local sibling-symmetric global resample" in v555
            and "ADMIT_DEFAULT_OFF_ENGINEERING_CONTRACT" in v555
            and "fixed family/feature weights" in v555
            and "REJECT" in v555
        ),
        "post_packet_review_requires_independent_role_neutral_epistemic_family": (
            "epistemic应是role-neutral独立family" in v619
            and "family proposal不能按“知识重要性”手工加权" in v619
        ),
        "knowledge_authority_defines_reusable_presence_plus_token_evidence_block": (
            "presence + role-neutral token" in knowledge
            and "多evidence通过bounded processing重复使用同一block" in knowledge
        ),
        "descriptor_is_configured_abi_only_not_live_outcome": (
            tuple(inspect.signature(subject_vm_input_port_descriptors).parameters) == ("cfg",)
            and tuple(inspect.signature(__import__(
                "se.subject_vm.input_address_mutation", fromlist=["sample_schema_factorized_input_port"]
            ).sample_schema_factorized_input_port).parameters)
            == ("cfg", "disable_probability", "draw", "stream_base")
            and "subject_vm_input_port_names(cfg)" in address_source
        ),
    }

    structured_root = _root_masses(structured24)
    flat_root = _root_masses(flat24)
    structured_token_branch_mass = sum(
        probability
        for path, probability in structured24.items()
        if path[:3] == ("epistemic", "evidence", "thought-token")
    )
    structured_token_branch_mass_48 = sum(
        probability
        for path, probability in structured48.items()
        if path[:3] == ("epistemic", "evidence", "thought-token")
    )

    candidates = {
        "flat_epistemic_children": {
            "path_shape": "epistemic/{presence,token-0..N-1}",
            "root_mass": flat_root["epistemic"],
            "presence_probability_token24": flat24[present_flat],
            "presence_probability_token48": flat48[present_flat],
            "token0_probability_token24": flat24[token0_flat],
            "token0_probability_token48": flat48[token0_flat],
            "presence_width_local": flat24[present_flat] == flat48[present_flat],
            "verdict": "REJECT_WIDTH_COUPLED_INTERNAL_FLATNESS",
        },
        "structured_epistemic_evidence": {
            "path_shape": "epistemic/evidence/{presence,thought-token/coordinate-N}",
            "root_mass": structured_root["epistemic"],
            "presence_probability_token24": structured24[present_structured],
            "presence_probability_token48": structured48[present_structured],
            "thought_token_branch_mass_token24": structured_token_branch_mass,
            "thought_token_branch_mass_token48": structured_token_branch_mass_48,
            "token0_probability_token24": structured24[token0_structured],
            "token0_probability_token48": structured48[token0_structured],
            "presence_width_local": (
                structured24[present_structured] == structured48[present_structured]
            ),
            "thought_token_branch_width_local": (
                structured_token_branch_mass == structured_token_branch_mass_48
            ),
            "verdict": "ADMIT_MECHANICAL_PREFLIGHT",
        },
    }

    checks = {
        "candidate_bijection_is_111_leaves": len(structured24) == 111,
        "enabled_root_has_five_symmetric_families": (
            set(structured_root)
            == {"base", "entity-reference", "relation-reference", "objective-item", "epistemic"}
            and all(abs(value - 0.2) < 1e-12 for value in structured_root.values())
        ),
        "old_four_leaf_probabilities_share_only_common_root_factor": (
            len(old_ratios) == 86
            and all(abs(value - 0.8) < 1e-12 for value in old_ratios)
        ),
        "structured_presence_has_stable_one_tenth_total_mass": (
            abs(structured24[present_structured] - 0.1) < 1e-12
            and abs(structured48[present_structured] - 0.1) < 1e-12
        ),
        "structured_token_branch_has_stable_one_tenth_total_mass": (
            abs(structured_token_branch_mass - 0.1) < 1e-12
            and abs(structured_token_branch_mass_48 - 0.1) < 1e-12
        ),
        "current_24_token_coordinates_are_symmetric": all(
            abs(probability - 1.0 / 240.0) < 1e-12
            for path, probability in structured24.items()
            if path[:3] == ("epistemic", "evidence", "thought-token")
        ),
        "token_width_expansion_only_redistributes_token_subtree": (
            abs(structured24[token0_structured] - 1.0 / 240.0) < 1e-12
            and abs(structured48[token0_structured] - 1.0 / 480.0) < 1e-12
            and structured24[present_structured] == structured48[present_structured]
        ),
        "flat_internal_candidate_fails_presence_width_locality": (
            flat24[present_flat] != flat48[present_flat]
        ),
        "disabled_descriptor_remains_exact_existing_86d": (
            len(base_paths) == 86
            and tuple(item.flat_port for item in subject_vm_input_port_descriptors(base))
            == tuple(range(86))
        ),
    }

    return {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism": False,
        "source_facts": source_facts,
        "source_fact_passed": sum(bool(value) for value in source_facts.values()),
        "source_fact_total": len(source_facts),
        "mechanical_design_checks": checks,
        "mechanical_design_checks_passed": sum(bool(value) for value in checks.values()),
        "mechanical_design_checks_total": len(checks),
        "current_descriptor_error": _current_descriptor_error(enabled),
        "candidates": candidates,
        "selected_design": {
            "root_family": "epistemic",
            "generic_modality": "evidence",
            "paths": {
                "presence": ["epistemic", "evidence", "presence"],
                "thought_token": [
                    "epistemic", "evidence", "thought-token", "coordinate-N"
                ],
            },
            "why_generic_evidence_not_packet": (
                "Heredity addresses graph-visible epistemic evidence, not the physical packet transport. "
                "Future stored-copy readback may reuse the same 25D evidence block without creating a "
                "packet-only heredity vocabulary."
            ),
            "probability_owner": (
                "existing admitted schema-tree sibling symmetry; no family weight or feature importance parameter"
            ),
            "runtime_storage_change": False,
            "flat_port_genotype_change": False,
            "knowledge_truth_semantics_added": False,
            "reservoir_readback_added": False,
        },
        "next_p0": NEXT,
        "source_sha256": {
            path: _sha(path)
            for path in (
                "src/se/subject_vm/input_address_mutation.py",
                "src/se/subject_vm/ports.py",
                "src/se/subject_vm/lifecycle.py",
                "src/se/subject_vm/profiles.py",
                "docs/迭代/v0.555_generic_subject_vm_schema_factorized_input_address_sampler_mechanism_admission_source-first审查.md",
                "docs/迭代/v0.619_post_packet_integration_order_and_epistemic_addressability_source-first审查.md",
                "docs/KNOWLEDGE_ARCHITECTURE.md",
            )
        },
    }


def main() -> None:
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
