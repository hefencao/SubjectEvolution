# BIND-G0 local run commands

This runbook is present at design admission so worker requirements cannot be lost. Do not run a formal/development panel before `target.json` is frozen and the registry contains its exact identity.

After preregistration, the canonical development command will retain an explicit worker flag:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_prediction_bind_g0_action_effect_transfer \
  --target studies/d1z_subject_vm_prediction_bind_g0_action_effect_transfer_v1/target.json \
  --output "$(se-workspace path result)/bind_g0_action_effect_transfer_development" \
  --max-workers 4
```

Until `target.json` exists, only focused mechanism tests and governance checks are authorized.
