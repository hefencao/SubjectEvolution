import importlib.util, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
RUN=Path(__file__).with_name("run_review.py")
spec=importlib.util.spec_from_file_location("movement_activation_review",RUN); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

def review(): return mod.audit()
def test_zero_simulation_boundary():
    r=review(); assert r["execution_boundary"]["simulation_runs"]==0 and r["execution_boundary"]["simulation_step_calls"]==0

def test_defect_is_exactly_source_bound():
    r=review(); d=r["blocking_integration_defect"]; assert d["pure_mediator_returns_modified_intents"] and d["simulation_wrapper_discards_modified_intents"] and not d["valid_target_bearing_propagates_to_world"]

def test_natural_supply_is_not_oracular():
    r=review(); s=r["natural_activation_supply"]; assert s["supply_observable_in_principle"] and not s["hidden_structure_genotype_lineage_fitness_used"]

def test_science_is_blocked_not_rescued():
    r=review(); assert not r["estimand_resolution"]["scientific_activation_admissible_now"] and not r["estimand_resolution"]["fresh_panel_authorized"]

def test_repair_requires_real_step_regression_and_full():
    r=review(); x=r["repair_contract"]; assert "Simulation.step" in x["required_regression"] and x["full_required"]

def test_historical_full_is_preserved_but_claim_corrected():
    r=review(); h=r["historical_full_interpretation"]; assert h["v0_524_full_still_valid_for_tested_tree"] and len(h["v0_524_full_report_sha256"])==64
