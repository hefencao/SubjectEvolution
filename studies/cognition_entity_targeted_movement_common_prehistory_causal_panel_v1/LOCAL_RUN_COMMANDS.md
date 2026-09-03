# Local run commands — frozen after preregistration

Documentation only during preregistration. Do not execute these commands in the prereg commit.

```bash
source "$HOME/anaconda3/etc/profile.d/conda.sh"
conda activate se
python studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/contract.py verify-target
python studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/run_panel.py run-panel \
  --target studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1 \
  --log-dir /home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1_logs \
  --max-workers 16
python studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/independent_assessment.py \
  --target studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1
```

Execution and assessment are separate single-use units. Any child/runtime/identity/partial failure halts the panel; no automatic rerun, resume, overwrite, seed replacement, window extension or run-until-positive behavior is allowed.
