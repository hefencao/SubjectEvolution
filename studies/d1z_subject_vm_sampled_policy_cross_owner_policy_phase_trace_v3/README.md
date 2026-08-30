# Sampled-policy bounded multi-tick Action divergence trace V3

This is the fresh protocol-exact replacement for the unassessed V2 formal target. V3 does not change sampled-policy credit, generation>=1 first-persistent-write anchoring, clone/neutralization semantics, future ordinary Learning, the fixed 16-tick horizon, the first Action/intent stop rule, same-owner B2, or shared runtime.

For each of 16 fresh 318xxx worlds it searches at most 256 source ticks for the earliest generation>=1 branchable owner-lifetime first persistent learned-state write, with the same frozen stable-owner tie-break. It then clones the world, neutralizes only that treated owner's learned arrays, leaves future ordinary Learning enabled in both arms, and records the exact existing policy/sampling trace for at most 16 post-intervention ticks.

The branch stops at the first sampled Action or canonical-intent divergence. If no action-level divergence appears by tick 16, the world is `COMPLETE_NO_ACTION_DIVERGENCE_WITHIN_HORIZON`; the horizon may not be extended. Cross-owner first divergence is diagnostic only and is not automatically mediation. No fitness/reproduction endpoint or Selection qualification is present.

The only operational change relative to V2 is that formal launch must implement the v0.367 full-FD detached-controller contract: outer `setsid -f` shell stdin is `/dev/null`, outer stdout/stderr are redirected at the `setsid` invocation, PID/RC sentinels are asynchronous, and polling uses independent short commands. Transport is not scientific identity.

Formal runner and raw-only assessor are single-use. Preregistration itself runs no `Simulation`.
