# Local run commands — frozen only after prereg commit

Do not run these commands in the preregistration unit.

```bash
conda activate se
python studies/heredity_joint_reproduction_three_arm_structural_composition_v1/run_panel.py run-panel \
  --target studies/heredity_joint_reproduction_three_arm_structural_composition_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_three_arm_structural_composition_v1 \
  --log-dir /home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_three_arm_structural_composition_v1-logs \
  --max-workers 16

python studies/heredity_joint_reproduction_three_arm_structural_composition_v1/independent_assessment.py \
  --target studies/heredity_joint_reproduction_three_arm_structural_composition_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_three_arm_structural_composition_v1
```

The assessor is allowed only after all 32 raw source records and `execution.json` exist with no partial source.
