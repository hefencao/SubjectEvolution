# CAT-W1A local commands

```bash
TARGET="protocols/targets/catalytic_custody_w1_observable_cue_shortcut_v1.json"
RESULT="$(se-workspace path result)/cat_w1a_result.json"

PYTHONPATH=src python -m se.experiments.catalytic_custody_w1_observable_cue_shortcut \
  verify-target --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_custody_w1_observable_cue_shortcut \
  run --target "$TARGET" --output "$RESULT"
```
