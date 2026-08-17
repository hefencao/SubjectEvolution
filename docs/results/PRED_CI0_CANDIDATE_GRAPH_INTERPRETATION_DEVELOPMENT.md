# PRED-CI0 candidate graph interpretation — development result

## Result

PRED-CI0 is **DEVELOPMENT-SUPPORTED 8/8** on frozen target `af05be0908d7d2f17c63393a071dd8f5fbe6ca149f29ec03b8900ccf61609190` and seeds `68301..68308`.

The component demonstrates only that a pre-sample neutral candidate Objective-Fact vector can be evaluated read-only through the **existing** graph-owned context/value interpretation substrate. It does not compare candidates, choose a winner, define utility/reward, call the Action sampler, or evolve topology.

## Frozen metrics

- supported seeds: `8/8`; independent assessor `all_gates=true`, failed seeds `[]`;
- maximum learned prediction-weight error: `5.960464477539063e-08`;
- maximum held-out candidate-fact error: `1.7881393432617188e-07`;
- maximum graph-interpretation error: `2.9802322387695312e-08`;
- held-candidate-facts / flipped-x2 context effect: approximately `1.0` for every seed;
- fact identity follows candidate facts rather than Action labels under A0/A1 fact swap;
- A0-only/A1-only candidate-set controls and physical Action source-node slot permutation preserve Action-aligned interpretation;
- fact feedback-route cut and `node_modulation_gate` cut collapse interpretation to exact/near-exact zero under frozen gates;
- raw complete live `SubjectVMStorage` and `SubjectVMPredictionOwner` arrays are exact-equal before/after interpretation, independently recomputed from records;
- live Action potentials remain zero in the controlled route.

## Ownership boundary

No new config field, learned storage/checkpoint array, mutation owner, value parameter owner, comparator, or Action selector was added. Each canonical Action slice is evaluated from the same live storage snapshot on an isolated clone. The Action one-hot feedback coordinates are exact-zero; only the candidate Objective-Fact vector enters the sandbox. Ordinary production graph activation and the existing graph-owned modulation readout compute the per-candidate scalar, and all sandbox writes are discarded.

Controlled modulation sign/context parameters are an identifiability fixture only. They do **not** qualify an evolved/general value system; SG-14/SG-31 remain the bounded evidence for graph-owned value/context substrate existence.

## What remains blocked

This result does not qualify candidate ranking/comparison, winner selection, prediction-driven Action control, planning, arbitrary nonlinear/open-ended generalization, topology evolution, or selection/evolution of this route. `TOPO-T0` remains blocked and there is no automatically authorized next experiment.
