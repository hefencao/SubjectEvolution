# Frozen future execution commands

Do not execute until the preregistration commit is canonical `main`, target/source identity verifies exactly, worktree is clean, and the formal result root is absent.

```bash
conda activate se
python studies/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1/run_audit.py run-panel \
  --target studies/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1 \
  --log-dir /tmp/subjectevolution-heredity-local-reproduction-acceptance-cooccurrence-funnel-v1-logs \
  --max-workers 16
python studies/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1/independent_assessment.py \
  --target studies/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1
```

The panel command is single-use. Never auto-rerun after interruption/failure; inspect existing artifacts first.
