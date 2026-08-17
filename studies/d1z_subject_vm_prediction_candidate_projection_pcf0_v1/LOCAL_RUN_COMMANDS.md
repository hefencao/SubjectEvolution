# PRED-CF0 local development commands

Do not run the development panel until `target.json` exists, verifies against the committed source tree, and its canonical SHA is recorded in machine state.

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_candidate_projection_pcf0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_candidate_projection_pcf0_v1/target.json \
  --output "$(se-workspace path result)/pred_cf0_development" \
  --max-workers 4
```

Independent raw-record assessment:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_candidate_projection_pcf0_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_prediction_candidate_projection_pcf0_v1/target.json \
  --input-root "$(se-workspace path result)/pred_cf0_development/raw" \
  --output "$(se-workspace path result)/pred_cf0_development/independent_assessment.json"
```
