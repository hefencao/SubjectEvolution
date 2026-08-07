# COMM-C5R 本地独立复制命令

```bash
TARGET="protocols/targets/subject_vm_communication_ecological_c5_replication_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_communication_ecological_c5_replication_v1/final"
mkdir -p "$RESULT_ROOT"
```

先验证 target：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 verify-target \
  --target "$TARGET"
```

可选短烟雾：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 smoke \
  --target "$TARGET" \
  --output "$RESULT_ROOT/smoke" \
  --overwrite
```

正式面板较大，按本地资源执行：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 prepare-sources \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  --max-workers 6

PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 run-all \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  --max-workers 8 \
  --resume
```

检查完整性；必须 `complete=72`、`invalid=[]`、`missing=[]`：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 status \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  | tee "$RESULT_ROOT/status.json"
```

组装与 assessment：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 assemble \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  --output "$RESULT_ROOT/study_report.json"

PYTHONPATH=src python -m se.analysis.subject_vm_communication_ecological_c5 \
  --study-report "$RESULT_ROOT/study_report.json" \
  --target "$TARGET" \
  --output "$RESULT_ROOT/assessment.json" \
  --summary-output "$RESULT_ROOT/summary.md"
```

完成后只需上传 `status.json`、`study_report.json`、`summary.md`、`assessment.json` 即可正式重放；若需要完整原始审计再额外打包 source/branch shard 与 checkpoints。

最终打包：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 pack-final \
  --target "$TARGET" \
  --result-root "$RESULT_ROOT" \
  --output "$RESULT_ROOT/../d1z_subject_vm_communication_ecological_c5_replication_v1_final.zip"
```

该 zip 固定包含四份 final 文件与 `RESULT_BUNDLE_MANIFEST.json`；通常只需上传此 zip。
