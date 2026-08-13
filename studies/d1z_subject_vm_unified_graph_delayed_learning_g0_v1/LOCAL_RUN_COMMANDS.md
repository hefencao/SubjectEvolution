# SG-11G0 local commands

```bash
CONFIG=configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json
TARGET=protocols/targets/subject_vm_unified_graph_delayed_learning_g0_v1.json
OUT=analyses/d1z_subject_vm_unified_graph_delayed_learning_g0_v1/final
```

Development（仅复现 development disclosure，不是 formal evidence）：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_unified_graph_delayed_learning_g0 \
  --config "$CONFIG" \
  --output "$OUT/development" \
  --max-workers 2 \
  --overwrite
```

Formal（8-source target；worker 数不进入 scientific identity）：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_unified_graph_delayed_learning_g0 \
  --config "$CONFIG" \
  --target "$TARGET" \
  --output "$OUT/formal" \
  --max-workers 4 \
  --overwrite

PYTHONPATH=src python -m se.analysis.subject_vm_unified_graph_delayed_learning_g0 \
  --target "$TARGET" \
  --study "$OUT/formal/study_report.json" \
  --output "$OUT/formal/assessment.json"
```

正式复现不得修改 target、seed、hidden horizon、holder derangement、feedback sign、plasticity 参数或资格门。`--max-workers` 只并行独立 source，不参与 scientific identity。
