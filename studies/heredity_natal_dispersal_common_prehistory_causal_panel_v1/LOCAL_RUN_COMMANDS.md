# Local run commands — frozen after preregistration

These commands are documentation only during preregistration. Do not execute the panel in the prereg commit.

```bash
source "$HOME/anaconda3/etc/profile.d/conda.sh"
conda activate se
python studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/contract.py verify-target \
  --target studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/target.json

python studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/run_panel.py run-panel \
  --target studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v1 \
  --log-dir /home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v1_logs \
  --max-workers 16

python studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/independent_assessment.py \
  --target studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v1
```

Execution and assessment are separate single-use units. A failed/partial source halts the panel; there is no automatic rerun, overwrite, seed replacement, window extension or run-until-positive behavior.
