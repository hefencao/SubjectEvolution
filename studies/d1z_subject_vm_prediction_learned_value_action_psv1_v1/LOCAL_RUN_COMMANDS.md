# PRED-SV1 local commands

**Formal execution is not authorized until a canonical committed target exists and machine state is `PREREGISTERED_NOT_RUN`.**

The parallel development entry must include `--max-workers` and write to the configured external result root. Do not run any formal 690xx seed before target freeze.

Expected shape after preregistration:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_learned_value_action_psv1_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_learned_value_action_psv1_v1/target.json \
  --output-root "$(python -m se.cmd.workspace path result)/pred_sv1" \
  --max-workers 4
```

Independent assessment must consume the frozen raw records and target. Assembler output alone is not qualification evidence.
