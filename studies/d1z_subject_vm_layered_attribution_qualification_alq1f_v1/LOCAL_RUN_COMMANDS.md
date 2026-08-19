# ATTR-LQ1F local formal confirmation

Fresh `73801..73808` are the only authorized formal sources. Verify the frozen target first; do not change gates, seeds, episodes, paired draws, or source identity after freeze.

```bash
PYTHONPATH=src python - <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, 'studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1')
from contract import verify_target
print(verify_target(project=Path('.'), target=Path('studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/target.json')))
PY

PYTHONPATH=src python studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/run_formal.py \
  --project . \
  --target studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/target.json \
  --output-root "$(se-workspace path result)/attr_lq1f_formal" \
  --max-workers 4

PYTHONPATH=src python studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/target.json \
  --raw-root "$(se-workspace path result)/attr_lq1f_formal/raw" \
  --output "$(se-workspace path result)/attr_lq1f_formal/independent_assessment.json"
```

`--max-workers` is execution metadata only. The runner rejects any non-empty `--output-root`: partial resume, per-record reuse and overwrite are forbidden. If a formal run is invalid or interrupted, preserve that artifact and rerun the entire frozen panel to a different fresh result root.
