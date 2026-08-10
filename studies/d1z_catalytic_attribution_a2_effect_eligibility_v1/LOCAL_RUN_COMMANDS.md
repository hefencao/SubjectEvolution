```bash
TARGET="protocols/targets/catalytic_attribution_a2_effect_eligibility_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a2_effect_eligibility_result.json"
PYTHONPATH=src python -m se.experiments.catalytic_attribution_a2_effect_eligibility verify-target --target "$TARGET"
PYTHONPATH=src python -m se.experiments.catalytic_attribution_a2_effect_eligibility run --target "$TARGET" --output "$OUT" --max-workers 8
```
