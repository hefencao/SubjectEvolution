# ATTR-CI0 local run

Formal execution is unauthorized until the canonical target is frozen.

```bash
PYTHONPATH=src python studies/d1z_subject_vm_layered_control_identifiability_aci0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_layered_control_identifiability_aci0_v1/target.json \
  --output-root "$(se-workspace path result)/attr_ci0_development" \
  --max-workers 4 \
  --overwrite
```
