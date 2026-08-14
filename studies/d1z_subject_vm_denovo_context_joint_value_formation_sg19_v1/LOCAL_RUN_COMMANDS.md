# SG-19 formal execution

From repository root:

```bash
TARGET=protocols/targets/subject_vm_denovo_context_joint_value_formation_sg19_v1.json
ARM_DIR=studies/d1z_subject_vm_denovo_context_joint_value_formation_sg19_v1/formal/arms
SOURCE_DIR=studies/d1z_subject_vm_denovo_context_joint_value_formation_sg19_v1/formal/sources

PYTHONPATH=src python -m se.experiments.subject_vm_denovo_context_joint_value_formation_sg19 arm-panel \
  --arm-dir "$ARM_DIR" --max-workers 4 \
  --seeds 1007181675 690780948 794516577 1486508829 1456999654 1356117140 799672069 1208317090
```

The arm panel is resumable. Re-run the exact same command until all 32 arm files exist. Then assemble each source without a per-source selection gate, and finally run `assemble-formal` with the frozen target. Worker count is execution metadata only.
