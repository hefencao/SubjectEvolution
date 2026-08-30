# Sampled-policy bounded multi-tick Action divergence trace V2

This preregistered study extends the V1 one-tick policy-phase observer only in time. It does not change sampled-policy credit, first-persistent-write anchoring, clone/neutralization semantics, same-owner B2, or shared runtime.

For each of 16 fresh 317xxx worlds it searches at most 256 source ticks for the earliest generation>=1 branchable owner-lifetime first persistent learned-state write, with a frozen stable-owner tie-break. It then clones the world, neutralizes only that treated owner's learned arrays, leaves future ordinary Learning enabled in both arms, and records the exact existing policy/sampling trace for at most 16 post-intervention ticks.

The branch stops at the first sampled Action or canonical-intent divergence. If no action-level divergence appears by tick 16, the world is `COMPLETE_NO_ACTION_DIVERGENCE_WITHIN_HORIZON`; the horizon may not be extended. Cross-owner first divergence is diagnostic only and is not automatically mediation. No fitness/reproduction endpoint or Selection qualification is present.

Formal runner and raw-only assessor are single-use. Preregistration itself runs no `Simulation`.
