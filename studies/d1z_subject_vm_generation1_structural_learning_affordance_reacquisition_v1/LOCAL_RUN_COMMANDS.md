# Local commands

Preregistration/static checks (no `Simulation` execution):

```bash
pytest -q studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/test_contract.py
```

Formal execution is legal only from the clean target-freeze commit and in a separate governed unit. Both the external result root and log directory must be absent before launch:

```bash
python studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/run_panel.py \
  --target studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_generation1_structural_learning_affordance_reacquisition_v1 \
  --log-dir /tmp/subjectevolution_v0343_execution \
  --max-workers 16
```

Only after the runner reports 16 final runs / 16 raw reports / 16 run manifests / 0 partials may the independent assessor be called exactly once:

```bash
python studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_generation1_structural_learning_affordance_reacquisition_v1
```

Do not resume, rerun, add worlds, replace structure donors, extend `T=256`, or call the assessor a second time.
