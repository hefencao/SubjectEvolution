# SG-52H local run

```bash
OUT="$(se-workspace path result)/catalytic_hidden_aperiodic_graph_owned_value_longrun_sg52_development"

python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_sg52_v1/run_development_resumable_processes.py \
  run \
  --project . \
  --output-root "$OUT" \
  --max-workers 2
```

The same command is the canonical resume command. Completed records are not rerun; interrupted records resume only from SHA-bound 128-cycle checkpoints.

Status only:

```bash
python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_sg52_v1/run_development_resumable_processes.py \
  status --project . --output-root "$OUT"
```

Canonical assembly refuses partial panels:

```bash
python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_sg52_v1/run_development_resumable_processes.py \
  assemble --project . --output-root "$OUT"
```

Create the lightweight upload bundle after 4/4 completes (raw runtime/checkpoints remain local):

```bash
python studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_sg52_v1/run_development_resumable_processes.py \
  pack-final --project . --output-root "$OUT"
```
