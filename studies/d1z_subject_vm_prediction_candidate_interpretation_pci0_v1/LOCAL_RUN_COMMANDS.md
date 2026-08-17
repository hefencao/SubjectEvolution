# PRED-CI0 local run commands

The formal development runner is not admitted until implementation + preregistration source freeze. When present, use the required worker flag:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/run_development.py \
  --target studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/target.json \
  --output-root "$(python -m se.cmd.workspace path result)/pred_ci0_development" \
  --max-workers 4
```

Do not run development seeds before the target identity is frozen.
