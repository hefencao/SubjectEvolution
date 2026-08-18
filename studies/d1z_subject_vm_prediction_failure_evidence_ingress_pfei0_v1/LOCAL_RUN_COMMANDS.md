# PRED-FEI0 local run commands

Diagnostic family `711xx` is **diagnostic-only** and must never be promoted to formal evidence. Formal development uses fresh `71201..71204` and is authorized only after the canonical target has been committed/frozen.

After target freeze, run:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_failure_evidence_ingress_pfei0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_prediction_failure_evidence_ingress_pfei0_v1/target.json \
  --output-root "$(se-workspace path result)/pred_fei0_development" \
  --max-workers 4
```

Then independently assess only the frozen raw records:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_failure_evidence_ingress_pfei0_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_prediction_failure_evidence_ingress_pfei0_v1/target.json \
  --raw-root "$(se-workspace path result)/pred_fei0_development/raw" \
  --output "$(se-workspace path result)/pred_fei0_development/independent_assessment.json"
```

Do not change query/read coordinates, feedback gate, support/stop gates or segment semantics after target freeze.
