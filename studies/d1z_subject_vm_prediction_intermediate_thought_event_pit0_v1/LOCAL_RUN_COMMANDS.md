# PRED-IT0 local run commands

Formal execution is forbidden until a new canonical `target.json` is frozen and verified. Historical `722xx` evidence is superseded by the post-freeze observer-compatibility correction; `721xx` and `723xx` are diagnostic-only. Fresh formal seeds are `72401..72404`.

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_intermediate_thought_event_pit0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_intermediate_thought_event_pit0_v1/target.json \
  --output-root "$(se-workspace path result)/pred_it0_development" \
  --max-workers 4 \
  --overwrite
```
