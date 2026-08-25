# Local run

The result root must remain outside the repository.  Build/verify the frozen
target first, then run the fresh-seed paired replication panel:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_natural_structural_inheritance_cut_replication_v1/run_panel.py \
  --target studies/d1z_subject_vm_natural_structural_inheritance_cut_replication_v1/target.json \
  --output-root <project-external-result-root> \
  --max-workers 1
```

The report is a descriptive fresh-subset replication audit and cannot be used
as fitness, selection or catalytic qualification.
