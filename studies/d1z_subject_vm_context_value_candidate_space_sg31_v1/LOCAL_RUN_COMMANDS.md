# SG-31 local commands

```bash
TARGET=protocols/targets/subject_vm_context_value_candidate_space_sg31_v1.json
OUT=analyses/d1z_subject_vm_context_value_candidate_space_sg31_v1/final
```

Formal（8-source；`--max-workers` 不进入 scientific identity）：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_context_value_candidate_space_sg31 formal \
  --target "$TARGET" \
  --output "$OUT/formal" \
  --max-workers 8 \
  --overwrite
```
