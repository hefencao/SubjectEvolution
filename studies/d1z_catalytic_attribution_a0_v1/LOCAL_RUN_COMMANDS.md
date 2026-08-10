# CAT-A0 local commands

```bash
TARGET="protocols/targets/catalytic_attribution_a0_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a0_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a0 verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a0 run \
  --target "$TARGET" \
  --output "$OUT" \
  --max-workers 8
```

`--max-workers` parallelizes independent sources only and is execution metadata, not scientific target identity.
