# SG-52F local development

Run only from an empty output root. Partial records are not resumable evidence.

```bash
OUT="$(se-workspace path result)/catalytic_hidden_aperiodic_graph_owned_value_locus_sg52_development"
rm -rf "$OUT"
python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_locus_sg52_v1/run_development_fresh_processes.py \
  --project . \
  --output-root "$OUT" \
  --max-workers 4
```

Upload the whole output root after all 4/4 records and `development_report.json` exist.
