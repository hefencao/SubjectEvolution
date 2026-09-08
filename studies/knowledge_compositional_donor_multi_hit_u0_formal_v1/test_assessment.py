import json
from pathlib import Path

from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1.assessor import assess

HERE = Path(__file__).resolve().parent


def test_formal_assessment_exact() -> None:
    value = assess()
    frozen = json.loads((HERE / "assessment.json").read_text())
    assert value == frozen
    h = value["primary_full_denominator_histograms"]
    assert sum(h["E"].values()) == 136
    assert sum(h["F"].values()) == 136
    assert value["descriptive_decomposition"]["E"]["identifying"] == 0
    assert value["descriptive_decomposition"]["F"]["identifying"] == 0
    assert value["descriptive_decomposition"]["E"]["write_positive"] == 0
    assert value["descriptive_decomposition"]["F"]["write_positive"] == 0
