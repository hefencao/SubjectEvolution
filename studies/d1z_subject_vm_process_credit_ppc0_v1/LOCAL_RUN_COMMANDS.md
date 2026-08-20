# PRED-PC0 local commands

Run only after the canonical target verifies. Use a fresh empty output root; do not resume or overwrite a partial panel.

```bash
PYTHONPATH=src python studies/d1z_subject_vm_process_credit_ppc0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_process_credit_ppc0_v1/target.json \
  --output-root "$(se-workspace path result)/pred_pc0_development" \
  --max-workers 4

PYTHONPATH=src python studies/d1z_subject_vm_process_credit_ppc0_v1/independent_assessment.py \
  --project . \
  --target studies/d1z_subject_vm_process_credit_ppc0_v1/target.json \
  --raw-root "$(se-workspace path result)/pred_pc0_development/raw" \
  --output "$(se-workspace path result)/pred_pc0_development/independent_assessment.json"
```
