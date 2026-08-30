from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY))
from contract import (
    ASSIGNMENTS, BLOCKS, BRANCH_SCHEMA, CELLS, D, IDENTIFIED_LABEL, MEDIATION_PAIR_SAMPLE_SEEDS,
    PANEL_TICKS, STRUCTURE_PANELS, SUCCESS_LABEL, aligned_nonzero, assemble_panel, assess_block,
    assess_branch, mediation_pair_ordinals, mediation_pairs, sign, structure_pairs,
)


def _intent(entity: int = 1, subject: int = 11, action: int = 0) -> dict:
    return {"entity_id": entity, "subject_id": subject, "intent_id": 7, "final_action": action, "controller_kind": 1, "target_index": -1, "target_entity_id": 0, "direction_x": 0, "direction_y": 0, "argument_coordinates": None, "argument_values": None}


def _owner(entity: int = 1, subject: int = 11, accepted: bool = False, energy: float = 10.0) -> dict:
    return {"entity_id": entity, "subject_id": subject, "lineage_id": 5, "generation": 1, "pre_energy": energy, "pre_fertility": 1.0, "reproduction_requirement": 4.0, "reproduction_eligible": True, "reproduction_probability": 0.25, "post_energy": energy, "post_fertility": 1.0, "accepted_reproduction": accepted}


def _identified_branch(pair_ordinal: int, structures: tuple[int, int], side: int, learned_accepts: bool = True) -> dict:
    orientation = 1 if side == structures[0] else -1
    neutral_accepts = not learned_accepts
    return {
        "schema": BRANCH_SCHEMA, "pair_ordinal": pair_ordinal, "structures": list(structures), "structure_side": side, "side_orientation": orientation,
        "raw_status": "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN", "anchor_tick": 20,
        "boundary": {
            "treated_owner_keys": ["1:11"], "treated_owner_count": 1,
            "write_rows": [{"owner_key": "1:11", "entity_id": 1, "subject_id": 11, "generation": 1, "treatment_structure_index": side, "current_structure_index": side}],
            "neutral_clone_exact_before_intervention": True, "neutral_intervention_scope_exact": True,
            "neutral_masked_post_intervention_matches_source": True, "future_learning_enabled_both_branches": True,
            "owner_generation_requirement": 1, "structure_identity_exact": True,
        },
        "branch_records": [{
            "record_index": 0, "world_tick": 21,
            "learned": {"pre_world_body_sha256": "same", "canonical_intents": [_intent(action=1)], "owners": [_owner(accepted=learned_accepts)]},
            "neutral": {"pre_world_body_sha256": "same", "canonical_intents": [_intent(action=2)], "owners": [_owner(accepted=neutral_accepts)]},
        }],
    }


def _censor_branch(pair_ordinal: int, structures: tuple[int, int], side: int) -> dict:
    return {"schema": BRANCH_SCHEMA, "pair_ordinal": pair_ordinal, "structures": list(structures), "structure_side": side, "side_orientation": 1 if side == structures[0] else -1, "raw_status": "CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY", "anchor_tick": None, "branch_records": []}


def _arm(block: dict, assignment: str, cell: str, *, support_pair: int | None = None, support_cohort: bool = False) -> dict:
    panel = block["panel"]
    counts = {}
    if support_pair is not None:
        s1, s2 = structure_pairs()[support_pair]
        if cell == "H1":
            counts = {str(s1): 2, str(s2): 0}
        else:
            counts = {str(s1): 1, str(s2): 1}
    branches = []
    if cell == "H1":
        for pi, pair in zip(mediation_pair_ordinals(panel), mediation_pairs(panel), strict=True):
            for side in pair:
                if support_cohort and pi == support_pair and assignment == "A" and side == pair[0]:
                    branches.append(_identified_branch(pi, pair, side, learned_accepts=True))
                else:
                    branches.append(_censor_branch(pi, pair, side))
    return {
        "block_id": block["id"], "panel": panel, "cohort": block["cohort"], "world_seed": block["world_seed"],
        "assignment_seed": block["assignment_seed"], "replacement_seed": block["replacement_seed"], "structure_seed": STRUCTURE_PANELS[panel],
        "assignment": assignment, "cell": cell, "ticks_recorded": PANEL_TICKS,
        "world_identity_sha256": f"world-{block['id']}", "structure_panel_sha256": f"panel-{panel}",
        "treatment_structure_index_by_lineage": {"1": 0}, "reciprocal_assignment_integrity": True,
        "descendant_parent_births_by_treatment_structure_index": counts,
        "parent_child_identity_all": True, "newborn_acquired_delta_zero_all": True, "inherit_structure_on_birth": True,
        "parent_copy_pre_replacement_all": True, "neutral_replacement_count": 1 if cell == "H0" else 0, "birth_count": 1,
        "neutral_replacement_parent_identity_different_all": True, "neutral_replacement_source_panel_all": True,
        "neutral_replacement_nonstructural_unchanged_all": True, "neutral_replacement_before_next_activation_all": True,
        "observer_lineage_or_structure_feedback": False, "designer_fitness_or_reward": False,
        "mediation_branches": branches,
    }


def test_fresh_geometry_and_pair_sampling_are_deterministic() -> None:
    assert STRUCTURE_PANELS == {"P1": 98601, "P2": 98602}
    assert MEDIATION_PAIR_SAMPLE_SEEDS == {"P1": 99001, "P2": 99002}
    assert len(BLOCKS) == 8 and len(ASSIGNMENTS) == 2 and CELLS == ("H1", "H0")
    assert mediation_pair_ordinals("P1") == [1, 9]
    assert mediation_pairs("P1") == [(2, 3), (18, 19)]
    assert mediation_pair_ordinals("P2") == [1, 10]
    assert mediation_pairs("P2") == [(2, 3), (20, 21)]
    for panel in STRUCTURE_PANELS:
        assert len(set(mediation_pair_ordinals(panel))) == 2


def test_primary_contrast_zero_denominator_and_alignment() -> None:
    assert D(0, 0) == 0.0 and D(2, 0) == 1.0 and D(0, 2) == -1.0
    assert sign(0.0) == 0 and sign(0.1) == 1 and sign(-0.1) == -1
    assert aligned_nonzero(0.2, 1.0) is True
    assert aligned_nonzero(-0.2, 1.0) is False


def test_branch_censor_is_valid_and_never_evaluable() -> None:
    pair = (2, 3)
    row = assess_branch(_censor_branch(1, pair, 2))
    assert row["valid"] is True and row["evaluable"] is False and row["identified"] is False


def test_branch_identifies_same_owner_and_structure_oriented_positive_S1() -> None:
    row = assess_branch(_identified_branch(1, (2, 3), 2, learned_accepts=True))
    assert row["valid"] is True and row["identified"] is True and row["status"] == IDENTIFIED_LABEL
    assert row["witnesses"][0]["structure_oriented_M"] == 1


def test_branch_identifies_structure_oriented_positive_S2_with_opposite_raw_direction() -> None:
    row = assess_branch(_identified_branch(1, (2, 3), 3, learned_accepts=False))
    assert row["identified"] is True
    assert row["witnesses"][0]["branch_B4_direction"] == -1
    assert row["witnesses"][0]["structure_oriented_M"] == 1


def test_branch_wrong_anchor_structure_fails_closed() -> None:
    raw = _identified_branch(1, (2, 3), 2)
    raw["boundary"]["write_rows"][0]["current_structure_index"] = 3
    row = assess_branch(raw)
    assert row["valid"] is False and row["status"] == "INVALID_ANCHOR_SCOPE"


def test_branch_first_divergence_outside_treated_owner_fails_closed() -> None:
    raw = _identified_branch(1, (2, 3), 2)
    raw["branch_records"][0]["learned"]["canonical_intents"] = [_intent(entity=9, subject=99, action=1)]
    raw["branch_records"][0]["neutral"]["canonical_intents"] = [_intent(entity=9, subject=99, action=2)]
    row = assess_branch(raw)
    assert row["valid"] is False and row["status"] == "FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH"


def test_branch_preintent_projection_mismatch_fails_closed() -> None:
    raw = _identified_branch(1, (2, 3), 2)
    raw["branch_records"][0]["neutral"]["pre_world_body_sha256"] = "different"
    row = assess_branch(raw)
    assert row["valid"] is False and row["status"] == "INVALID_PREINTENT_WORLD_DIVERGENCE"


def test_block_keeps_primary_with_mediation_censors() -> None:
    block = BLOCKS[0]
    pi = mediation_pair_ordinals(block["panel"])[0]
    reports = {(a, c): _arm(block, a, c, support_pair=pi, support_cohort=False) for a in ASSIGNMENTS for c in CELLS}
    assessed = assess_block(reports, block["id"])
    pair = assessed["pair_results"][pi]
    assert assessed["integrity_ok"] is True and assessed["invalid_branch_count"] == 0
    assert pair["C_H1"] == 1.0 and pair["C_H0"] == 0.0
    assert all(not x["evaluable"] for x in pair["mediation_branches"])


def test_full_synthetic_panel_identifies_same_selected_pair_per_panel() -> None:
    blocks = []
    for block in BLOCKS:
        pi = mediation_pair_ordinals(block["panel"])[0]
        support = block["id"].endswith("A1") or block["id"].endswith("B1")
        reports = {(a, c): _arm(block, a, c, support_pair=pi, support_cohort=support) for a in ASSIGNMENTS for c in CELLS}
        blocks.append(assess_block(reports, block["id"]))
    panel = assemble_panel(blocks)
    assert panel["status"] == SUCCESS_LABEL
    assert panel["selection_qualification"] is True and panel["identified_pair_count"] == 2
    assert panel["all_predeclared_blocks_used"] is True and panel["mediation_opportunity_primary_censor"] is False


def test_wrong_structure_oriented_branch_direction_does_not_support_pair() -> None:
    blocks = []
    for block in BLOCKS:
        pi = mediation_pair_ordinals(block["panel"])[0]
        reports = {(a, c): _arm(block, a, c, support_pair=pi, support_cohort=False) for a in ASSIGNMENTS for c in CELLS}
        if block["id"].endswith("A1") or block["id"].endswith("B1"):
            pair = mediation_pairs(block["panel"])[0]; s1 = pair[0]
            reports[("A", "H1")]["mediation_branches"] = [
                _identified_branch(pi, pair, s1, learned_accepts=False) if int(x["pair_ordinal"]) == pi and int(x["structure_side"]) == s1 else x
                for x in reports[("A", "H1")]["mediation_branches"]
            ]
        blocks.append(assess_block(reports, block["id"]))
    panel = assemble_panel(blocks)
    assert panel["selection_qualification"] is False


def test_any_mechanical_branch_invalidity_fails_panel_closed() -> None:
    blocks = []
    for block in BLOCKS:
        pi = mediation_pair_ordinals(block["panel"])[0]
        reports = {(a, c): _arm(block, a, c, support_pair=pi, support_cohort=True) for a in ASSIGNMENTS for c in CELLS}
        if block["id"] == "P1A1":
            raw = reports[("A", "H1")]["mediation_branches"][0]
            raw["boundary"]["neutral_clone_exact_before_intervention"] = False
        blocks.append(assess_block(reports, block["id"]))
    panel = assemble_panel(blocks)
    assert panel["status"] == "INVALID_FAIL_CLOSED" and panel["selection_qualification"] is False
    assert panel["invalid_branch_count"] == 1


def test_runner_worker_contract_without_execution() -> None:
    spec = importlib.util.spec_from_file_location("integrated_panel", STUDY / "run_panel.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    assert len(module.jobs()) == 32
    assert module.resolve_max_workers(16, 32) == 16
    assert 1 <= module.resolve_max_workers(0, 32) <= 16
    try:
        module.resolve_max_workers(8, 32)
    except ValueError:
        pass
    else:
        raise AssertionError("max-workers=8 must be rejected")


def test_source_declares_positive_allowlist_and_forbids_full_checkpoint_subtraction() -> None:
    source = (STUDY / "run_probe.py").read_text(encoding="utf-8")
    assert "def preintent_world_body_projection" in source
    assert "PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS" in source
    assert "last_feedback_plasticity_batch" not in source
    projection_body = source.split("def preintent_world_body_projection", 1)[1].split("def _preintent_world_body_sha", 1)[0]
    assert "_full_checkpoint_state" not in projection_body


def test_prereg_contract_contains_no_simulation_call() -> None:
    source = (STUDY / "contract.py").read_text(encoding="utf-8")
    assert "Simulation(" not in source


def test_finalization_closes_all_writers_before_atomic_publish(tmp_path: Path) -> None:
    spec = importlib.util.spec_from_file_location("integrated_probe", STUDY / "run_probe.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    partial = tmp_path / "_partial_arm"; final = tmp_path / "arm"; partial.mkdir()
    events = []
    class Owner:
        def __init__(self, name: str): self.name = name
        def close(self):
            assert partial.is_dir() and not final.exists()
            events.append(self.name)
    class Sim:
        def __init__(self):
            self.knowledge = Owner("knowledge"); self.evolution_progress = Owner("evolution"); self.metrics = Owner("metrics")
    sims = (Sim(), Sim())
    module.finalize_arm_directory(partial=partial, final=final, simulations=sims)
    assert final.is_dir() and not partial.exists()
    assert events == ["knowledge", "evolution", "metrics", "knowledge", "evolution", "metrics"]


def test_recovered_write_coverage_must_match_whole_tick_accounting() -> None:
    spec = importlib.util.spec_from_file_location("integrated_probe_coverage", STUDY / "run_probe.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    delta = {"updated_nodes": 2, "updated_edges": 1, "applied_l1_delta": 0.75}
    owners = [{"updated_nodes": 1, "updated_edges": 1, "applied_l1_delta": 0.5}, {"updated_nodes": 1, "updated_edges": 0, "applied_l1_delta": 0.25}]
    assert module.recovered_write_coverage_exact(delta, owners) is True
    owners[1]["applied_l1_delta"] = 0.20
    assert module.recovered_write_coverage_exact(delta, owners) is False
