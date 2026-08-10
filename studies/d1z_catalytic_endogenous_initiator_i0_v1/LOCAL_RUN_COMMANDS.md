# CAT-I0 local commands

CAT-I0 is a small independent-source owner qualification. `--max-workers` only
parallelizes the eight formal sources; each source keeps its frozen arm order.
The worker count is an execution setting and is not part of scientific target identity.

```bash
TARGET="protocols/targets/catalytic_endogenous_initiator_i0_v1.json"
OUT="$(se-workspace path result)/catalytic_endogenous_initiator_i0_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_endogenous_initiator_i0 \
  verify-target --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_endogenous_initiator_i0 \
  run --target "$TARGET" --output "$OUT" --max-workers 8
```
