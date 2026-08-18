# PRED-SV4 local run commands

Current phase: **PREREGISTRATION_SOURCE_FROZEN / TARGET_PENDING**. Formal seeds `69401..69408` MUST NOT run until canonical target freeze. Seeds `693xx` are excluded because `69301` was used by a nonformal physical smoke before preregistration.

Smoke / regression only:

```bash
PYTHONPATH=src pytest -q tests/test_subject_vm_prediction_physical_closure_experiment.py
```

After a future target freeze, the authorized development form will be:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_physical_closure_psv4_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_physical_closure_psv4_v1/target.json \
  --output-root "$(se-workspace path result)/pred_sv4_development" \
  --max-workers 4
```

Independent assessment consumes the frozen `raw/` directory. Do not omit `--max-workers` for formal parallel execution.
