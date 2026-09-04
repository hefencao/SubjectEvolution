# Local formal commands

Only after v0.539 preregistration is committed and ff-only on canonical main may raw execution be invoked exactly once:

```bash
conda activate se
python studies/cognition_entity_targeted_movement_request_formation_funnel_diagnostic_v1/run_panel.py run-panel \
  --target studies/cognition_entity_targeted_movement_request_formation_funnel_diagnostic_v1/target.json \
  --max-workers 16
```

Only after raw execution is mechanically complete 32/32 with zero partials may the independent assessor be invoked exactly once:

```bash
python studies/cognition_entity_targeted_movement_request_formation_funnel_diagnostic_v1/independent_assessment.py \
  --target studies/cognition_entity_targeted_movement_request_formation_funnel_diagnostic_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_request_formation_funnel_diagnostic_v1
```

Never rerun/resume/replace a source, extend the 1024 window, or alter policy/target/movement semantics after seeing the funnel.
