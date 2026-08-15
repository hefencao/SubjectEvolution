# SG-42 development — direct full rerun

```bash
OUT="$(se-workspace path result)/subject_vm_original_attribution_stochastic_exponent_sg42_development"

rm -rf "$OUT"

python studies/d1z_subject_vm_original_attribution_stochastic_exponent_sg42_v1/run_development_fresh_processes.py \
  --project . \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` 仅影响执行吞吐，可按本机调整。科学合同固定为2 seeds × 2 physical worlds × 2 custody recodings × 4 step schemes = 32 records，每条192 training episodes。不要改单条episode数、scheme、seed或SG-38物理/学习参数；直接整轮重跑，不使用resume cache。

完成后上传整个 `$OUT`，至少包含 `records/` 与 `development_report.json`。
