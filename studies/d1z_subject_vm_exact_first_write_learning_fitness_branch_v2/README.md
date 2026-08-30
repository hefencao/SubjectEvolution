# Exact first-write Learning→fitness branch v2

Fresh re-preregistration of the v1 scientific B0–B5 contract after the v1 execution halted on a study-local post-finalize cleanup path defect. v2 changes only finalization mechanics: every Simulation writer/owner is closed while the `_partial_seed_*` path still exists; only after all closes succeed may the directory atomically rename to `seed_*`. A close failure leaves the partial directory intact and no final directory is created.

Scientific design is unchanged: natural first feedback-plasticity write within 128 source ticks, trusted same-world `Simulation.clone()` learned/neutral branches, neutral rollback of only treated learned deltas, 256 follow-up ticks, canonical-intent-only B2, same-owner B3/B4, two fresh 8-seed cohorts. Future Learning remains enabled in both branches.

This study does not modify shared runtime, add a neural route, select a correct Action, or feed fitness/observer results into the subject. Preregistration itself runs zero simulations.
