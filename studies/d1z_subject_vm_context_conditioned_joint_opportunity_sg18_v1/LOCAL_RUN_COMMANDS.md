# SG-18 formal local commands

```bash
TARGET=studies/d1z_subject_vm_context_conditioned_joint_opportunity_sg18_v1/frozen/target.json
OUT="$(se-workspace path result)/sg18_context_conditioned_joint_opportunity"
mkdir -p "$OUT/sources"
PYTHONPATH=src python -m se.experiments.subject_vm_context_conditioned_joint_opportunity_sg18 run-panel \
  --target "$TARGET" \
  --source-dir "$OUT/sources" \
  --max-workers 4 \
  --execution-output "$OUT/panel_execution.json"
PYTHONPATH=src python -m se.experiments.subject_vm_context_conditioned_joint_opportunity_sg18 assemble-formal \
  --target "$TARGET" \
  --source-dir "$OUT/sources" \
  --output "$OUT/sg18_formal_report.json" \
  --assessment-output "$OUT/sg18_formal_assessment.json"
```

`--max-workers` 只属于 execution metadata，不进入 scientific identity。
