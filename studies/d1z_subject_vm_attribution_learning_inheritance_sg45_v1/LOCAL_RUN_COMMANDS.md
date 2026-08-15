# SG-45 direct full development rerun

```bash
OUT="$(se-workspace path result)/subject_vm_attribution_learning_inheritance_sg45_development"
rm -rf "$OUT"

python studies/d1z_subject_vm_attribution_learning_inheritance_sg45_v1/run_development_fresh_processes.py \
  --project . \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` 仅为执行参数，可按本机调整。不要修改 seeds、48 episodes、24 probes、parent/child causal reversal、recoding或arms。直接整轮重跑，不需要resume cache。完成后上传整个 `$OUT`。
