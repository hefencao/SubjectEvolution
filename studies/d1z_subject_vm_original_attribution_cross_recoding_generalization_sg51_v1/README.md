# SG-51 existing-network cross-recoding generalization boundary

SG-44 established bounded distributed ThoughtEvent attribution with two ordinary custody Action recodings, but each recoding was trained independently.  That does not establish generalization.  SG-51 tests the existing network before any prediction/generalization/topology layer is added.

For each development seed and physical causal world, the unchanged SG-38/44 graph is trained for 48 episodes under one recoding (`rest-contained` or `signal-contained`).  The fixture has edge-only lifetime plasticity.  Its four retained learned edge deltas are then copied into two fresh probe simulations with no ThoughtEvent history, eligibility or other phenotype state copied and with no further feedback learning:

1. source recoding: the same Action→custody mapping used during training;
2. cross recoding: REST/SIGNAL physical meanings swapped.

The fresh zero-learned baseline and learned-state probe use the same probe namespace/ticks.  SG-44 causal floors are reused; no new threshold is chosen from SG-51 results.  `plasticity-write-cut` is the zero-state control.

The experiment asks whether the existing causal learned representation is already Action-binding invariant.  A negative result is a network capability boundary, not a request to tune the task.  It may motivate later prediction/generalization/topology design, but SG-51 itself adds no layer, node, topology rule or learning rule.
