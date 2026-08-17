# PRED-AR0 local development commands

Current state: **DESIGN_ADMITTED_IMPLEMENTATION_PENDING / TARGET_PENDING**. Formal development seeds are not authorized until the preregistration source is committed, canonical `target.json` is generated and machine state is committed as `PREREGISTERED_NOT_RUN`.

After implementation/preregistration source exists, the required execution shape is:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/target.json \
  --output-root "$(python -m se.cmd.workspace path result)/pred_ar0_development" \
  --max-workers 4
```

Independent assessment must run from the raw output and frozen target only. Do not run formal seeds while the target is pending, and do not omit `--max-workers`.
