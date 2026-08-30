# Frozen local commands

Formal execution is a separate governed unit after the preregistration commit. The result root and runner log directory must both be absent; controller stdout/stderr should be redirected outside the runner log directory.

```bash
python studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v1/run_panel.py \
  --target studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_write_colocalization_v1 \
  --log-dir /tmp/subjectevolution_v0352_execution \
  --max-workers 16
```

Only after the runner exits successfully and mechanical completeness is exactly 32 final arms / 0 partial / 32 observation reports / 32 arm manifests, invoke the assessor exactly once:

```bash
python studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_selection_write_colocalization_v1
```

No partial resume, arm rerun, rescue seed, horizon extension, pair replacement or second assessment.
