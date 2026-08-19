# ATTR-IE0 local run commands

Status before target freeze: **not authorized**. Do not run `726xx` until the canonical target and target-freeze commit exist.

After target freeze:

```bash
TARGET=studies/d1z_subject_vm_internal_cognitive_eligibility_attr_ie0_v1/target.json
OUT="$(se-workspace path result)/attr_ie0_development"

PYTHONPATH=src python studies/d1z_subject_vm_internal_cognitive_eligibility_attr_ie0_v1/run_development.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 4 \
  --overwrite

PYTHONPATH=src python studies/d1z_subject_vm_internal_cognitive_eligibility_attr_ie0_v1/independent_assessment.py \
  --target "$TARGET" \
  --raw-root "$OUT/raw" \
  --output "$OUT/independent_assessment.json"
```

`725xx` is diagnostic-only. Fresh formal development is restricted to `72601..72604` after target freeze.
