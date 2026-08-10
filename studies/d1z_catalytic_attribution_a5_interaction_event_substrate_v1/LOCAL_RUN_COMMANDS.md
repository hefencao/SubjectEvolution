# CAT-A5 local formal run

```bash
TARGET="protocols/targets/catalytic_attribution_a5_interaction_event_substrate_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a5_interaction_event_substrate_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a5_interaction_event_substrate verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a5_interaction_event_substrate run \
  --target "$TARGET" \
  --output "$OUT" \
  --max-workers 8
```
