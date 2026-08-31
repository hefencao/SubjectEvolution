# Local formal execution commands

Formal execution is a separate governed unit after the preregistration commit. Both result root and log directory must be absent. Use the repository conda environment and `--max-workers 16`. Launch the controller with the already-governed outer full-FD detach pattern so UI/session lifetime is not scientific identity.

```bash
python studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v3/run_panel.py \
  --target studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v3/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_write_colocalization_v3 \
  --log-dir /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_write_colocalization_v3_logs \
  --max-workers 16
```

Only after the 32-arm mechanical completeness gate may the independent raw-only assessor run once:

```bash
python studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v3/independent_assessment.py \
  --target studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v3/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_write_colocalization_v3
```
