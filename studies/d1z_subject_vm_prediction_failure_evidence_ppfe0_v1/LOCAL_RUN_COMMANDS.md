# PRED-PFE0 local development

```bash
TARGET="studies/d1z_subject_vm_prediction_failure_evidence_ppfe0_v1/target.json"
OUT="$(se-workspace path result)/pred_pfe0"

PYTHONPATH=src python studies/d1z_subject_vm_prediction_failure_evidence_ppfe0_v1/run_development.py --project . --target "$TARGET" --output-root "$OUT" --max-workers 4 --overwrite
PYTHONPATH=src python studies/d1z_subject_vm_prediction_failure_evidence_ppfe0_v1/independent_assessment.py --target "$TARGET" --raw-root "$OUT/raw" --output "$OUT/independent_assessment.json"
```
