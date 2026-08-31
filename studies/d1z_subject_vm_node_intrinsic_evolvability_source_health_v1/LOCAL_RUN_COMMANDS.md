# Local run commands

All commands assume repository root and conda environment `se`.

Verify frozen target:

```bash
python studies/d1z_subject_vm_node_intrinsic_evolvability_source_health_v1/run_probe.py verify-target \
  --target studies/d1z_subject_vm_node_intrinsic_evolvability_source_health_v1/target.json
```

Formal source-health execution is single-use and only legal after the preregistration commit is clean:

```bash
python studies/d1z_subject_vm_node_intrinsic_evolvability_source_health_v1/run_probe.py run \
  --target studies/d1z_subject_vm_node_intrinsic_evolvability_source_health_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_node_intrinsic_evolvability_source_health_v1
```

Do not use this study to run Selection or create V7.
