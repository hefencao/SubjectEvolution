# KNOW-CONTROL-01 local development

This component panel is small and does not require parallel workers.

```bash
TARGET="studies/d1z_knowledge_propagation_control_kc01_v1/target.json"
OUT="$(se-workspace path result)/knowledge_propagation_control_kc01_development"
rm -rf "$OUT"

PYTHONPATH=src python studies/d1z_knowledge_propagation_control_kc01_v1/run_development.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT"
```

Partial output is execution state only. Do not reinterpret or alter the frozen target after observing a record.
