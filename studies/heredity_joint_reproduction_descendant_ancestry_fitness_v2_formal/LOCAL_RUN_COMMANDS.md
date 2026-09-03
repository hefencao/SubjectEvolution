# Local run commands

Only after this preregistration is committed and ff-only checkpointed to canonical `main`:

```bash
conda activate se
python studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2_formal/run_panel.py run-panel \
  --target studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2_formal/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_descendant_ancestry_fitness_v2 \
  --log-dir /tmp/heredity_joint_reproduction_descendant_ancestry_fitness_v2_logs \
  --max-workers 16
```

The panel is single-use. On any child failure or `_partial_seed_*`, inspect existing artifacts and do not invoke `run-panel` again. The independent assessor is legal only after 32/32 final sources, zero partials, and a valid `execution.json`.
