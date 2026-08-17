# GEN-CONTROL-01 local commands

```bash
TARGET="studies/d1z_generalization_learning_control_gc01_v1/target.json"
OUT="$(se-workspace path result)/generalization_learning_control_gc01_development"

PYTHONPATH=src python -m se.experiments.generalization_learning_control_gc01 verify-target \
  --project . --target "$TARGET"

PYTHONPATH=src python -m se.experiments.generalization_learning_control_gc01 run-development \
  --project . --target "$TARGET" --output-root "$OUT"
```

The run is intentionally small; no worker flag is required. Results belong outside the repository during execution. Only the complete frozen development report may be promoted after interpretation.
