# SG-11G4 local commands

```bash
TARGET=protocols/targets/subject_vm_value_action_context_generalization_g4_v1.json
OUT=results/sg11g4_formal
PYTHONPATH=src python -m se.experiments.subject_vm_value_action_context_generalization_g4 \
  --target "$TARGET" --output "$OUT" --max-workers 4 --overwrite
PYTHONPATH=src python -m se.analysis.subject_vm_value_action_context_generalization_g4 \
  --report "$OUT/study_report.json" --target "$TARGET" --output "$OUT/assessment.json"
```

`--max-workers` 只并行 independent source，不进入 scientific identity。
