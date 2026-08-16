# SG-52D local development

```bash
OUT="$(se-workspace path result)/catalytic_hidden_aperiodic_plasticity_candidate_space_sg52_development"
rm -rf "$OUT"

python studies/d1z_catalytic_hidden_aperiodic_plasticity_candidate_space_sg52_v1/run_development_fresh_processes.py \
  --project . \
  --output-root "$OUT" \
  --max-workers 24
```

Execution metadata (`--max-workers`) does not change scientific identity.  The operator requires an empty output directory and runs all 16 frozen records as fresh processes; partial directories are not resumed as evidence.
