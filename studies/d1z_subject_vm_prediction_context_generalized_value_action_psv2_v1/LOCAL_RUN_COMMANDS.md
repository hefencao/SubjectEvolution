# PRED-SV2 local commands

**Formal execution is not authorized until a canonical committed target exists and machine state is `PREREGISTERED_NOT_RUN`.**

Formal 691xx seeds are forbidden during DESIGN / IMPLEMENTED / TARGET_PENDING stages.

After preregistration, the parallel development entry must include `--max-workers` and write to the external result root:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_context_generalized_value_action_psv2_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_context_generalized_value_action_psv2_v1/target.json \
  --output-root "$(python -m se.cmd.workspace path result)/pred_sv2" \
  --max-workers 4
```

Independent assessment must consume the frozen target and raw records. Assembler output alone is not qualification evidence.
