# SG-52G user-local development

Run from the project root. The output root must be empty; partial resume is forbidden.

```bash
OUT="$(se-workspace path result)/catalytic_hidden_aperiodic_graph_owned_value_standing_sg52_development"
rm -rf "$OUT"
python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_standing_sg52_v1/run_development_fresh_processes.py \
  --project . \
  --output-root "$OUT" \
  --max-workers 24
```

Expected completion: `candidate_panel_audit.json`, 28 JSON files under `records/`, per-record stderr logs, runtimes, and `development_report.json`.

Upload the **whole output root**. Do not resume or fill missing records after inspecting partial signs.
