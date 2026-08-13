# SG-11G2 local commands

```bash
CONFIG=configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json
TARGET=protocols/targets/subject_vm_catalytic_value_lifecycle_bridge_g2_v1.json
OUT=analyses/d1z_subject_vm_catalytic_value_lifecycle_bridge_g2_v1/final
```

Development（非 formal evidence）：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_catalytic_value_lifecycle_bridge_g2 \
  --config "$CONFIG" --output "$OUT/development" --max-workers 2 --overwrite
```

Formal：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_catalytic_value_lifecycle_bridge_g2 \
  --config "$CONFIG" --target "$TARGET" --output "$OUT/formal" --max-workers 4 --overwrite
PYTHONPATH=src python -m se.analysis.subject_vm_catalytic_value_lifecycle_bridge_g2 \
  --target "$TARGET" --study "$OUT/formal/study_report.json" --output "$OUT/formal/assessment.json"
```
