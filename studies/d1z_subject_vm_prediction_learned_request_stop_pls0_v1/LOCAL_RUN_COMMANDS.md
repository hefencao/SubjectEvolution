# PRED-LS0 local development commands

State: **NOT AUTHORIZED until canonical target is frozen.** Diagnostic seeds `73891..73900` are design-only and excluded from evidence.

After target freeze only, use a fresh output root. **Do not resume or overwrite a partial panel.**

```bash
TARGET=studies/d1z_subject_vm_prediction_learned_request_stop_pls0_v1/target.json
OUT="$(se-workspace path result)/pred_ls0_development"

PYTHONPATH=src python studies/d1z_subject_vm_prediction_learned_request_stop_pls0_v1/run_development.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 4

PYTHONPATH=src python studies/d1z_subject_vm_prediction_learned_request_stop_pls0_v1/independent_assessment.py \
  --target "$TARGET" \
  --raw-root "$OUT/raw" \
  --output "$OUT/independent_assessment.json"
```

Fresh development is restricted to `73901..73908` after target freeze.
