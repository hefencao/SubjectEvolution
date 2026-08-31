# Local run commands

All commands assume repository root and conda environment `se`.

Preregistration-only target verification:

```bash
python studies/d1z_subject_vm_node_intrinsic_plasticity_selection_alignment_v1/run_probe.py verify-target \
  --target studies/d1z_subject_vm_node_intrinsic_plasticity_selection_alignment_v1/target.json
```

The variant bank is already frozen by preregistration. Do **not** regenerate it after target freeze.

Formal execution is single-use and legal only after the preregistration commit is clean. Run all eight shared-world records with the project-standard worker request:

```bash
python studies/d1z_subject_vm_node_intrinsic_plasticity_selection_alignment_v1/run_probe.py run-all \
  --target studies/d1z_subject_vm_node_intrinsic_plasticity_selection_alignment_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_node_intrinsic_plasticity_selection_alignment_v1 \
  --max-workers 16
```

Only after all eight records complete mechanically may the raw-only assessor be invoked exactly once:

```bash
python studies/d1z_subject_vm_node_intrinsic_plasticity_selection_alignment_v1/assess.py \
  --target studies/d1z_subject_vm_node_intrinsic_plasticity_selection_alignment_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_node_intrinsic_plasticity_selection_alignment_v1
```

Never rerun a completed record or reassess a completed result root. A qualified assessment does not authorize Selection V7.
