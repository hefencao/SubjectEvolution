# Local run commands

Preregistration commit: **do not run**.

Future execution command (separate governed unit):

```bash
python studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v1/run_panel.py \
  --target studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_first_write_learning_fitness_branch_v1 \
  --log-dir /tmp/subjectevolution_v0318_execution \
  --max-workers 16
```

After a mechanical completeness gate only:

```bash
python studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_first_write_learning_fitness_branch_v1
```
