# PRED-OW0 local development commands

Formal development seeds are frozen in `target.json`. The entire `697xx` family is diagnostic-only and excluded from evidence.

```bash
TARGET=studies/d1z_subject_vm_prediction_ordinary_world_wiring_pow0_v1/target.json
RESULT_ROOT="$(se-workspace path result)/pred_ow0_development"

PYTHONPATH=src python studies/d1z_subject_vm_prediction_ordinary_world_wiring_pow0_v1/run_development.py \
  --project . \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  --max-workers 4 \
  --overwrite

PYTHONPATH=src python studies/d1z_subject_vm_prediction_ordinary_world_wiring_pow0_v1/independent_assessment.py \
  --target "$TARGET" \
  --raw-root "$RESULT_ROOT/raw" \
  --output "$RESULT_ROOT/independent_assessment.json"
```

Do not change seeds, target, graph fixture, paired cut, entity count or gates after execution.
