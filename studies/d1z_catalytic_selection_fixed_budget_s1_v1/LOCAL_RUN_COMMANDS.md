# CAT-S1 local formal run

```bash
TARGET="protocols/targets/catalytic_selection_fixed_budget_s1_v1.json"
OUT="$(se-workspace path result)/catalytic_selection_fixed_budget_s1_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_selection_fixed_budget_s1 verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_selection_fixed_budget_s1 run \
  --target "$TARGET" \
  --output "$OUT"
```

正式运行可能较长。不要修改 seed、tick offset、32 opportunity/cycle、pressure initial energy 5.0、120/240 horizon、3/4 contest、0.95/0.12 access、physical cost、resource conversion 或 7/8 gate 来 rescue。
