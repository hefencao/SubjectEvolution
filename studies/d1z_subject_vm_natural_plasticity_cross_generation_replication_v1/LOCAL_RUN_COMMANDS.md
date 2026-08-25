# Local run

The result root must remain outside the repository.  Build/verify the frozen
target first, then run the fresh-seed paired replication panel with an explicit
worker metadata value:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_natural_plasticity_cross_generation_replication_v1/run_panel.py \
  --target studies/d1z_subject_vm_natural_plasticity_cross_generation_replication_v1/target.json \
  --output-root <project-external-result-root> \
  --max-workers 1
```

The report is a descriptive fresh-subset replication audit and cannot be used
as learning, selection or catalytic qualification.
