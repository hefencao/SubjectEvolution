# CAT-A6 local formal run

```bash
TARGET="protocols/targets/catalytic_attribution_a6_reception_lifecycle_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a6_reception_lifecycle_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a6_reception_lifecycle verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a6_reception_lifecycle run \
  --target "$TARGET" \
  --output "$OUT" \
  --max-workers 8
```
