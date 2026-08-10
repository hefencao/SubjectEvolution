# CAT-A8 local run commands

```bash
TARGET="protocols/targets/catalytic_attribution_a8_consequence_content_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a8_consequence_content_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a8_consequence_content verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a8_consequence_content run \
  --target "$TARGET" \
  --output "$OUT" \
  --max-workers 8
```
