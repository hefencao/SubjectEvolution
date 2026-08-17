# PRED-G0 development local run

```bash
OUT="$(se-workspace path result)/subject_vm_prediction_g0_feature_generalization_development"
PYTHONPATH=src python studies/d1z_subject_vm_prediction_g0_feature_generalization_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_g0_feature_generalization_v1/target.json \
  --output-root "$OUT" \
  --max-workers 4

PYTHONPATH=src python studies/d1z_subject_vm_prediction_g0_feature_generalization_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_prediction_g0_feature_generalization_v1/target.json \
  --records-root "$OUT/records" \
  --output "$OUT/independent_summary.json"
```

The same command skips only records matching the frozen target identity. Partial records are execution state, not evidence.
