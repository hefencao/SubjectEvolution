# ATTR-LQ1 local development run

The target must verify before execution. Fresh `73701..73708` are the only authorized development sources; `735xx/736xx` are excluded from qualification.

```bash
PYTHONPATH=src python - <<'PY'
from pathlib import Path
from se.experiments import subject_vm_layered_attribution_qualification_lq1 as exp
print(exp.verify_target(project=Path('.'), target=Path('studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/target.json')))
PY

PYTHONPATH=src python studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/target.json \
  --output-root "$(se-workspace path result)/attr_lq1_development" \
  --max-workers 4

PYTHONPATH=src python studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/target.json \
  --raw-root "$(se-workspace path result)/attr_lq1_development/raw" \
  --output "$(se-workspace path result)/attr_lq1_development/independent_assessment.json"
```

Do not alter seeds, gates, episodes, paired draws, or source identity after target freeze. `--max-workers` is execution metadata only.
