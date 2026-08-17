# PRED-SV0 local commands

**Formal execution is not authorized until a canonical committed target exists and machine state is `PREREGISTERED_NOT_RUN`.**

Before target freeze, only non-formal smoke/regression runs such as seed `999` are allowed. The formal panel uses the frozen eight SG-57 sources one-to-one with fresh probe seeds `68901..68908` and must retain every frozen final-alive carrier in each source.

After target freeze:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/target.json \
  --output-root "$(python -m se.cmd.workspace path result)/pred_sv0" \
  --max-workers 4
```

Independent assessment is mandatory and assembler output alone is not qualification evidence:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/independent_assessment.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_selection_value_action_psv0_v1/target.json \
  --input-root "$(python -m se.cmd.workspace path result)/pred_sv0" \
  --output "$(python -m se.cmd.workspace path result)/pred_sv0/independent_assessment.json"
```
