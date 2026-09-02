# Joint reproduction descendant-ancestry runner v2 — checkpoint-compatible repair

This is a **study-local apparatus repair**, not a fresh preregistration and not a scientific result. It preserves the v0.491 causal design but removes the v1 custom conflict-resolver object that made full checkpoints fail before the first world step.

`Simulation` always owns the built-in `DeterministicActionConflictResolver`. A scout-step context temporarily overrides that resolver instance's bound `resolve` call, records the production candidate order plus prospective scratch joint plan, and deletes the override before returning. Every rolling/full checkpoint is therefore written outside the observer context with the built-in resolver method restored.

Before any new fresh family may even be scanned, `mechanical_preflight.py` must pass on historical nonfresh seed `409101` (the first seed in the already-consumed 409 panel): tick0 checkpoint, rolling checkpoint, first-effective-event observation, disabled scout replay exact on shared semantic leaves, prospective joint plan/resolutions exact to enabled landmark, and post-observer checkpoints. The preflight performs no scientific effect assessment and cannot qualify Selection/V7.
