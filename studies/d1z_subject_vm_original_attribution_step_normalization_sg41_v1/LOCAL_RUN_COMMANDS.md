# SG-41 formal — direct full rerun

```bash
TARGET="protocols/targets/subject_vm_original_attribution_step_normalization_sg41_v1.json"
OUT="$(se-workspace path result)/subject_vm_original_attribution_step_normalization_sg41_formal"

rm -rf "$OUT"

PYTHONPATH=src python -m se.experiments.subject_vm_original_attribution_step_normalization_sg41 \
  verify-target --project . --target "$TARGET"

PYTHONPATH=src python studies/d1z_subject_vm_original_attribution_step_normalization_sg41_v1/run_formal_fresh_processes.py \
  --project . --target "$TARGET" --output-root "$OUT" --max-workers 24
```

`--max-workers` 仅影响执行吞吐，可按本机CPU调整。不要修改 target、seed、192 episodes、physical world、recoding、arm或SG-38 frozen thresholds。直接整轮重跑，不依赖 resume cache。
