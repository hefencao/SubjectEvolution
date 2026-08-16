# SG-54 local development run

The scientific target is already frozen. Completed records are target-SHA bound and skipped when the same command is rerun. Partial output is execution state only and must not be interpreted scientifically.

```bash
OUT="$(se-workspace path result)/sg14_evolved_value_physical_attribution_integration_sg54_development"

python studies/d1z_sg14_evolved_value_physical_attribution_integration_sg54_v1/run_development_resumable_processes.py \
  run \
  --project . \
  --output-root "$OUT" \
  --selection-max-workers 2 \
  --physical-max-workers 24
```

After 2/2 selection and 272/272 physical records complete:

```bash
python studies/d1z_sg14_evolved_value_physical_attribution_integration_sg54_v1/run_development_resumable_processes.py \
  pack-final \
  --project . \
  --output-root "$OUT"
```

Upload the generated `_final.zip`. Do not filter zero-gate donors or rerun only favorable donors.
