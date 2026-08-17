# PRED-SV3 local run commands

Current phase: **IMPLEMENTED_NOT_PREREGISTERED / TARGET_PENDING**. Formal seeds `69201..69208` MUST NOT run until canonical target freeze.

Smoke / regression only:

```bash
PYTHONPATH=src pytest -q tests/test_subject_vm_prediction_context_sampler_manifestation_experiment.py
```

After a future target freeze, the authorized development form will be:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_context_sampler_manifestation_psv3_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_context_sampler_manifestation_psv3_v1/target.json \
  --output-root "$(se-workspace path result)/pred_sv3_development" \
  --max-workers 4
```

Independent assessment consumes the frozen `raw/` directory only. Do not omit `--max-workers` for formal parallel execution.
