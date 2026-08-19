# PRED-QC0 local commands

Formal development is **not authorized until the canonical target is frozen**. Diagnostic `715xx` is excluded from formal evidence. After target freeze:

```bash
TARGET=studies/d1z_subject_vm_prediction_cross_tick_query_carry_pqc0_v1/target.json
OUT="$(se-workspace path result)/pred_qc0_development"
PYTHONPATH=src python studies/d1z_subject_vm_prediction_cross_tick_query_carry_pqc0_v1/run_development.py \
  --project . --target "$TARGET" --output-root "$OUT" --max-workers 4
PYTHONPATH=src python studies/d1z_subject_vm_prediction_cross_tick_query_carry_pqc0_v1/independent_assessment.py \
  --target "$TARGET" --raw-root "$OUT/raw" --output "$OUT/independent_assessment.json"
```
