# SG-16 local run commands

```bash
TARGET=protocols/targets/subject_vm_reproduction_opportunity_leverage_sg16_v1.json
ROOT="$(se-workspace path result)/sg16_reproduction_opportunity_leverage"
mkdir -p "$ROOT/sources"
```

每个 formal source 是独立、完整的两臂运行；这是 source-shard 执行，不是降低科学 panel：

```bash
for SEED in 27101 27102 27103 27104 27105 27106 27107 27108; do
  PYTHONPATH=src python -m se.experiments.subject_vm_reproduction_opportunity_leverage_sg16 \
    run-source \
    --seed "$SEED" \
    --output "$ROOT/sources/source_${SEED}.json" \
    --assessment-output "$ROOT/sources/assessment_${SEED}.json"
done
```

汇总只接受 target 中冻结的 8 个 seed：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_reproduction_opportunity_leverage_sg16 \
  assemble-formal \
  --target "$TARGET" \
  --source-dir "$ROOT/sources" \
  --output "$ROOT/sg16_formal_report.json" \
  --assessment-output "$ROOT/sg16_formal_assessment.json"
```

不要在 formal 结果后修改 season period/duration、learning rate、readout/feedback gate、reproduction threshold/cost、horizon 或资格门。
