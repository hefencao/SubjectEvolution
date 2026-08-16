# SG-51 Action-binding representation boundary

SG-51 uses the unchanged SG-38/44 network and learning rule.  It does not add prediction, generalization or topology machinery.

The network is first trained for 48 episodes under one custody Action recoding.  Only the four retained learned edge deltas of the SG-38 fixture are then transplanted into fresh probe worlds.  ThoughtEvent history, dynamic eligibility and other phenotype state are not copied, and no further feedback learning occurs during the probe.  The probe compares the original Action recoding with the physically equivalent opposite REST/SIGNAL recoding against paired zero-learned baselines.

## Development result

16/16 records completed.

Across the eight intact world × training-recoding combinations:

- source-recoding physical gain is positive in 8/8; mean `+0.4375`;
- cross-recoding physical gain is negative in 8/8; mean `-0.46875`;
- target-relative learned-edge alignment changes sign exactly in 8/8;
- mean source-recoding edge alignment is `+0.36805593594908714`;
- mean cross-recoding edge alignment is `-0.36805593594908714`;
- write-cut controls are healthy.

One source-recoding edge value (`0.2484`) is just below the historical `0.25` expression floor.  This does not affect the structural interpretation because all eight source physical effects are positive and all eight cross-recoding edge alignments are the exact algebraic opposite of the source alignment.

## What this establishes

The SG-38/44 fixture stores the learned causal contribution directly on concrete Action-output edges.  The retained learned state is therefore **Action-binding specific**.  It is not an independent action-invariant causal/predictive representation that can simply be rebound to another actuator mapping.

This is a representation/ownership boundary, not a claim that a subject should infer an arbitrary hidden REST↔SIGNAL actuator remapping with zero observations.  SG-51 does not qualify or falsify such an impossible-without-information requirement.

The result supplies the missing evidence for opening the previously deferred PRED/GEN/TOPO design stage: future architecture should separate reusable causal/predictive state from learnable action-effect binding, while keeping both inside the unified Subject Graph and without hard-coding `contained`, REST, SIGNAL, good/bad or the correct Action.
