# PRED-IT0 local run commands

Formal execution is forbidden until canonical `target.json` is frozen and verified.

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_intermediate_thought_event_pit0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_intermediate_thought_event_pit0_v1/target.json \
  --output-root "$(se-workspace path result)/pred_it0_development" \
  --max-workers 4 \
  --overwrite
```
