from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
CORE = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2"
sys.path[:0] = [str(PROJECT), str(PROJECT / "src"), str(STUDY), str(CORE)]

from recorder import (
    TargetReferenceBindingCurrentnessAccumulator,
    record_target_reference_binding_currentness,
)
from run_panel import build_config, load_bearing_cut_module
import runner_core as RC
from se.runtime.sim import Simulation

MECHANICAL_SEED = 5440001


def canonical(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def cut_payload(audit: Any) -> dict[str, int]:
    raw = audit.payload()
    return {
        key: int(raw[key])
        for key in (
            "calls",
            "requested_rows",
            "current_observed_rows",
            "valid_target_rows",
            "would_be_applied_rows",
            "steering_changed_rows",
            "restored_direction_rows",
            "invalid_target_rows",
        )
    }


def build_report() -> dict[str, Any]:
    cfg = build_config(MECHANICAL_SEED, ticks=2)
    with tempfile.TemporaryDirectory(prefix="se-target-reference-v0544-preexec-") as td:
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
            accumulator = TargetReferenceBindingCurrentnessAccumulator()
            cut = load_bearing_cut_module()
            steps = []
            observed_cut_totals = {
                "calls": 0,
                "requested_rows": 0,
                "current_observed_rows": 0,
                "valid_target_rows": 0,
                "would_be_applied_rows": 0,
                "steering_changed_rows": 0,
                "restored_direction_rows": 0,
                "invalid_target_rows": 0,
            }
            for tick in range(2):
                with cut.bearing_expression_cut() as observed_cut:
                    with record_target_reference_binding_currentness(accumulator):
                        observed.step()
                with cut.bearing_expression_cut() as control_cut:
                    control.step()
                observed_payload = cut_payload(observed_cut)
                control_payload = cut_payload(control_cut)
                if observed_payload != control_payload:
                    raise AssertionError("observer/control bearing cut drift")
                for key, value in observed_payload.items():
                    observed_cut_totals[key] += int(value)
                state = RC.semantic_leaf_exact_report(
                    observed._full_checkpoint_state(), control._full_checkpoint_state()
                )
                intents = RC.semantic_leaf_exact_report(observed.last_intents, control.last_intents)
                resolutions = RC.semantic_leaf_exact_report(
                    observed.last_resolutions, control.last_resolutions
                )
                candidates = RC.semantic_leaf_exact_report(
                    observed.subject_vm.last_emitted_action_candidates,
                    control.subject_vm.last_emitted_action_candidates,
                )
                operations = RC.semantic_leaf_exact_report(
                    observed.subject_vm.last_emitted_cognition_operation,
                    control.subject_vm.last_emitted_cognition_operation,
                )
                if not all(
                    item.get("passed") is True
                    for item in (state, intents, resolutions, candidates, operations)
                ):
                    raise AssertionError((state, intents, resolutions, candidates, operations))
                steps.append(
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
            diagnostic = accumulator.payload()
            if any(int(value) != 0 for value in diagnostic["alignment"].values()):
                raise AssertionError(diagnostic["alignment"])
            if diagnostic["movement_calls"] != 2:
                raise AssertionError("mechanical movement call-count drift")
            counts = diagnostic["counts"]
            if int(counts["movement_requested"]) != observed_cut_totals["requested_rows"]:
                raise AssertionError("mechanical requested alignment drift")
            if int(counts["movement_current_observed"]) != observed_cut_totals["current_observed_rows"]:
                raise AssertionError("mechanical current alignment drift")
            if int(counts["movement_valid_target"]) != observed_cut_totals["valid_target_rows"]:
                raise AssertionError("mechanical valid alignment drift")
            unsigned = {
                "schema": "subjectevolution-target-reference-binding-currentness-preexec-integration-v1",
                "status": "PASS",
                "mechanical_seed": MECHANICAL_SEED,
                "mechanical_seed_is_422_panel_seed": False,
                "fresh_scientific_runs": 0,
                "fresh_scientific_world_steps": 0,
                "frozen_421_source_rerun": False,
                "shared_runtime_or_config_change": False,
                "future_seed_outcomes_read": False,
                "graph_initializer_sha256": graph_sha,
                "checkpoint_prestate_exact": True,
                "prestate_semantic_leaf_count": int(pre.get("semantic_leaf_count", 0)),
                "step_reports": steps,
                "diagnostic_payload": diagnostic,
                "bearing_cut_totals": observed_cut_totals,
                "mechanical_simulation_instances": 3,
                "mechanical_world_step_calls": 4,
                "claim_boundary": "Mechanical pre-execution integration only. It verifies the streaming recorder implementation and frozen bearing-cut alignment without fresh science; its stage counts cannot define eligibility, expected direction, or assessment gates.",
            }
            return {**unsigned, "canonical_sha256": canonical(unsigned)}
        finally:
            close(observed)
            close(control)


def main() -> None:
    report = build_report()
    path = STUDY / "preexec_integration.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": report["status"],
                "canonical_sha256": report["canonical_sha256"],
                "mechanical_world_steps": report["mechanical_world_step_calls"],
                "max_pending_prebind": report["diagnostic_payload"]["max_pending_prebind_records"],
                "max_pending_candidate": report["diagnostic_payload"]["max_pending_candidate_records"],
            }
        )
    )


if __name__ == "__main__":
    main()
