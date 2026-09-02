# Local execution commands

These commands are **for the separate v2 execution unit after this repaired preregistration commit has been accepted on canonical `main`**. Do not run them while freezing the v2 target. V1 is retired-unexecuted and must never be invoked.

```bash
conda activate se
cd /home/unkloser/projects/SubjectEvolution

python studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/contract.py verify-target \
  --target studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/target.json

python studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/run_panel.py run-panel \
  --target studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_pairing_ancestry_fitness_v2 \
  --log-dir /home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_pairing_ancestry_fitness_v2-logs \
  --max-workers 16

python studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/independent_assessment.py \
  --target studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_pairing_ancestry_fitness_v2
```

Execution is single-use. If the result root exists, any source fails, or a `_partial_seed_*` remains, do not overwrite, resume, replace a seed, extend the exposure window, or rerun automatically. Stop and return to source-first review.
