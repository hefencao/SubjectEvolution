# Local run commands

After canonical preregistration checkpoint only:

```bash
conda activate se
python studies/heredity_joint_reproduction_descendant_ancestry_fitness_v1/run_panel.py run-panel \
  --target studies/heredity_joint_reproduction_descendant_ancestry_fitness_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_descendant_ancestry_fitness_v1 \
  --log-dir /tmp/heredity_joint_reproduction_descendant_ancestry_fitness_v1_logs \
  --max-workers 16
```

The formal panel is single-use. On any failure/partial state, inspect existing artifacts; do not invoke `run-panel` again automatically. Scientific assessment is a separate raw-only command after mechanical 32/32 completion.
