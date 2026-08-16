# SG-53 local development run

```bash
OUT="$(se-workspace path result)/evolved_value_physical_attribution_integration_sg53_development"

python studies/d1z_evolved_value_physical_attribution_integration_sg53_v1/run_development_resumable_processes.py \
  run \
  --project . \
  --output-root "$OUT" \
  --selection-max-workers 2 \
  --physical-max-workers 24
```

The selection stage saves SHA-bound full checkpoints every 128 cycles. If interrupted, rerun the identical command. Completed selection/physical records are skipped. Partial output is execution state only and must not be interpreted scientifically.

After all 4 selection + 96 physical records complete:

```bash
python studies/d1z_evolved_value_physical_attribution_integration_sg53_v1/run_development_resumable_processes.py \
  pack-final \
  --project . \
  --output-root "$OUT"
```

Upload the generated `_final.zip`; runtime/checkpoint directories are intentionally excluded.
