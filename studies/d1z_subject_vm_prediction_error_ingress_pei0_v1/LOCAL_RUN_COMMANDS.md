# PRED-ERR-I0 local run commands

Do not run the development panel until `target.json` exists, verifies against the current source tree, and its canonical SHA is recorded in machine state.

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/target.json \
  --output "$(se-workspace path result)/pred_err_i0_development" \
  --max-workers 4
```

Then independently assess raw records:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/target.json \
  --input-root "$(se-workspace path result)/pred_err_i0_development/raw" \
  --output "$(se-workspace path result)/pred_err_i0_development/independent_assessment.json"
```
