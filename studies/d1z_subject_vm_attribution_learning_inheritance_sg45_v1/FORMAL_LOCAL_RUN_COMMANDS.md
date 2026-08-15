# SG-45 formal — direct full rerun

```bash
TARGET="protocols/targets/subject_vm_attribution_learning_inheritance_sg45_v1.json"
OUT="$(se-workspace path result)/subject_vm_attribution_learning_inheritance_sg45_formal"

rm -rf "$OUT"

PYTHONPATH=src python -m se.experiments.subject_vm_attribution_learning_inheritance_formal_sg45 \
  verify-target \
  --project . \
  --target "$TARGET"

python studies/d1z_subject_vm_attribution_learning_inheritance_sg45_v1/run_formal_fresh_processes.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` 只影响执行吞吐，可按本机CPU调整。不要修改 target、seed、48+48 training episodes、24 probes、world reversal、recoding、arms或 qualification floors。直接整轮64 records，不需要 resume cache。
