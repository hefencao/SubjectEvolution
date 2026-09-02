# Joint reproduction checkpoint observer repair review v1

Zero-Simulation source-first disposition of the consumed 410xxx descendant-ancestry panel. The formal panel halted before the first world step because the study injected a custom recording conflict resolver before `save_full_checkpoint`, while checkpointing intentionally trusts only the built-in deterministic CPU/GPU resolver classes.

The review permanently retires 410xxx and admits only a study-local repair: keep the built-in deterministic resolver object in `Simulation`, temporarily wrap its bound `resolve` call during a scout step to record the pre-capacity inputs/order and scratch joint plan, restore it before checkpointing, and prove the repaired plumbing on an already-consumed historical source before any new fresh target is frozen. No shared runtime/science/ecology change, no partial raw interpretation, Selection/V7 HOLD.
