# Local run

The result root must remain outside the repository.  Verify the frozen target
first, then run the paired development panel:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_leverage_v1/run_panel.py \
  --target studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_leverage_v1/target.json \
  --output-root <project-external-result-root> \
  --max-workers 1
```

The report is a bounded structural-inheritance audit and cannot be used as
fitness, lifecycle-selection or catalytic-screening qualification.
