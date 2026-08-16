# SG-55 source-level formal local run

SG-55 is a frozen formal panel. Partial output is resumable execution state only and must not be interpreted scientifically.

```bash
OUT="$(se-workspace path result)/sg14_evolved_value_physical_attribution_integration_sg55_formal"

python studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1/run_formal_resumable_processes.py \
  run \
  --project . \
  --output-root "$OUT" \
  --selection-max-workers 4 \
  --physical-max-workers 24
```

Rerun the same command after interruption. Completed target-SHA-bound records are skipped.

After 8/8 selection + 1088/1088 physical records are complete:

```bash
python studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1/run_formal_resumable_processes.py \
  pack-final \
  --project . \
  --output-root "$OUT"
```

Upload the generated `_final.zip` only. Do not manually filter donor records or modify `target.json`.
