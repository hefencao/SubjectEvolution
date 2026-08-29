# Local run commands

Preregistration commit: **do not run**.

Future governed execution only:

```bash
python studies/d1z_subject_vm_randomized_replicated_selection_acf_v1/run_panel.py \
  --target studies/d1z_subject_vm_randomized_replicated_selection_acf_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_randomized_replicated_selection_acf_v1 \
  --log-dir /tmp/subjectevolution_randomized_selection_acf_execution \
  --max-workers 16

python studies/d1z_subject_vm_randomized_replicated_selection_acf_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_randomized_replicated_selection_acf_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_randomized_replicated_selection_acf_v1
```

`--max-workers 0` means auto bounded by 16/job count; workers are execution metadata only.
