# ATTR-LQ0 local run

Formal execution is unauthorized before canonical target freeze. After freeze:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_layered_attribution_qualification_alq0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_layered_attribution_qualification_alq0_v1/target.json \
  --output-root "$(se-workspace path result)/attr_lq0_development" \
  --max-workers 4
```

Independent raw-only assessment:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_layered_attribution_qualification_alq0_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_layered_attribution_qualification_alq0_v1/target.json \
  --raw-root "$(se-workspace path result)/attr_lq0_development/raw" \
  --output "$(se-workspace path result)/attr_lq0_development/independent_assessment.json"
```
