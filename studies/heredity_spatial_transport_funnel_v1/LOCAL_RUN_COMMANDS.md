# LOCAL RUN COMMANDS

For the **future execution unit only**, after this preregistration commit is canonical main. Do not run during preregistration.

```bash
source /home/unkloser/anaconda3/etc/profile.d/conda.sh
conda activate se
python studies/heredity_spatial_transport_funnel_v1/run_audit.py run-panel \
  --target studies/heredity_spatial_transport_funnel_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_spatial_transport_funnel_v1 \
  --log-dir /tmp/subjectevolution-heredity-spatial-transport-funnel-v1-logs \
  --max-workers 16
python studies/heredity_spatial_transport_funnel_v1/independent_assessment.py \
  --target studies/heredity_spatial_transport_funnel_v1/target.json
```

`--max-workers 0` is also allowed and resolves to at most 16 local workers. The result root is single-use; do not resume, rerun, overwrite, extend or replace a source after failure.
