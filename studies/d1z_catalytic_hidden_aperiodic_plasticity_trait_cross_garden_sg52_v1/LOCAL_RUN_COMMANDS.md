```bash
OUT="$(se-workspace path result)/catalytic_hidden_aperiodic_plasticity_trait_cross_garden_sg52_development"
rm -rf "$OUT"
python studies/d1z_catalytic_hidden_aperiodic_plasticity_trait_cross_garden_sg52_v1/run_development_fresh_processes.py \
  --project . \
  --output-root "$OUT" \
  --max-workers 24
```

Run the full frozen 16-record panel from an empty output directory. Do not partial-resume evidence.
