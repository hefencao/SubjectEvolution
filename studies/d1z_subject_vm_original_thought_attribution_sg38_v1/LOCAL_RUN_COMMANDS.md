# SG-38 formal — direct full rerun

```bash
TARGET="protocols/targets/subject_vm_original_thought_attribution_sg38_v1.json"
OUT="$(se-workspace path result)/subject_vm_original_thought_attribution_sg38_formal"

rm -rf "$OUT"

PYTHONPATH=src python -m se.experiments.subject_vm_original_thought_attribution_sg38 \
  verify-target \
  --project . \
  --target "$TARGET"

python studies/d1z_subject_vm_original_thought_attribution_sg38_v1/run_formal_fresh_processes.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` 仅是 execution metadata，可按本机 CPU 调整。不要修改 target、seed、world、recoding、arm、48 training episodes、24 probe draws或 qualification thresholds。直接整轮重跑，不需要 resume cache。

完成后上传整个 `$OUT`（至少 `records/`、`execution.json`、`formal_report.json`、`formal_assessment.json`）。
