from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

import numpy as np

from runner_core import (
    TRANSACTION_INDEPENDENT_SCHEMA,
    TRANSACTION_JOINT_SCHEMA,
    assert_builtin_resolver,
    build_config,
    configs_equal_except_transaction,
    natural_module,
    recording_resolver_step,
    restore_branch,
    semantic_leaf_exact_report,
)

PROJECT = Path(__file__).resolve().parents[2]
HISTORICAL_SEED = 409101
EXPECTED_FIRST_EFFECTIVE_TICK = 131  # frozen v0.491/409 design-prior fact; mechanics only
MAX_SEARCH_STEPS = 1024
PREFLIGHT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_checkpoint_observer_preflight_v1"
)
SCHEMA = "subjectevolution-joint-reproduction-checkpoint-observer-mechanical-preflight-v1"


def canonical_sha(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def run_preflight(output_root: Path = PREFLIGHT_ROOT) -> dict[str, Any]:
    if output_root.exists():
        raise FileExistsError("mechanical preflight output already exists; preserve first run")
    output_root.mkdir(parents=True)
    try:
        cfg = build_config(
            HISTORICAL_SEED,
            ticks=MAX_SEARCH_STEPS + 2,
            transaction_schema=TRANSACTION_INDEPENDENT_SCHEMA,
        )
        source = __import__("se.runtime.sim", fromlist=["Simulation"]).Simulation(
            cfg, output_root / "common_source", backend="cpu"
        )
        resolver = assert_builtin_resolver(source)
        initial_resolver_type = type(resolver).__name__
        natural = natural_module()
        initial = np.flatnonzero(source.entities.alive).astype(np.int32)
        graph_sha = natural.randomize_graph_structure(source.subject_vm, initial, seed=HISTORICAL_SEED)

        rolling = output_root / "tick_start.sechk"
        source.save_full_checkpoint(rolling)
        tick0_checkpoint_ok = rolling.is_file()
        if not tick0_checkpoint_ok:
            raise RuntimeError("initial full checkpoint was not written")

        exposure: dict[str, Any] | None = None
        checkpoint_writes = 1
        for _ in range(MAX_SEARCH_STEPS):
            tick = int(source.tick)
            if "resolve" in assert_builtin_resolver(source).__dict__:
                raise RuntimeError("resolver override leaked before scout")
            with recording_resolver_step(source) as observed:
                source.step()
            if "resolve" in assert_builtin_resolver(source).__dict__:
                raise RuntimeError("resolver override leaked after scout")
            if int(observed["tick"]) != tick:
                raise RuntimeError("observer tick drift")
            if observed["effective_joint_event"]:
                exposure = {
                    "tick": tick,
                    "prospective_plan": observed["prospective_plan"],
                    "prospective_reproduction_resolutions": observed[
                        "prospective_reproduction_resolutions"
                    ],
                    "discarded_independent_plan": observed["actual_plan"],
                    "discarded_independent_reproduction_resolutions": observed[
                        "actual_reproduction_resolutions"
                    ],
                    "discarded_scout_semantic_state": source._full_checkpoint_state(),
                }
                break
            if (
                observed["prospective_reproduction_resolutions"]
                != observed["actual_reproduction_resolutions"]
            ):
                raise RuntimeError("non-effective scout changed reproduction resolutions")
            for key in ("source_rows", "parent_indices", "parent_entity_ids", "parent_subject_ids"):
                if observed["prospective_plan"][key] != observed["actual_plan"][key]:
                    raise RuntimeError("non-effective scout changed accepted birth identity")
            source.save_full_checkpoint(rolling)
            checkpoint_writes += 1

        if exposure is None:
            raise RuntimeError("historical preflight did not reach an effective joint event")
        if exposure["tick"] != EXPECTED_FIRST_EFFECTIVE_TICK:
            raise RuntimeError(
                f"historical first effective tick drift: {exposure['tick']} != {EXPECTED_FIRST_EFFECTIVE_TICK}"
            )

        from se.checkpointing import read_checkpoint_bundle
        rolling_meta, _ = read_checkpoint_bundle(rolling)
        if int(rolling_meta["tick"]) != int(exposure["tick"]):
            raise RuntimeError("rolling checkpoint is not effective tick-start")

        final_tick = int(exposure["tick"]) + 1
        independent, independent_meta = restore_branch(
            rolling,
            output_root / "independent_replay",
            schema=TRANSACTION_INDEPENDENT_SCHEMA,
            final_tick=final_tick,
        )
        joint, joint_meta = restore_branch(
            rolling,
            output_root / "joint_replay",
            schema=TRANSACTION_JOINT_SCHEMA,
            final_tick=final_tick,
        )
        if not configs_equal_except_transaction(independent, joint):
            raise RuntimeError("preflight branch configs differ outside transaction schema")
        if (
            independent_meta["state_sha256"] != joint_meta["state_sha256"]
            or independent_meta["state_sha256"] != rolling_meta["state_sha256"]
        ):
            raise RuntimeError("preflight branch source checkpoint identity mismatch")

        with recording_resolver_step(independent) as independent_record:
            independent.step()
        if "resolve" in assert_builtin_resolver(independent).__dict__:
            raise RuntimeError("independent branch resolver override leaked")
        with recording_resolver_step(joint) as joint_record:
            joint.step()
        if "resolve" in assert_builtin_resolver(joint).__dict__:
            raise RuntimeError("joint branch resolver override leaked")

        replay = semantic_leaf_exact_report(
            exposure["discarded_scout_semantic_state"], independent._full_checkpoint_state()
        )
        if replay.get("passed") is not True:
            raise RuntimeError(f"disabled scout replay semantic mismatch: {replay}")
        if independent_record["actual_plan"] != exposure["discarded_independent_plan"]:
            raise RuntimeError("independent landmark plan replay mismatch")
        if (
            independent_record["actual_reproduction_resolutions"]
            != exposure["discarded_independent_reproduction_resolutions"]
        ):
            raise RuntimeError("independent landmark resolutions replay mismatch")
        if joint_record["actual_plan"] != exposure["prospective_plan"]:
            raise RuntimeError("enabled landmark plan differs from prospective scratch joint plan")
        if (
            joint_record["actual_reproduction_resolutions"]
            != exposure["prospective_reproduction_resolutions"]
        ):
            raise RuntimeError("enabled landmark resolutions differ from prospective scratch plan")

        # Prove checkpointing remains available after observers restored.
        post_independent = independent.save_full_checkpoint(output_root / "independent_post_landmark.sechk")
        post_joint = joint.save_full_checkpoint(output_root / "joint_post_landmark.sechk")

        result: dict[str, Any] = {
            "schema": SCHEMA,
            "evidence_class": "HISTORICAL_NONFRESH_MECHANICAL_PREFLIGHT",
            "historical_seed": HISTORICAL_SEED,
            "historical_seed_selection_rule": "first seed in the already-consumed frozen 409xxx panel; not selected by joint effect or genotype contrast",
            "fresh_seed_selection_performed": False,
            "scientific_effect_assessment_performed": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "graph_initializer_sha256": graph_sha,
            "initial_builtin_resolver_type": initial_resolver_type,
            "initial_tick0_checkpoint_ok": tick0_checkpoint_ok,
            "rolling_checkpoint_write_count_before_landmark": checkpoint_writes,
            "first_effective_joint_tick": int(exposure["tick"]),
            "expected_first_effective_joint_tick": EXPECTED_FIRST_EFFECTIVE_TICK,
            "rolling_checkpoint_tick": int(rolling_meta["tick"]),
            "branch_source_state_sha256": rolling_meta["state_sha256"],
            "resolver_object_remained_builtin": True,
            "resolver_instance_override_leak_after_scout": False,
            "branch_configs_equal_except_transaction_schema": True,
            "disabled_scout_replay_semantic_exact": True,
            "disabled_scout_replay_semantic_leaf_count": int(replay["semantic_leaf_count"]),
            "independent_landmark_plan_exact_to_discarded_scout": True,
            "prospective_joint_plan_exact_to_enabled_landmark": True,
            "prospective_joint_resolutions_exact_to_enabled_landmark": True,
            "post_observer_independent_checkpoint_ok": post_independent.is_file(),
            "post_observer_joint_checkpoint_ok": post_joint.is_file(),
            "simulation_step_calls": int(exposure["tick"] + 1 + 2),
            "claim_boundary": "Mechanical checkpoint/observer/replay plumbing only on a consumed historical source; no fresh supply or scientific joint-effect inference.",
        }
        result["result_canonical_sha256"] = canonical_sha(result)
        (output_root / "preflight_result.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        )
        return result
    except Exception:
        # Preserve failed first-run output for diagnosis; never silently retry in place.
        raise


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output-root", type=Path, default=PREFLIGHT_ROOT)
    args = ap.parse_args()
    result = run_preflight(args.output_root.resolve())
    print(json.dumps({
        "result_canonical_sha256": result["result_canonical_sha256"],
        "historical_seed": result["historical_seed"],
        "first_effective_joint_tick": result["first_effective_joint_tick"],
        "disabled_scout_replay_semantic_exact": result["disabled_scout_replay_semantic_exact"],
        "prospective_joint_plan_exact_to_enabled_landmark": result["prospective_joint_plan_exact_to_enabled_landmark"],
    }, ensure_ascii=False))

if __name__ == "__main__":
    main()
