# CAT-A7 local formal run

```bash
TARGET="protocols/targets/catalytic_attribution_a7_reception_binding_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a7_reception_binding_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a7_reception_binding verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a7_reception_binding run \
  --target "$TARGET" \
  --output "$OUT" \
  --max-workers 8
```
