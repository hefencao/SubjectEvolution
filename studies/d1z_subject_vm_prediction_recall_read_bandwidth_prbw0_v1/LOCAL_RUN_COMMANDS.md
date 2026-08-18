# PRED-RBW0 local development run

Formal execution is **not authorized until target freeze**. After a canonical target exists, use:

```bash
TARGET=studies/d1z_subject_vm_prediction_recall_read_bandwidth_prbw0_v1/target.json
OUT="$(se-workspace path result)/pred_rbw0_development"

PYTHONPATH=src python studies/d1z_subject_vm_prediction_recall_read_bandwidth_prbw0_v1/run_development.py \
  --project . --target "$TARGET" --output-root "$OUT" --max-workers 4 --overwrite

PYTHONPATH=src python studies/d1z_subject_vm_prediction_recall_read_bandwidth_prbw0_v1/independent_assessment.py \
  --target "$TARGET" --raw-root "$OUT/raw" --output "$OUT/independent_assessment.json"
```
