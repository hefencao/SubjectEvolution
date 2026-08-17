# PRED-CR0 local development commands

Do **not** run development seeds until `target.json` exists, verifies against the committed preregistration source tree, and its canonical SHA is recorded in machine state.

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_prediction_candidate_relation_pcr0 write-target \
  --project . \
  --output studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/target.json

PYTHONPATH=src python -m se.experiments.subject_vm_prediction_candidate_relation_pcr0 verify-target \
  --project . \
  --target studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/target.json
```

After preregistration is committed:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/target.json \
  --output "$(PYTHONPATH=src python -m se.cmd.workspace path result)/pred_cr0_development" \
  --max-workers 4

PYTHONPATH=src python studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_prediction_candidate_relation_pcr0_v1/target.json \
  --input-root "$(PYTHONPATH=src python -m se.cmd.workspace path result)/pred_cr0_development/raw" \
  --output "$(PYTHONPATH=src python -m se.cmd.workspace path result)/pred_cr0_development/independent_assessment.json"
```
