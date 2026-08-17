# PRED-AR0 local development commands

Current state: **REPLACEMENT_IMPLEMENTED_NOT_PREREGISTERED / TARGET_PENDING**. Formal development seeds `68801..68808` are not authorized until the preregistration source is committed, canonical `target.json` is generated, verified, and machine state is committed as `PREREGISTERED_NOT_RUN`.

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_prediction_relation_action_routing_par0 write-target \
  --project . \
  --output studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/target.json

PYTHONPATH=src python -m se.experiments.subject_vm_prediction_relation_action_routing_par0 verify-target \
  --project . \
  --target studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/target.json

PYTHONPATH=src python studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/target.json \
  --output-root "$(python -m se.cmd.workspace path result)/pred_ar0_development" \
  --max-workers 4

PYTHONPATH=src python studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/target.json \
  --input-root "$(python -m se.cmd.workspace path result)/pred_ar0_development" \
  --output "$(python -m se.cmd.workspace path result)/pred_ar0_development/independent_assessment.json"
```
