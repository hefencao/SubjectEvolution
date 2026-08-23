from pathlib import Path
import importlib.util


ROOT = Path(__file__).resolve().parents[1]


def _module():
    path = ROOT / "scripts" / "test_tiers.py"
    spec = importlib.util.spec_from_file_location("test_tiers", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_every_pytest_file_belongs_to_exactly_one_operational_tier() -> None:
    module = _module()
    files = sorted((ROOT / "tests").glob("test_*.py"))
    counts = module.suite_counts(files)
    assert counts["all"] == len(files)
    assert counts["core"] + counts["research"] + counts["hardware"] == len(files)
    assert counts["core"] < counts["all"]
    assert counts["research"] > 0


def test_specific_studies_and_real_device_parity_are_not_in_full_core() -> None:
    module = _module()
    assert module.classify_test_file("tests/test_d2_functional_modules.py") == "research"
    assert module.classify_test_file("tests/test_subject_vm_communication_sender_c3.py") == "research"
    assert module.classify_test_file("tests/test_subject_vm_thought_event_t2_degradation.py") == "research"
    assert module.classify_test_file("tests/test_parity.py") == "hardware"
    assert module.classify_test_file("tests/test_checkpoint_replay.py") == "core"
    assert module.classify_test_file("tests/test_subject_vm_feedback_plasticity.py") == "core"


def test_study_specific_generic_names_are_research_not_full_core() -> None:
    module = _module()
    for name in (
        "test_equilibrium_flux.py",
        "test_integrated_baseline.py",
        "test_legacy_feedback_evolution_f0.py",
        "test_subject_vm_feedback_ingress_fbi2_source_health.py",
        "test_subject_vm_feedback_mixing_standing_variation.py",
        "test_subject_vm_feedback_relation_reachability.py",
        "test_subject_vm_feedback_structure_interaction_probe.py",
        "test_subject_vm_topology_evolution_sg06a_source_health.py",
        "test_subject_vm_pred_oa0_objective_assessor.py",
    ):
        assert module.classify_test_file(f"tests/{name}") == "research"
    assert module.classify_test_file("tests/test_exact_patch_replay.py") == "core"
