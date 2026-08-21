# PRED-OA0 local commands

当前只允许重建 pre-freeze diagnostic；`74501..74508` 由 contract 拒绝，尚无 canonical target 或 development runner。

```bash
conda run --no-capture-output -n se python studies/d1z_subject_vm_objective_process_assessor_poa0_v1/run_diagnostic.py \
  --output /tmp/pred_oa0_diagnostic_report.json \
  --max-workers 4
```

在后续 target-freeze commit 前，不得添加或执行 fresh development 命令。
