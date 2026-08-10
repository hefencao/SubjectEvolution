# CAT-A1 local commands

```bash
TARGET="protocols/targets/catalytic_attribution_a1_eligibility_cut_v1.json"
OUT="$(se-workspace path result)/catalytic_attribution_a1_eligibility_cut_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_attribution_a1_eligibility_cut verify-target --target "$TARGET"
PYTHONPATH=src python -m se.experiments.catalytic_attribution_a1_eligibility_cut run --target "$TARGET" --output "$OUT" --max-workers 8
```
