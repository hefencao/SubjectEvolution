import json
from pathlib import Path
import math

from se.experiments.subject_vm_original_attribution_step_normalization_sg41 import DEVELOPMENT_SEEDS,TRAINING_EPISODES,SCHEMES,_factor


def test_sg41_step_schedules_are_feedback_count_only_and_parameter_free():
    assert DEVELOPMENT_SEEDS == (41001,41002)
    assert TRAINING_EPISODES == 192
    assert SCHEMES == ("fixed-step","inverse-sqrt-feedback-count","inverse-feedback-count")
    assert _factor("fixed-step",7) == 1.0
    assert math.isclose(_factor("inverse-sqrt-feedback-count",4),0.5)
    assert math.isclose(_factor("inverse-feedback-count",4),0.25)


def test_sg41_source_does_not_consult_causal_identity_for_step_schedule():
    source=Path("src/se/experiments/subject_vm_original_attribution_step_normalization_sg41.py").read_text(encoding="utf-8")
    assert '"causal_identity_observed":False' in source
    assert '"action_observed":False' in source
    assert '"loss_sign_observed":False' in source
    assert '"only_feedback_count_observed":True' in source


def test_sg41_fixed_wrapper_equivalence_audit():
    d=json.loads(Path("studies/d1z_subject_vm_original_attribution_step_normalization_sg41_v1/development_fixed_path_equivalence.json").read_text(encoding="utf-8"))
    assert d["sg38_record_exact"] is True
    assert d["direct_sha256"] == d["wrapped_sha256"]
