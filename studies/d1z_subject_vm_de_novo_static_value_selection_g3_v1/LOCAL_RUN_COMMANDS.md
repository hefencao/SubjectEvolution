# SG-11G3 local/formal commands

```bash
TARGET="protocols/targets/subject_vm_de_novo_static_value_selection_g3_v1.json"
OUT="$(se-workspace path result)/sg11g3_de_novo_static_value_selection"

PYTHONPATH=src python -m se.experiments.subject_vm_de_novo_static_value_selection_g3 \
  --target "$TARGET" \
  --output "$OUT/formal" \
  --max-workers 4 \
  --overwrite

PYTHONPATH=src python -m se.analysis.subject_vm_de_novo_static_value_selection_g3 \
  --report "$OUT/formal/study_report.json" \
  --target "$TARGET" \
  --output "$OUT/formal/assessment.json"
```

`--max-workers` 只影响 independent-source execution metadata，不进入 scientific SHA。当前 240 tick 是 controlled selection horizon，不解释为 long-run。
