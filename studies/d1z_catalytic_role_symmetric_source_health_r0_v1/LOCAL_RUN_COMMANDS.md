# CAT-R0 local commands

```bash
TARGET="protocols/targets/catalytic_role_symmetric_source_health_r0_v1.json"
OUT="$(se-workspace path result)/catalytic_role_symmetric_source_health_r0_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_role_symmetric_source_health_r0 \
  verify-target --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_role_symmetric_source_health_r0 \
  run --target "$TARGET" --output "$OUT" --max-workers 8
```

`--max-workers` parallelizes only the eight independent sources. It does not
enter scientific target identity or change within-source phase ordering.
