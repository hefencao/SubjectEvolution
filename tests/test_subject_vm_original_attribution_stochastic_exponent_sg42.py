import math
from pathlib import Path
from se.experiments.subject_vm_original_attribution_stochastic_exponent_sg42 import DEVELOPMENT_SEEDS,TRAINING_EPISODES,SCHEMES,_factor

def test_sg42_exponent_contract_is_theoretical_interior_point():
    assert DEVELOPMENT_SEEDS == (42001,42002)
    assert TRAINING_EPISODES == 192
    assert SCHEMES == ("fixed-step","inverse-sqrt-feedback-count","inverse-three-quarter-feedback-count","inverse-feedback-count")
    assert math.isclose(_factor("inverse-sqrt-feedback-count",16),16**-0.5)
    assert math.isclose(_factor("inverse-three-quarter-feedback-count",16),16**-0.75)
    assert math.isclose(_factor("inverse-feedback-count",16),16**-1.0)

def test_sg42_step_schedule_observes_feedback_count_only():
    src=Path("src/se/experiments/subject_vm_original_attribution_stochastic_exponent_sg42.py").read_text(encoding="utf-8")
    assert '"causal_identity_observed":False' in src
    assert '"action_observed":False' in src
    assert '"loss_sign_observed":False' in src
    assert '"only_feedback_count_observed":True' in src
    assert '"threshold_tuned_from_sg41_formal":False' in src


def test_sg42_local_operator_keeps_full_32_record_contract():
    source=Path("studies/d1z_subject_vm_original_attribution_stochastic_exponent_sg42_v1/run_development_fresh_processes.py").read_text(encoding="utf-8")
    assert 'SEEDS=(42001,42002)' in source
    assert 'WORLDS=("exposure-causal","defense-causal")' in source
    assert 'RECODINGS=("rest-contained","signal-contained")' in source
    assert len(__import__("se.experiments.subject_vm_original_attribution_stochastic_exponent_sg42",fromlist=["SCHEMES"]).SCHEMES) == 4


def test_sg42_local_operator_avoids_child_stderr_pipe_deadlock():
    source=Path("studies/d1z_subject_vm_original_attribution_stochastic_exponent_sg42_v1/run_development_fresh_processes.py").read_text(encoding="utf-8")
    assert "stderr=subprocess.PIPE" not in source
    assert "stderr=log_handle" in source
    assert 'logs=out/"logs"' in source
