# Frozen local commands

After the preregistration commit, formal execution is a separate governed unit. Both result root and log dir must be absent.

```bash
python studies/d1z_subject_vm_selection_capability_qualified_leverage_v1/run_panel.py \
  --target studies/d1z_subject_vm_selection_capability_qualified_leverage_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_selection_capability_qualified_leverage_v1 \
  --log-dir /tmp/subjectevolution_v0346_execution \
  --max-workers 16
```

Only after 32 final arms / 0 partial:

```bash
python studies/d1z_subject_vm_selection_capability_qualified_leverage_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_selection_capability_qualified_leverage_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_selection_capability_qualified_leverage_v1
```
