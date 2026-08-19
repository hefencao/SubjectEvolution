# ATTR-LI0 local development run

Formal execution is not authorized until canonical target freeze. Diagnostic `731xx` is excluded.

```bash
PYTHONPATH=src python studies/d1z_subject_vm_layered_attribution_identifiability_ali0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_layered_attribution_identifiability_ali0_v1/target.json \
  --output-root "$(se-workspace path result)/attr_li0_development" \
  --max-workers 4 \
  --overwrite

PYTHONPATH=src python studies/d1z_subject_vm_layered_attribution_identifiability_ali0_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_layered_attribution_identifiability_ali0_v1/target.json \
  --raw-root "$(se-workspace path result)/attr_li0_development/raw" \
  --output "$(se-workspace path result)/attr_li0_development/independent_assessment.json"
```

`run_development.py` uses bounded concurrent **subprocess-per-record** execution. Each robbery record receives a fresh Python process; Simulation/clone state is never reused between records.
