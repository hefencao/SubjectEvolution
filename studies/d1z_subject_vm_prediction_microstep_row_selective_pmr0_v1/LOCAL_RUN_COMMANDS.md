# PRED-MR0 local development commands

State: **NOT AUTHORIZED until canonical target is frozen**.

After target freeze only:

```bash
TARGET=studies/d1z_subject_vm_prediction_microstep_row_selective_pmr0_v1/target.json
OUT="$(se-workspace path result)/pred_mr0_development"

PYTHONPATH=src python studies/d1z_subject_vm_prediction_microstep_row_selective_pmr0_v1/run_development.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 4 \
  --overwrite

PYTHONPATH=src python studies/d1z_subject_vm_prediction_microstep_row_selective_pmr0_v1/independent_assessment.py \
  --target "$TARGET" \
  --raw-root "$OUT/raw" \
  --output "$OUT/independent_assessment.json"
```

`719xx` is diagnostic-only. Formal development is restricted to fresh `72001..72004` after target freeze.
