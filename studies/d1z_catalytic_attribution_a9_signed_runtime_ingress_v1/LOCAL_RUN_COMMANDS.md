```bash
TARGET="protocols/targets/catalytic_attribution_a9_signed_runtime_ingress_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a9_signed_runtime_ingress_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a9_signed_runtime_ingress verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a9_signed_runtime_ingress run \
  --target "$TARGET" \
  --output "$OUT" \
  --max-workers 8
```
