# CAT-A4 local formal run

```bash
TARGET="protocols/targets/catalytic_attribution_a4_source_consequence_specificity_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a4_source_consequence_specificity_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a4_source_consequence_surface verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a4_source_consequence_surface run \
  --target "$TARGET" \
  --output "$OUT" \
  --max-workers 8
```
