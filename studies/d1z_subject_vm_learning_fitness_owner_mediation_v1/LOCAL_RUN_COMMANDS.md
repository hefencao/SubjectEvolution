# Local run commands

Preregistration commit: do not run simulation.

Future execution only after a separate governed execution round:

```bash
python studies/d1z_subject_vm_learning_fitness_owner_mediation_v1/run_panel.py \
  --target studies/d1z_subject_vm_learning_fitness_owner_mediation_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_learning_fitness_owner_mediation_v1 \
  --log-dir /tmp/subjectevolution_v0315_execution \
  --max-workers 16
```

After the runner reports complete and a mechanical pre-assessment gate passes, call `independent_assessment.py` exactly once.
