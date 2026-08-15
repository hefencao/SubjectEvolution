# SG-44 distributed attribution formal — direct full rerun

```bash
TARGET="protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json"
OUT="$(se-workspace path result)/subject_vm_original_attribution_distributed_boundary_sg44_formal"

rm -rf "$OUT"

PYTHONPATH=src python -m se.experiments.subject_vm_original_attribution_distributed_boundary_sg44 \
  verify-target --project . --target "$TARGET"

python studies/d1z_subject_vm_original_attribution_distributed_boundary_sg44_v1/run_formal_fresh_processes.py \
  --project . --target "$TARGET" --output-root "$OUT" --max-workers 24
```

`--max-workers` 仅影响执行吞吐。不要修改 seed、world、recoding、arm、48 training episodes、24 probe draws或 qualification semantic；直接整轮重跑，不需要 resume cache。
