# Local run commands

Preregistration commit: **do not run**.

Future governed execution only:

```bash
python studies/d1z_subject_vm_shared_world_selection_qualification_v1/run_panel.py \
  --target studies/d1z_subject_vm_shared_world_selection_qualification_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_shared_world_selection_qualification_v1 \
  --log-dir /tmp/subjectevolution_selection_execution \
  --max-workers 16

python studies/d1z_subject_vm_shared_world_selection_qualification_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_shared_world_selection_qualification_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_shared_world_selection_qualification_v1
```

`--max-workers 0` means auto, bounded by 16 and job count. Worker count is operational metadata only.
