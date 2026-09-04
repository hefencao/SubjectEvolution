# Local formal commands — single use only

Activate the project environment first:

```bash
source "$HOME/anaconda3/etc/profile.d/conda.sh"
conda activate se
```

Verify immutable target:

```bash
python studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/contract.py verify-target \
  --target studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/target.json
```

Formal raw execution — invoke `run-panel` **once only**:

```bash
python studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/run_panel.py run-panel \
  --target studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/target.json \
  --max-workers 16
```

Independent assessment — separate commit/unit, invoke **once only** after raw closeout:

```bash
python studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/independent_assessment.py \
  --target studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1
```

Never rerun/resume/overwrite a consumed source or assessor artifact.
