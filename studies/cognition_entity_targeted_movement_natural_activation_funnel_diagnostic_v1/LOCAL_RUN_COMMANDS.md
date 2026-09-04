# Local formal commands

After preregistration is committed and ff-only on canonical main, raw execution may be invoked exactly once:

```bash
conda activate se
python studies/cognition_entity_targeted_movement_natural_activation_funnel_diagnostic_v1/run_panel.py run-panel \
  --target studies/cognition_entity_targeted_movement_natural_activation_funnel_diagnostic_v1/target.json \
  --max-workers 16
```

Only after raw execution is complete 32/32 with zero partials may the independent assessor be invoked exactly once:

```bash
python studies/cognition_entity_targeted_movement_natural_activation_funnel_diagnostic_v1/independent_assessment.py \
  --target studies/cognition_entity_targeted_movement_natural_activation_funnel_diagnostic_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_natural_activation_funnel_diagnostic_v1
```

Never rerun/resume/replace a source, extend the 1024 window, or use outcome-dependent seed selection.
