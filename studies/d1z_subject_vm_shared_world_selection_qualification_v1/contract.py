"""Frozen contract for shared-world heritable-learning-structure Selection qualification."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

STUDY_ID = "SUBJECT-NN-SHARED-WORLD-SELECTION-QUALIFICATION"
TARGET_SCHEMA = "se-subject-vm-shared-world-selection-qualification-target-v1"
ARM_SCHEMA = "se-subject-vm-shared-world-selection-qualification-arm-v1"
PANEL_SCHEMA = "se-subject-vm-shared-world-selection-qualification-panel-v1"
PANEL_SEEDS = tuple(range(97001, 97009))
COHORTS = {"A": tuple(range(97001, 97005)), "B": tuple(range(97005, 97009))}
PANEL_TICKS = 256
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
MAPPINGS = ("original", "pair_swap")
MECHANISMS = ("intact", "feedback_plasticity_write_cut", "structural_inheritance_cut")
CONDITIONS = tuple(f"{mapping}__{mechanism}" for mapping in MAPPINGS for mechanism in MECHANISMS)
RESULT_SUBDIR = "subject_vm_shared_world_selection_qualification_v1"
IDENTIFIED_LABEL = "HERITABLE_LEARNING_STRUCTURE_SELECTION_IDENTIFIED"
EPS = 1e-12


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_shared_world_selection_qualification_v1"
    return (
        "docs/迭代/v0.305_Selection资格source-first审查.md",
        "docs/迭代/v0.306_shared_world_Selection资格预注册.md",
        f"{base}/README.md", f"{base}/LOCAL_RUN_COMMANDS.md", f"{base}/contract.py",
        f"{base}/run_probe.py", f"{base}/run_panel.py", f"{base}/independent_assessment.py",
        f"{base}/study.json", f"{base}/fresh_seed_audit.json", f"{base}/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "configs/mvp_small.json", "src/se/cfg.py", "src/se/policy.py", "src/se/execution.py",
        "src/se/runtime/reproduction.py", "src/se/runtime/state.py", "src/se/runtime/sim.py",
        "src/se/subject_vm/storage.py", "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/activation.py", "src/se/subject_vm/feedback_plasticity.py",
    )


def _base_target(project: Path) -> dict[str, Any]:
    return {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION_TARGET",
        "parent_experiment_id": "SUBJECT-NN-SELECTION-QUALIFICATION-SOURCE-FIRST-REVIEW",
        "question": "Do role-neutral heritable SubjectVM structures obtain repeatable learning-dependent and heredity-dependent relative descendant reproductive contribution in an ordinary shared world?",
        "panel": {
            "seeds": list(PANEL_SEEDS), "cohorts": {k: list(v) for k, v in COHORTS.items()},
            "ticks_per_arm": PANEL_TICKS, "initial_entities": INITIAL_ENTITIES, "max_entities": MAX_ENTITIES,
            "mappings": list(MAPPINGS), "mechanisms": list(MECHANISMS), "conditions": list(CONDITIONS),
            "arm_count": len(PANEL_SEEDS) * len(CONDITIONS),
            "budget_basis": "8 fresh seeds x 6 factorial arms = 48 arms; two 4-seed cohorts; independent of historical outcome rates",
        },
        "lifecycle_preflight": {
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "basis": "reuse of established cross-generation lifecycle-safe contract",
        },
        "factorial_contract": {
            "structure_mapping": {
                "original": "natural role-neutral founder structures unchanged",
                "pair_swap": "stable founder lineage IDs sorted and paired adjacently; complete SubjectVMStorage.structural_array_names are swapped within each pair",
                "owner_world_genotype_dynamic_or_acquired_state_swapped": False,
            },
            "mechanisms": {
                "intact": "ordinary feedback-plasticity writes and inherit_structure_on_birth=true",
                "feedback_plasticity_write_cut": "only enable_feedback_plasticity_writes=false at existing activation seam",
                "structural_inheritance_cut": "only SubjectVMConfig inherit_structure_on_birth=false",
            },
        },
        "fitness_contract": {
            "primary_endpoint": "descendant_parent_births",
            "definition": "accepted reproduction events whose real parent generation is >=1, grouped by stable founder lineage",
            "global_population_total_alone_is_selection": False,
            "observer_fields_feed_back": False,
            "designer_fitness_scalar": False,
        },
        "pair_contract": {
            "S1": "same world/genotype identity; exact original/swap structure mapping; parent-child identity; newborn acquired learned deltas zero",
            "S2": "learning cut zero writes; intact/learning-cut exact structural inheritance; inheritance cut exercised when births exist",
            "S3": "original/swap intact descendant reproduction opportunity and at least one pair-member learned-state exposure strictly before first descendant-parent birth in each mapping",
            "S4": "original/swap intact structure-oriented descendant-parent-birth contrasts are both nonzero and same sign",
            "S5": "learning cut removes opportunity, flips sign, or strictly reduces absolute mean structure-oriented contrast",
            "S6": "inheritance cut removes opportunity, flips sign, or strictly reduces absolute mean structure-oriented contrast",
            "identified_label": IDENTIFIED_LABEL,
        },
        "panel_repeatability": {
            "rule": "PREDECLARED_DISJOINT_FRESH_COHORT_RECURRENCE",
            "each_cohort_requires_evaluable_seed": True,
            "each_cohort_requires_identified_seed": True,
            "identified_rates": "DESCRIPTIVE_ONLY",
            "historical_rate_threshold_applied": False,
        },
        "execution_contract": {
            "arm_process_isolation": True, "max_workers_allowed": [0, 16], "max_workers_zero_semantics": "auto bounded by 16 and job count",
            "worker_count_scientific_identity": False, "first_child_failure_fail_closed": True,
            "partial_resume_or_rerun": False, "runner_assesses_science": False, "independent_raw_only_assessment": True,
            "result_subdir": RESULT_SUBDIR,
        },
        "historical_boundary": {
            "v0270_v0274": "development cross-generation consequence only",
            "v0273_v0276": "development structural-inheritance consequence only",
            "general_lifetime_learning": "development-qualified at v0.304",
            "selection_before_this_target": "HOLD",
            "catalytic": "HOLD",
        },
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()],
        "claim_boundary": "Selection qualification only; no designer reward/value, no acquired learned-state heredity, no de-novo enrichment or catalytic qualification.",
    }


def build_target(project: Path) -> dict[str, Any]:
    value = _base_target(project)
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("selection target schema/study mismatch")
    expected = build_target(project)
    if payload != expected:
        raise ValueError("selection target differs from current frozen source identity")
    return {"target_sha256": payload["canonical_sha256"], "seeds": list(PANEL_SEEDS), "conditions": list(CONDITIONS)}


def _condition(mapping: str, mechanism: str) -> str:
    value = f"{mapping}__{mechanism}"
    if value not in CONDITIONS:
        raise ValueError(value)
    return value


def _count(report: dict[str, Any], lineage: int) -> int:
    return int(report.get("descendant_parent_births_by_lineage", {}).get(str(int(lineage)), 0))


def _structure_holder(report: dict[str, Any], structure_id: str) -> int | None:
    matches = [int(k) for k, v in report.get("structure_by_lineage", {}).items() if v == structure_id]
    return matches[0] if len(matches) == 1 else None


def _contrast(report: dict[str, Any], s1: str, s2: str) -> float | None:
    h1, h2 = _structure_holder(report, s1), _structure_holder(report, s2)
    if h1 is None or h2 is None or h1 == h2:
        return None
    a, b = _count(report, h1), _count(report, h2)
    total = a + b
    return None if total <= 0 else float((a - b) / total)


def _sign(x: float) -> int:
    return 1 if x > EPS else -1 if x < -EPS else 0


def _first_pair_tick(report: dict[str, Any], key: str, lineages: tuple[int, int]) -> int | None:
    values = report.get(key, {})
    ticks = [int(values[str(l)]) for l in lineages if str(l) in values and values[str(l)] is not None]
    return min(ticks) if ticks else None


def _mapping_exact(original: dict[str, Any], swapped: dict[str, Any], pairings: list[list[int]]) -> bool:
    o = original.get("structure_by_lineage", {})
    s = swapped.get("structure_by_lineage", {})
    if set(o) != set(s):
        return False
    expected = dict(o)
    for a, b in pairings:
        expected[str(a)], expected[str(b)] = o[str(b)], o[str(a)]
    return s == expected


def assess_seed(reports: dict[str, dict[str, Any]]) -> dict[str, Any]:
    missing = [c for c in CONDITIONS if c not in reports]
    if missing:
        raise ValueError(f"missing conditions: {missing}")
    first = reports[CONDITIONS[0]]
    seed = int(first["seed"])
    pairings = [list(map(int, pair)) for pair in first["founder_pairings"]]
    original_intact = reports[_condition("original", "intact")]
    swap_intact = reports[_condition("pair_swap", "intact")]

    identity_ok = all(
        int(r.get("seed", -1)) == seed
        and int(r.get("ticks_recorded", -1)) == PANEL_TICKS
        and r.get("world_identity_sha256") == first.get("world_identity_sha256")
        and r.get("natural_initializer_sha256") == first.get("natural_initializer_sha256")
        and r.get("founder_lineages") == first.get("founder_lineages")
        and r.get("structure_multiset_sha256") == first.get("structure_multiset_sha256")
        and bool(r.get("parent_child_identity_all", False))
        and bool(r.get("newborn_acquired_delta_zero_all", False))
        for r in reports.values()
    )
    mapping_ok = all(
        reports[_condition("original", m)].get("structure_by_lineage") == original_intact.get("structure_by_lineage")
        for m in MECHANISMS
    ) and all(
        reports[_condition("pair_swap", m)].get("structure_by_lineage") == swap_intact.get("structure_by_lineage")
        for m in MECHANISMS
    ) and _mapping_exact(original_intact, swap_intact, pairings)

    learning_cut_zero = all(
        int(reports[_condition(mapping, "feedback_plasticity_write_cut")].get("cumulative_updated_targets", -1)) == 0
        and abs(float(reports[_condition(mapping, "feedback_plasticity_write_cut")].get("cumulative_applied_l1_delta", 1.0))) <= EPS
        for mapping in MAPPINGS
    )
    inheritance_intact = all(
        bool(reports[_condition(mapping, mechanism)].get("inherit_structure_on_birth", False))
        and bool(reports[_condition(mapping, mechanism)].get("structural_parent_copy_all", False))
        for mapping in MAPPINGS for mechanism in ("intact", "feedback_plasticity_write_cut")
    )
    # A cut with zero births is an opportunity limitation, not an integrity failure.
    inheritance_cut_valid = all(
        not bool(reports[_condition(mapping, "structural_inheritance_cut")].get("inherit_structure_on_birth", True))
        and (
            int(reports[_condition(mapping, "structural_inheritance_cut")].get("birth_count", 0)) == 0
            or int(reports[_condition(mapping, "structural_inheritance_cut")].get("structural_cut_changed_count", 0)) > 0
        )
        for mapping in MAPPINGS
    )
    integrity_ok = identity_ok and mapping_ok and learning_cut_zero and inheritance_intact and inheritance_cut_valid

    pair_results: list[dict[str, Any]] = []
    for l1, l2 in pairings:
        s1 = original_intact["structure_by_lineage"][str(l1)]
        s2 = original_intact["structure_by_lineage"][str(l2)]
        distinct = s1 != s2
        oi, si = _contrast(original_intact, s1, s2), _contrast(swap_intact, s1, s2)
        first_birth_o = _first_pair_tick(original_intact, "first_descendant_parent_birth_tick_by_lineage", (l1, l2))
        swap_holders = (_structure_holder(swap_intact, s1), _structure_holder(swap_intact, s2))
        swap_lineages = tuple(x for x in swap_holders if x is not None)
        first_birth_s = _first_pair_tick(swap_intact, "first_descendant_parent_birth_tick_by_lineage", swap_lineages) if len(swap_lineages) == 2 else None
        learn_o = _first_pair_tick(original_intact, "first_nonzero_learned_state_tick_by_lineage", (l1, l2))
        learn_s = _first_pair_tick(swap_intact, "first_nonzero_learned_state_tick_by_lineage", swap_lineages) if len(swap_lineages) == 2 else None
        opportunity = distinct and oi is not None and si is not None and learn_o is not None and learn_s is not None and first_birth_o is not None and first_birth_s is not None and learn_o < first_birth_o and learn_s < first_birth_s
        follows = bool(opportunity and _sign(oi) != 0 and _sign(oi) == _sign(si))
        c_intact = None if oi is None or si is None else float((oi + si) / 2.0)

        def dependence(mechanism: str) -> tuple[bool, float | None, list[float | None]]:
            ro = reports[_condition("original", mechanism)]
            rs = reports[_condition("pair_swap", mechanism)]
            co, cs = _contrast(ro, s1, s2), _contrast(rs, s1, s2)
            if c_intact is None:
                return False, None, [co, cs]
            if co is None or cs is None:
                return True, None, [co, cs]
            c = float((co + cs) / 2.0)
            return (_sign(c) != _sign(c_intact) or abs(c) + EPS < abs(c_intact)), c, [co, cs]

        learn_dep, c_learning, learning_parts = dependence("feedback_plasticity_write_cut")
        hered_dep, c_heredity, heredity_parts = dependence("structural_inheritance_cut")
        identified = bool(integrity_ok and opportunity and follows and learn_dep and hered_dep)
        if not integrity_ok:
            status = "INVALID_INTEGRITY"
        elif not opportunity:
            status = "NOT_EVALUABLE_LEARNING_OR_DESCENDANT_OPPORTUNITY"
        elif not follows:
            status = "NOT_IDENTIFIED_FITNESS_DOES_NOT_FOLLOW_STRUCTURE_RECODING"
        elif not learn_dep:
            status = "NOT_IDENTIFIED_NO_LEARNING_DEPENDENCE"
        elif not hered_dep:
            status = "NOT_IDENTIFIED_NO_HEREDITY_DEPENDENCE"
        else:
            status = IDENTIFIED_LABEL
        pair_results.append({
            "lineages": [l1, l2], "structures": [s1, s2], "status": status, "evaluable": bool(opportunity), "identified": identified,
            "intact_contrasts": [oi, si], "C_intact": c_intact,
            "learning_cut_contrasts": learning_parts, "C_learning_cut": c_learning, "learning_dependent": bool(learn_dep),
            "inheritance_cut_contrasts": heredity_parts, "C_inheritance_cut": c_heredity, "heredity_dependent": bool(hered_dep),
            "learning_precedes_descendant_reproduction": bool(opportunity),
        })

    evaluable = sum(bool(x["evaluable"]) for x in pair_results)
    identified = sum(bool(x["identified"]) for x in pair_results)
    if not integrity_ok:
        status = "INVALID"
    elif evaluable == 0:
        status = "INCONCLUSIVE_NO_SELECTION_OPPORTUNITY"
    elif identified:
        status = "SELECTION_IDENTIFIED_WITHIN_SEED"
    else:
        status = "EVALUABLE_NOT_IDENTIFIED"
    return {
        "seed": seed, "status": status, "integrity_ok": integrity_ok,
        "identity_ok": identity_ok, "mapping_ok": mapping_ok, "learning_cut_zero_write": learning_cut_zero,
        "inheritance_intact": inheritance_intact, "inheritance_cut_valid": inheritance_cut_valid,
        "evaluable_pair_count": evaluable, "identified_pair_count": identified, "identified_seed": bool(identified),
        "pair_results": pair_results,
    }


def assemble_panel(seed_results: list[dict[str, Any]]) -> dict[str, Any]:
    by_seed = {int(x["seed"]): x for x in seed_results}
    if set(by_seed) != set(PANEL_SEEDS):
        raise ValueError("panel seed set mismatch")
    invalid = sum(not bool(x["integrity_ok"]) for x in seed_results)
    cohorts: dict[str, Any] = {}
    repeatable = invalid == 0
    for name, seeds in COHORTS.items():
        values = [by_seed[s] for s in seeds]
        evaluable = sum(int(v["evaluable_pair_count"]) > 0 for v in values)
        identified = sum(bool(v["identified_seed"]) for v in values)
        supported = evaluable > 0 and identified > 0
        repeatable &= supported
        cohorts[name] = {
            "seeds": list(seeds), "evaluable_seed_count": evaluable, "identified_seed_count": identified,
            "recurrence_supported": supported,
        }
    status = "REPEATABLE_ACROSS_FRESH_COHORTS" if repeatable else "NOT_QUALIFIED_OR_INCONCLUSIVE"
    report = {
        "schema": PANEL_SCHEMA, "study_id": STUDY_ID, "status": status,
        "repeatable_across_fresh_cohorts": repeatable, "invalid_seed_count": invalid,
        "evaluable_seed_count": sum(int(x["evaluable_pair_count"]) > 0 for x in seed_results),
        "identified_seed_count": sum(bool(x["identified_seed"]) for x in seed_results),
        "identified_pair_count": sum(int(x["identified_pair_count"]) for x in seed_results),
        "cohorts": cohorts, "seed_results": sorted(seed_results, key=lambda x: int(x["seed"])),
        "historical_rate_threshold_applied": False, "selection_feedback_to_subject": False,
        "catalytic_qualification": False,
    }
    report["panel_report_sha256"] = canonical_sha256(report)
    return report
