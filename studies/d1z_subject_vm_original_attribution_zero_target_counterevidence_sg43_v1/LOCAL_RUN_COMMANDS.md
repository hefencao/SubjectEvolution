# SG-43 development — direct full rerun

```bash
OUT="$(se-workspace path result)/subject_vm_original_attribution_zero_target_counterevidence_sg43_development"

rm -rf "$OUT"

python studies/d1z_subject_vm_original_attribution_zero_target_counterevidence_sg43_v1/run_development_fresh_processes.py \
  --project . \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` 只是 execution metadata，可按本机 CPU 调整。不要修改 seeds、192 episodes、world、recoding、scheme 或 preregistered authorization condition。runner 明确要求空输出目录，不使用 resume cache；每条 Simulation runtime scratch 写到本机临时目录，正式 evidence 只保存 `records/*.json`、`development_report.json` 与 stderr 日志。

完成后上传整个 `$OUT`。
