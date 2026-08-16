# SG-49 formal — direct full rerun

```bash
TARGET="protocols/targets/subject_vm_f1_local_capacity_lineage_sorting_sg49_v1.json"
OUT="$(se-workspace path result)/subject_vm_f1_local_capacity_lineage_sorting_sg49_formal"

rm -rf "$OUT"

PYTHONPATH=src python -m se.experiments.subject_vm_f1_local_capacity_lineage_sorting_formal_sg49 \
  verify-target \
  --project . \
  --target "$TARGET"

python studies/d1z_subject_vm_f1_local_capacity_lineage_sorting_sg49_v1/run_formal_fresh_processes.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` is execution-only and may be adjusted to the host.  Do not change any formal source/trait/ecology seed, the four-variant panel, 128-cycle trait/ecology horizons, exact 16/variant founder balance, Thought modes, mutation freeze, or the 6/8 + positive-median directional rule.  The operator requires an empty output root and does not treat partial records as evidence.
