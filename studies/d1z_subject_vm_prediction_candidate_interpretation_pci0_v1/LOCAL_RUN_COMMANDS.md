# PRED-CI0 local development commands

Do **not** run the development seeds until `target.json` exists, verifies against the committed preregistration source tree, and its canonical SHA is recorded in machine state.

Write/verify target (only during preregistration freeze):

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_prediction_candidate_interpretation_pci0 write-target \
  --project . \
  --output studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/target.json

PYTHONPATH=src python -m se.experiments.subject_vm_prediction_candidate_interpretation_pci0 verify-target \
  --project . \
  --target studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/target.json
```

After target identity is frozen in machine state, run the development panel with explicit workers:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/target.json \
  --output "$(se-workspace path result)/pred_ci0_development" \
  --max-workers 4
```

Independent raw-record assessment:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/target.json \
  --input-root "$(se-workspace path result)/pred_ci0_development/raw" \
  --output "$(se-workspace path result)/pred_ci0_development/independent_assessment.json"
```
