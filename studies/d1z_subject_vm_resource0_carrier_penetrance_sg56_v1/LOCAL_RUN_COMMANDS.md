# SG-56 local run

```bash
OUT="$(se-workspace path result)/resource0_carrier_penetrance_sg56_development"

python studies/d1z_subject_vm_resource0_carrier_penetrance_sg56_v1/run_development_resumable_processes.py \
  run \
  --project . \
  --output-root "$OUT" \
  --max-workers 4
```

Completed seed×arm records are retained and skipped on rerun. An interrupted in-progress record is rerun from its start; partial output is execution state only and is not scientific evidence.

After all 8/8 records are complete:

```bash
python studies/d1z_subject_vm_resource0_carrier_penetrance_sg56_v1/run_development_resumable_processes.py \
  pack-final \
  --project . \
  --output-root "$OUT"
```

Upload the generated `_final.zip`.
