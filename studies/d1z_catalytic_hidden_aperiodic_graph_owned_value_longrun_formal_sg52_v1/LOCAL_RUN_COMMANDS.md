# SG-52I formal local run

```bash
OUT="$(se-workspace path result)/catalytic_hidden_aperiodic_graph_owned_value_longrun_sg52_formal"

python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52_v1/run_formal_resumable_processes.py \
  run \
  --project . \
  --output-root "$OUT" \
  --max-workers 2
```

The same command is the canonical resume command. Completed records are skipped; interrupted records resume only from SHA-bound 128-cycle checkpoints. `--max-workers` is execution metadata only and may be adjusted for local GPU/CPU capacity.

Status:

```bash
python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52_v1/run_formal_resumable_processes.py \
  status --project . --output-root "$OUT"
```

Assembly refuses partial evidence:

```bash
python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52_v1/run_formal_resumable_processes.py \
  assemble --project . --output-root "$OUT"
```

After 16/16 records complete, create the lightweight final bundle:

```bash
python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52_v1/run_formal_resumable_processes.py \
  pack-final --project . --output-root "$OUT"
```

Upload the generated `_final.zip`; raw runtime/checkpoints remain local.
