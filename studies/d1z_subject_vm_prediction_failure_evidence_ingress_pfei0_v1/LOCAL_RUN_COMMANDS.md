# PRED-FEI0 local run commands

PRED-FEI0 formal execution is **not authorized yet**. This runbook is registered now only so governance can audit the intended parallel entry point; do not execute 712xx until the canonical target has been frozen.

After preregistration/target freeze, use only the study runner with an explicit worker count:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_failure_evidence_ingress_pfei0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_failure_evidence_ingress_pfei0_v1/target.json \
  --output-root "$(se-workspace path result)/pred_fei0_development" \
  --max-workers 4
```

Independent assessment will use `independent_assessment.py` against the frozen raw directory. Until those scripts and target are committed/frozen, this file is navigation only and no development result is valid.
