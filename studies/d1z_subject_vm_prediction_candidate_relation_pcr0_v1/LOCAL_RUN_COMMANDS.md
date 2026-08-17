# PRED-CR0 local run commands

PRED-CR0 is currently design-admitted only. Formal development must not run until a committed target is generated and verified.

When preregistration is frozen, the canonical runner will require an explicit worker bound, for example:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_prediction_candidate_relation_pcr0 formal \
  --target studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/target.json \
  --output-root "$(PYTHONPATH=src python -m se.cmd.workspace path result)/pred_cr0" \
  --max-workers 4
```

Do not treat this placeholder command as authorization to run before `target.json` is committed and machine state is `PREREGISTERED_NOT_RUN`.
