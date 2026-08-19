# ATTR-BM0 local root-cause audit

This is a post-hoc diagnostic over the already frozen LQ0 failures. It cannot rescore LQ0.

```bash
PYTHONPATH=src python studies/d1z_subject_vm_layered_attribution_action_mapping_abm0_v1/run_audit.py \
  --project . \
  --lq0-report studies/d1z_subject_vm_layered_attribution_qualification_alq0_v1/frozen/development_report.json \
  --output-root "$(se-workspace path result)/attr_bm0_action_mapping" \
  --max-workers 4
```
