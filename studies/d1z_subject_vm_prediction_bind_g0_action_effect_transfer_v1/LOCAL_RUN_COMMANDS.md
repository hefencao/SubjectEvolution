# BIND-G0 local run commands

The development panel is forbidden until `target.json` exists, verifies against the current source tree, and its canonical identity is recorded in machine state.

After preregistration, run the frozen 8-seed panel with an explicit worker cap:

```bash
PYTHONPATH=src python \
  studies/d1z_subject_vm_prediction_bind_g0_action_effect_transfer_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_bind_g0_action_effect_transfer_v1/target.json \
  --output "$(se-workspace path result)/bind_g0_action_effect_transfer_development" \
  --max-workers 4
```

Then run the raw-record-only independent assessor:

```bash
PYTHONPATH=src python \
  studies/d1z_subject_vm_prediction_bind_g0_action_effect_transfer_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_prediction_bind_g0_action_effect_transfer_v1/target.json \
  --input-root "$(se-workspace path result)/bind_g0_action_effect_transfer_development/raw" \
  --output "$(se-workspace path result)/bind_g0_action_effect_transfer_development/independent_assessment.json"
```
