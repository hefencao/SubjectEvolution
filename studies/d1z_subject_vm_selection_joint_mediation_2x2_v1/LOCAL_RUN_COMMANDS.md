# Local run commands

After the preregistration commit only, from repository root with conda env `se`:

```bash
python studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/run_panel.py \
  --target studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_selection_joint_mediation_2x2_v1 \
  --log-dir /tmp/subjectevolution_v0313_selection_joint_mediation_execution/children \
  --max-workers 16
```

Only after 64/64 raw arms, zero partials and mechanical integrity checks:

```bash
python studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_selection_joint_mediation_2x2_v1
```

`--max-workers 0` means auto bounded by 16 and job count; `16` is the explicit cap. Worker count is not scientific identity. No partial resume/rerun.
