from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
CORE = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2"
sys.path[:0] = [str(PROJECT / "src"), str(STUDY), str(CORE)]

from recorder import (
    TargetReferenceBindingCurrentnessRecorder,
    record_target_reference_binding_currentness,
)
import runner_core as RC
from se.cfg import validate_config
from se.policy import Action
from se.runtime.sim import Simulation

MECHANICAL_SEED = 5430001
SOURCE_PATHS = (
    "src/se/information.py",
    "src/se/intents.py",
    "src/se/runtime/entity_targeted_movement.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/subject_vm/action_candidate.py",
    "src/se/subject_vm/entity_relation_working_set.py",
    "src/se/subject_vm/runtime.py",
    "studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/cut.py",
    "docs/迭代/v0.542_current-observed_entity_targeted_move_social_target_reference_supply_lifetime_attribution_source-first审查.md",
    "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_recorder_preflight_v1/recorder.py",
    "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_recorder_preflight_v1/run_preflight.py",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def enabled_config(seed: int, ticks: int):
    base = RC.build_config(seed, ticks=ticks, transaction_schema="local-reciprocal-joint-birth-v1")
    cfg = replace(
        base,
        entities=replace(
            base.entities,
            natal_dispersal_schema="inherited-energy-costed-isotropic-natal-dispersal-v1",
            natal_dispersal_max_distance=4.0,
            natal_dispersal_energy_per_distance=0.01 / 0.35,
        ),
        policy=replace(
            base.policy,
            subject_entity_targeted_movement_mediation_schema="current-observed-entity-targeted-move-social-v1",
        ),
    )
    validate_config(cfg)
    return cfg


def synthetic_contract() -> dict[str, Any]:
    cfg = SimpleNamespace(
        entity_reference_token_ports=(0, 1, 2, 3, 4),
        candidate_action_token_ports=tuple(range(8, 16)),
    )
    def case(*, entity_ids: list[int], observed: list[bool], entity_positive: list[int], action: Action = Action.MOVE_SOCIAL):
        tokens = np.zeros((1, 24), dtype=np.float32)
        tokens[0, 8 + int(action)] = 1.0
        for slot in entity_positive:
            tokens[0, slot] = 1.0
        operation = SimpleNamespace(
            tick=7,
            rows=np.asarray([3], dtype=np.int32),
            cognition_ordinals=np.asarray([1], dtype=np.int32),
            emitted=np.asarray([True], dtype=bool),
            operation_tokens=tokens,
        )
        view = SimpleNamespace(
            entity_ids=np.asarray([entity_ids], dtype=np.uint64),
            entity_observed=np.asarray([observed], dtype=bool),
            entity_last_seen_ticks=np.asarray([[7, 7, 5, 0, 0]], dtype=np.int64),
        )
        rec = TargetReferenceBindingCurrentnessRecorder()
        rec.observe_prebind(operation, view, cfg)
        return next(iter(rec.rows.values()))

    current_external = case(
        entity_ids=[101, 202, 303, 0, 0], observed=[True, True, False, False, False], entity_positive=[1]
    )
    retained_external = case(
        entity_ids=[101, 202, 303, 0, 0], observed=[True, False, False, False, False], entity_positive=[2]
    )
    empty_selected = case(
        entity_ids=[101, 202, 0, 0, 0], observed=[True, True, False, False, False], entity_positive=[3]
    )
    self_selected = case(
        entity_ids=[101, 202, 0, 0, 0], observed=[True, True, False, False, False], entity_positive=[0]
    )
    zero = case(
        entity_ids=[101, 202, 0, 0, 0], observed=[True, True, False, False, False], entity_positive=[]
    )
    multi = case(
        entity_ids=[101, 202, 303, 0, 0], observed=[True, True, False, False, False], entity_positive=[1, 2]
    )
    assert current_external["selected_slot_external"] and current_external["selected_reference_current"]
    assert retained_external["selected_reference_retained_only"] and retained_external["selected_reference_age"] == 2
    assert empty_selected["entity_token_single"] and not empty_selected["selected_slot_present"]
    assert self_selected["selected_slot_self"] and self_selected["selected_slot_present"]
    assert zero["entity_token_zero"] and multi["entity_token_multi"]
    return {
        "current_external": current_external,
        "retained_external": retained_external,
        "empty_selected": empty_selected,
        "self_selected": self_selected,
        "zero": zero,
        "multi": multi,
    }


def real_integration() -> dict[str, Any]:
    cfg = enabled_config(MECHANICAL_SEED, 2)
    with tempfile.TemporaryDirectory(prefix="se-target-reference-currentness-preflight-") as td:
        root = Path(td)
        source = Simulation(cfg, root / "source", backend="cpu")
        RC.assert_builtin_resolver(source)
        natural = RC.natural_module()
        initial = np.flatnonzero(source.entities.alive).astype(np.int32)
        graph_sha = natural.randomize_graph_structure(source.subject_vm, initial, seed=MECHANICAL_SEED)
        checkpoint = root / "tick0.sechk"
        source.save_full_checkpoint(checkpoint)
        close(source)

        observed = Simulation.from_checkpoint(checkpoint, root / "observed", backend="cpu", until_tick=2)
        control = Simulation.from_checkpoint(checkpoint, root / "control", backend="cpu", until_tick=2)
        try:
            RC.assert_builtin_resolver(observed)
            RC.assert_builtin_resolver(control)
            pre = RC.semantic_leaf_exact_report(
                observed._full_checkpoint_state(), control._full_checkpoint_state()
            )
            if pre.get("passed") is not True:
                raise AssertionError(pre)
            import importlib.util
            cut_path = PROJECT / "studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/cut.py"
            spec = importlib.util.spec_from_file_location("target_currentness_frozen_bearing_cut", cut_path)
            if spec is None or spec.loader is None:
                raise RuntimeError("cannot load frozen bearing cut")
            cut = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = cut
            spec.loader.exec_module(cut)
            rec = TargetReferenceBindingCurrentnessRecorder()
            reports = []
            for tick in range(2):
                with record_target_reference_binding_currentness(rec):
                    with cut.bearing_expression_cut() as observed_cut:
                        observed.step()
                with cut.bearing_expression_cut() as control_cut:
                    control.step()
                if observed_cut.payload() != control_cut.payload():
                    raise AssertionError("bearing cut drift")
                state = RC.semantic_leaf_exact_report(
                    observed._full_checkpoint_state(), control._full_checkpoint_state()
                )
                intents = RC.semantic_leaf_exact_report(observed.last_intents, control.last_intents)
                resolutions = RC.semantic_leaf_exact_report(observed.last_resolutions, control.last_resolutions)
                candidates = RC.semantic_leaf_exact_report(
                    observed.subject_vm.last_emitted_action_candidates,
                    control.subject_vm.last_emitted_action_candidates,
                )
                operations = RC.semantic_leaf_exact_report(
                    observed.subject_vm.last_emitted_cognition_operation,
                    control.subject_vm.last_emitted_cognition_operation,
                )
                if not all(x.get("passed") is True for x in (state, intents, resolutions, candidates, operations)):
                    raise AssertionError((state, intents, resolutions, candidates, operations))
                reports.append(
                    {
                        "tick": tick,
                        "state_semantic_leaf_count": int(state.get("semantic_leaf_count", 0)),
                        "intent_exact": True,
                        "resolution_exact": True,
                        "candidate_exact": True,
                        "operation_exact": True,
                        "bearing_cut_audit_exact": True,
                    }
                )
            payload = rec.payload()
            if payload["duplicate_bind_keys"] or payload["derive_without_bind"] or payload["movement_without_candidate"]:
                raise AssertionError(payload)
            return {
                "graph_initializer_sha256": graph_sha,
                "checkpoint_prestate_exact": True,
                "prestate_semantic_leaf_count": int(pre.get("semantic_leaf_count", 0)),
                "same_frozen_bearing_cut_both_branches": True,
                "two_step_state_exact": True,
                "step_reports": reports,
                "recorder_payload": payload,
                "mechanical_simulation_instances": 3,
                "mechanical_world_step_calls": 4,
            }
        finally:
            close(observed)
            close(control)


def build_report() -> dict[str, Any]:
    unsigned = {
        "schema": "subjectevolution-target-reference-binding-currentness-recorder-preflight-v1",
        "status": "PASS",
        "mechanical_seed": MECHANICAL_SEED,
        "mechanical_seed_is_421_panel_seed": False,
        "fresh_scientific_runs": 0,
        "fresh_scientific_world_steps": 0,
        "frozen_421_source_rerun": False,
        "shared_runtime_or_config_change": False,
        "future_seed_family_selected": False,
        "scientific_assessment_performed": False,
        "synthetic_contract": synthetic_contract(),
        "integration": real_integration(),
        "source_identities": [{"path": p, "sha256": sha(PROJECT / p)} for p in SOURCE_PATHS],
        "claim_boundary": "Nonfresh mechanical observer qualification only. It proves a study-local bind/derive/movement wrapper can record immutable pre-bind reference supply, entity-port zero/single/multi, selected-slot currentness/age and stable cognition alignment without changing checkpoint state, candidate output, intents, resolutions or the frozen bearing cut. It does not measure fresh natural supply, rerun 421, change retention/channel/locality/exact-match, select a target/mate, or authorize Selection/V7.",
    }
    return {**unsigned, "canonical_sha256": canonical(unsigned)}


def main() -> None:
    report = build_report()
    out = STUDY / "preflight.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "status": report["status"],
        "canonical_sha256": report["canonical_sha256"],
        "mechanical_world_steps": report["integration"]["mechanical_world_step_calls"],
        "record_count": report["integration"]["recorder_payload"]["record_count"],
    }))


if __name__ == "__main__":
    main()
