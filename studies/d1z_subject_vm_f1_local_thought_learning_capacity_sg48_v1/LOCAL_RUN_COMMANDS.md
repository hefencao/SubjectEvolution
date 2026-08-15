# SG-48 development — direct full rerun

```bash
OUT="$(se-workspace path result)/subject_vm_f1_local_thought_learning_capacity_sg48_development"

rm -rf "$OUT"

python studies/d1z_subject_vm_f1_local_thought_learning_capacity_sg48_v1/run_development_fresh_processes.py \
  --project . \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` is execution-only and may be adjusted for the local machine. Do not change the two source/evaluation seed pairs, four F1-local variants/source, identity/zero-content modes, 128 common-garden cycles, population scale, experience density, ThoughtEvent contract, or mutation-free evaluation contract. The operator requires an empty output directory and performs a full 16-world rerun; it does not resume a partial evidence cache.
