# PRED-SV0 local commands

**Formal execution is not authorized until a canonical committed target exists and machine state is `PREREGISTERED_NOT_RUN`.**

The eventual parallel development entry must include `--max-workers` and write to the configured external result root. Do not run any formal seed before target freeze.

Expected shape after preregistration:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/target.json \
  --output-root "$(python -m se.cmd.workspace path result)/pred_sv0" \
  --max-workers 4
```

Assessment remains offline and must consume frozen raw records; assembler output alone is not qualification evidence.
