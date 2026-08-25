# Local run

The result root must remain outside the repository.  Build/verify the frozen
target first, then run the fresh-seed paired replication panel:

```bash
PYTHONPATH=src python studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_replication_v1/run_panel.py \
  --target studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_replication_v1/target.json \
  --output-root <project-external-result-root> \
  --overwrite
```

The report is a descriptive fresh-subset replication audit and cannot be used
as E6 learning, lifetime learning, selection or catalytic qualification.
