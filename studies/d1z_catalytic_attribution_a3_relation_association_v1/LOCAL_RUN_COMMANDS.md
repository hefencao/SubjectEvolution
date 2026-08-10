# CAT-A3 local formal run

```bash
TARGET="protocols/targets/catalytic_attribution_a3_relation_association_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a3_relation_association_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a3_relation_association verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a3_relation_association run \
  --target "$TARGET" \
  --output "$OUT" \
  --max-workers 8
```
