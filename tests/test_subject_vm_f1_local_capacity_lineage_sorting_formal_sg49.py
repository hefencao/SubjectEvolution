from pathlib import Path
from se.experiments.subject_vm_f1_local_capacity_lineage_sorting_formal_sg49 import Criteria


def test_sg49_formal_directional_rule_is_not_effect_size_tuned():
    c=Criteria();c.validate()
    assert c.required_source_count==6
    assert c.require_positive_median is True


def test_sg49_formal_readme_keeps_continuous_capacity_out_of_gate():
    text=Path("studies/d1z_subject_vm_f1_local_capacity_lineage_sorting_sg49_v1/README.md").read_text(encoding="utf-8")
    assert "Fine-grained continuous common-garden uplift is descriptive only" in text
    assert "No effect-size floor is tuned from development" in text


def test_sg49_frozen_formal_target_verifies():
    from se.experiments.subject_vm_f1_local_capacity_lineage_sorting_formal_sg49 import verify_target
    result=verify_target(target_path=Path("protocols/targets/subject_vm_f1_local_capacity_lineage_sorting_sg49_v1.json"),project_root=Path("."))
    assert result["passed"] is True
    assert result["source_count"] == 8
    assert result["expected_record_count"] == 80
