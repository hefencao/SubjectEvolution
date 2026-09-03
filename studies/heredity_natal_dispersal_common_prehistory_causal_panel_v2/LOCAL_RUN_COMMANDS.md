# Local run commands — frozen after preregistration

Documentation only during preregistration. Do not execute the panel in this commit.

```bash
source "$HOME/anaconda3/etc/profile.d/conda.sh"
conda activate se
python studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2/contract.py verify-target \
  --target studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2/target.json

python studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2/run_panel.py run-panel \
  --target studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v2 \
  --log-dir /home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v2_logs \
  --max-workers 16

python studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2/independent_assessment.py \
  --target studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v2
```

Execution and assessment remain separate single-use units. Any failed/partial source halts the panel; no rerun/resume/overwrite/seed replacement/window extension is authorized.
