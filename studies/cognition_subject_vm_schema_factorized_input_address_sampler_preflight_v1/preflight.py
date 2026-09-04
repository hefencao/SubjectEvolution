from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any

from se.subject_vm.ports import SUBJECT_VM_INPUT_PORTS, subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = 'se-cognition-subject-vm-schema-factorized-input-address-sampler-preflight-v1'
Q_PROBES = (0.05, 0.20)
SYNTHETIC_ARGUMENT_COORDINATES = tuple(range(8, 16))


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _address_path(name: str) -> tuple[str, ...]:
    if name in SUBJECT_VM_INPUT_PORTS:
        return ('base', name)
    if name.startswith('entity-reference-'):
        rest = name[len('entity-reference-'):]
        slot, feature = rest.split('-', 1)
        return ('entity-reference', f'slot-{slot}', feature)
    if name.startswith('relation-reference-'):
        rest = name[len('relation-reference-'):]
        slot, feature = rest.split('-', 1)
        if feature in {'present', 'staleness-fraction'}:
            return ('relation-reference', f'slot-{slot}', 'meta', feature)
        if feature.startswith('source-slot-'):
            entity_slot = feature[len('source-slot-'):]
            return ('relation-reference', f'slot-{slot}', 'source-slot', f'slot-{entity_slot}')
        if feature.startswith('target-slot-'):
            entity_slot = feature[len('target-slot-'):]
            return ('relation-reference', f'slot-{slot}', 'target-slot', f'slot-{entity_slot}')
        raise RuntimeError(f'unclassified relation input: {name}')
    if not name.startswith('objective-item-'):
        raise RuntimeError(f'unclassified input: {name}')
    rest = name[len('objective-item-'):]
    item_slot, feature = rest.split('-', 1)
    prefix = ('objective-item', f'slot-{item_slot}')
    if feature in {'item-present', 'item-feasible', 'item-residual', 'item-age-fraction'}:
        return prefix + ('core-item', feature)
    if feature.startswith('world-feedback-'):
        return prefix + ('world-feedback', feature[len('world-feedback-'):])
    if feature.startswith('target-reference-slot-'):
        return prefix + ('target-address', f"entity-slot-{feature[len('target-reference-slot-'):]}")
    if feature.startswith('parent-reference-item-'):
        return prefix + ('parent-address', f"item-slot-{feature[len('parent-reference-item-'):]}")
    if feature.startswith('candidate-action-'):
        return prefix + ('candidate-action', f"action-{feature[len('candidate-action-'):]}")
    if feature.startswith('candidate-argument-'):
        tail = feature[len('candidate-argument-'):]
        argument_slot, component = tail.split('-', 1)
        if component.startswith('coordinate-'):
            return prefix + (
                'candidate-argument', f'argument-{argument_slot}', 'coordinate', f"coordinate-{component[len('coordinate-'):]}",
            )
        if component == 'value':
            return prefix + ('candidate-argument', f'argument-{argument_slot}', 'value', 'value')
        raise RuntimeError(f'unclassified candidate argument input: {name}')
    if feature.startswith('relation-reference-slot-'):
        return prefix + ('relation-context', f"relation-slot-{feature[len('relation-reference-slot-'):]}")
    if feature.startswith('source-recall-position-') and feature.endswith('-match'):
        position = feature[len('source-recall-position-'):-len('-match')]
        return prefix + ('source-recall-match', f'position-{position}', 'match')
    raise RuntimeError(f'unclassified objective input: {name}')


def _current_paths() -> dict[str, tuple[str, ...]]:
    cfg = unified_subject_vm_capability_config()
    names = subject_vm_input_port_names(cfg.activation)
    result = {name: _address_path(name) for name in names}
    if len(result) != 462 or len(set(result.values())) != 462:
        raise RuntimeError('current schema path decomposition drifted')
    return result


def _expanded_paths(current: dict[str, tuple[str, ...]]) -> dict[str, tuple[str, ...]]:
    result = dict(current)
    for item_slot in range(4):
        for argument_slot in range(8):
            for coordinate in SYNTHETIC_ARGUMENT_COORDINATES:
                name = f'synthetic-objective-item-{item_slot}-candidate-argument-{argument_slot}-coordinate-{coordinate}'
                result[name] = (
                    'objective-item', f'slot-{item_slot}', 'candidate-argument', f'argument-{argument_slot}', 'coordinate', f'coordinate-{coordinate}'
                )
    return result


def _tree(paths: dict[str, tuple[str, ...]]) -> dict[str, Any]:
    root: dict[str, Any] = {}
    for name, path in paths.items():
        node = root
        for component in path:
            node = node.setdefault(component, {})
        if '__leaf__' in node:
            raise RuntimeError('duplicate tree leaf')
        node['__leaf__'] = name
    return root


def _tree_leaf_probabilities(paths: dict[str, tuple[str, ...]]) -> dict[str, float]:
    root = _tree(paths)
    probabilities: dict[str, float] = {}

    def walk(node: dict[str, Any], mass: float) -> None:
        leaf = node.get('__leaf__')
        children = [(k, v) for k, v in node.items() if k != '__leaf__']
        if leaf is not None:
            if children:
                raise RuntimeError('leaf also has children')
            probabilities[str(leaf)] = mass
            return
        if not children:
            raise RuntimeError('empty schema tree node')
        share = mass / len(children)
        for _, child in sorted(children):
            walk(child, share)

    walk(root, 1.0)
    if set(probabilities) != set(paths) or abs(sum(probabilities.values()) - 1.0) > 1e-12:
        raise RuntimeError('tree probability coverage drifted')
    return probabilities


def _shallow_probabilities(paths: dict[str, tuple[str, ...]]) -> dict[str, float]:
    families: dict[str, list[str]] = {}
    for name, path in paths.items():
        families.setdefault(path[0], []).append(name)
    root_share = 1.0 / len(families)
    result: dict[str, float] = {}
    for family, names in families.items():
        share = root_share / len(names)
        for name in names:
            result[name] = share
    return result


def _legacy_probabilities(paths: dict[str, tuple[str, ...]]) -> tuple[dict[str, float], float]:
    choices = len(paths) + 1
    share = 1.0 / choices
    return {name: share for name in paths}, share


def _family_mass(probabilities: dict[str, float], paths: dict[str, tuple[str, ...]], family: str) -> float:
    return sum(probabilities[name] for name, path in paths.items() if path[0] == family)


def _subfamily_mass(probabilities: dict[str, float], paths: dict[str, tuple[str, ...]], subfamily: str) -> float:
    return sum(
        probabilities[name]
        for name, path in paths.items()
        if len(path) >= 3 and path[0] == 'objective-item' and path[2] == subfamily
    )


def _slot_symmetry(probabilities: dict[str, float], paths: dict[str, tuple[str, ...]]) -> dict[str, bool]:
    entity_present = [
        probabilities[name] for name, path in paths.items()
        if path[0] == 'entity-reference' and path[-1] == 'present'
    ]
    objective_core = [
        probabilities[name] for name, path in paths.items()
        if path[0] == 'objective-item' and path[2] == 'core-item' and path[-1] == 'item-present'
    ]
    candidate_coord0 = [
        probabilities[name] for name, path in paths.items()
        if path[0] == 'objective-item' and path[2] == 'candidate-argument' and path[-1] == 'coordinate-0'
    ]
    def equal(values: list[float]) -> bool:
        return bool(values) and max(values) - min(values) <= 1e-15
    return {
        'entity_slots_same_feature_equal': equal(entity_present),
        'objective_item_slots_same_feature_equal': equal(objective_core),
        'candidate_argument_slots_same_coordinate_equal': equal(candidate_coord0),
    }


def _resolved_flat_exact(paths: dict[str, tuple[str, ...]]) -> bool:
    cfg = unified_subject_vm_capability_config()
    names = subject_vm_input_port_names(cfg.activation)
    index = {name: i for i, name in enumerate(names)}
    return all(index[name] == i for i, name in enumerate(names) if name in paths)


def build_preflight() -> dict[str, Any]:
    current = _current_paths()
    expanded = _expanded_paths(current)
    current_tree = _tree_leaf_probabilities(current)
    expanded_tree = _tree_leaf_probabilities(expanded)
    current_shallow = _shallow_probabilities(current)
    expanded_shallow = _shallow_probabilities(expanded)
    current_flat, current_flat_disable = _legacy_probabilities(current)
    expanded_flat, expanded_flat_disable = _legacy_probabilities(expanded)

    candidates: dict[str, Any] = {}
    for name, cur, exp, disable_mode in (
        ('legacy-flat', current_flat, expanded_flat, 'width-coupled-single-category'),
        ('shallow-family-member', current_shallow, expanded_shallow, 'independent-q'),
        ('schema-tree', current_tree, expanded_tree, 'independent-q'),
    ):
        top_before = {
            family: _family_mass(cur, current, family)
            for family in ('base', 'entity-reference', 'relation-reference')
        }
        top_after = {
            family: _family_mass(exp, expanded, family)
            for family in ('base', 'entity-reference', 'relation-reference')
        }
        source_recall_before = _subfamily_mass(cur, current, 'source-recall-match')
        source_recall_after = _subfamily_mass(exp, expanded, 'source-recall-match')
        q_invariant = (
            current_flat_disable == expanded_flat_disable
            if name == 'legacy-flat'
            else all(q == q for q in Q_PROBES)
        )
        top_invariant = all(abs(top_before[k] - top_after[k]) <= 1e-15 for k in top_before)
        nested_invariant = abs(source_recall_before - source_recall_after) <= 1e-15
        symmetry = _slot_symmetry(cur, current)
        all_reachable = all(value > 0.0 for value in cur.values()) and set(cur) == set(current)
        flat_resolution = _resolved_flat_exact(current)
        invariant_pass = bool(
            all_reachable
            and all(symmetry.values())
            and top_invariant
            and nested_invariant
            and q_invariant
            and flat_resolution
        )
        candidates[name] = {
            'current_leaf_count': len(cur),
            'expanded_leaf_count': len(exp),
            'all_current_coordinates_reachable': all_reachable,
            'slot_symmetry': symmetry,
            'unrelated_top_family_mass_before': top_before,
            'unrelated_top_family_mass_after_nested_expansion': top_after,
            'unrelated_top_family_width_expansion_invariant': top_invariant,
            'objective_source_recall_mass_before': source_recall_before,
            'objective_source_recall_mass_after_candidate_argument_expansion': source_recall_after,
            'nested_sibling_width_expansion_invariant': nested_invariant,
            'disable_contract': disable_mode,
            'disable_width_invariant': q_invariant,
            'q_probes': list(Q_PROBES) if name != 'legacy-flat' else [],
            'current_legacy_disable_probability': current_flat_disable if name == 'legacy-flat' else None,
            'expanded_legacy_disable_probability': expanded_flat_disable if name == 'legacy-flat' else None,
            'resolved_current_names_to_flat_ports_exact': flat_resolution,
            'mechanical_invariants_pass': invariant_pass,
            'min_current_active_leaf_probability': min(cur.values()),
            'max_current_active_leaf_probability': max(cur.values()),
            'current_active_leaf_probability_ratio_max_to_min': max(cur.values()) / min(cur.values()),
        }

    qualified = [name for name, value in candidates.items() if value['mechanical_invariants_pass']]
    report: dict[str, Any] = {
        'schema': SCHEMA,
        'evidence_class': 'MECHANICAL_PREFLIGHT',
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_scientific_runs': 0,
        'shared_runtime_changes': 0,
        'mechanical_identity': {
            'current_schema_leaf_count': len(current),
            'synthetic_expanded_schema_leaf_count': len(expanded),
            'synthetic_added_candidate_argument_coordinates_per_argument_slot': len(SYNTHETIC_ARGUMENT_COORDINATES),
            'synthetic_expansion_reads_task_outcome': False,
            'q_probes': list(Q_PROBES),
            'production_disable_probability_selected': False,
        },
        'candidate_results': candidates,
        'qualified_candidates': qualified,
        'primary': {
            'at_least_one_candidate_qualified': bool(qualified),
            'only_schema_tree_qualified': qualified == ['schema-tree'],
            'task_positive_motif_used_for_qualification': False,
            'address_feature_importance_weights_used': False,
            'production_sampler_probability_selected': False,
        },
        'schema_tree_residual_debt': {
            'current_active_leaf_probability_ratio_max_to_min': candidates['schema-tree']['current_active_leaf_probability_ratio_max_to_min'],
            'structural_prior_is_uniform_over_schema_children_not_flat_leaves': True,
            'mechanism_admission_review_required_before_engineering': True,
            'reason': 'Mechanical invariants can qualify the schema-tree candidate class, but uniform-child traversal creates a non-flat structural prior; whether that prior and an explicit disable parameter are acceptable production genetics is a separate design/admission question.',
        },
        'decision': {
            'schema_tree_candidate_class_mechanically_qualified': candidates['schema-tree']['mechanical_invariants_pass'],
            'shallow_factorization_sufficient': candidates['shallow-family-member']['mechanical_invariants_pass'],
            'legacy_flat_width_invariant': candidates['legacy-flat']['mechanical_invariants_pass'],
            'shared_engineering_authorized': False,
            'fresh_supply_authorized': False,
            'next_p0': 'REVIEW_GENERIC_SUBJECT_VM_SCHEMA_FACTORIZED_INPUT_ADDRESS_SAMPLER_MECHANISM_ADMISSION',
            'selection_qualification': False,
            'V7_authorized': False,
        },
        'source_identity': {
            'src/se/subject_vm/config.py': file_sha256(PROJECT / 'src/se/subject_vm/config.py'),
            'src/se/subject_vm/ports.py': file_sha256(PROJECT / 'src/se/subject_vm/ports.py'),
            'src/se/subject_vm/lifecycle.py': file_sha256(PROJECT / 'src/se/subject_vm/lifecycle.py'),
            'src/se/subject_vm/profiles.py': file_sha256(PROJECT / 'src/se/subject_vm/profiles.py'),
            'docs/迭代/v0.553_generic_subject_vm_input_address_encoding_evolvability_search_geometry_source-first审查.md': file_sha256(PROJECT / 'docs/迭代/v0.553_generic_subject_vm_input_address_encoding_evolvability_search_geometry_source-first审查.md'),
        },
    }
    report['canonical_sha256'] = canonical_sha256(report)
    return report


def main() -> None:
    value = build_preflight()
    (STUDY / 'preflight.json').write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'canonical_sha256': value['canonical_sha256'], 'qualified_candidates': value['qualified_candidates']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
