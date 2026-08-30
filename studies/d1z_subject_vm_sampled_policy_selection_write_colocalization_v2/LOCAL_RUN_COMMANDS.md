# Frozen local commands

After the v0.354 preregistration commit, formal execution is a separate governed unit. Result root and runner log dir must both be absent.

```bash
python studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/run_panel.py \
  --target studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_write_colocalization_v2 \
  --log-dir /tmp/subjectevolution_v0355_execution \
  --max-workers 16
```

Only after 32 final arms / 0 partial:

```bash
python studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/independent_assessment.py \
  --target studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_write_colocalization_v2
```
