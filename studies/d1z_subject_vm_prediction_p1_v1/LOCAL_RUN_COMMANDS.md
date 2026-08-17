# PRED-P1 development local run

```bash
OUT="$(se-workspace path result)/subject_vm_prediction_p1_development"
PYTHONPATH=src python studies/d1z_subject_vm_prediction_p1_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_p1_v1/target.json \
  --output-root "$OUT" \
  --max-workers 4
```

Re-running the same command skips target-matching completed records. Partial records are execution state only, not evidence.
