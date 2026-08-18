# PRED-OE0 ordinary-experience prediction learning — development result

## Result

PRED-OE0 is **DEVELOPMENT-SUPPORTED 4/4** on frozen target `d9e7c71a54d69f37c5bde4e2c73b6cca3e977efef4b22bb662078ee6f9f65753` and fresh seeds `70101..70104`.

This closes only the integration question whether the existing Action-conditioned prediction owner, after PRED-OW0 production wiring, can learn from repeated continuous ordinary `Simulation` experience without its predictions controlling policy.

## Exposure and policy isolation

Across four 32-founder / 128-cap / 80-tick worlds, aggregate ordinary Action counts were `[2574,2532,2616,2565,2468,2644,303,2564]` for REST, MOVE_RESOURCE, MOVE_SOCIAL, HARVEST, SHARE, SIGNAL, REPRODUCE and FLEE. All founders survived all four exposure horizons. Fresh target nonzero founder rows were:

- HARVEST `resolution_resource_delta[0]`: 85–106;
- SHARE `resolution_resource_delta[0]`: 308–363;
- REPRODUCE `resolution_energy_cost`: 59–82.

Thus no fresh source hit the preregistered `INCONCLUSIVE_EFFECTIVE_EXPOSURE` branch.

The paired binding-write cut changes only the existing prediction Action-binding write. In all four sources, the complete Action stream, realized Objective-Fact stream, per-tick ordinary world-state fingerprint and final ordinary world-state fingerprint are exact-identical between intact and cut.

## Learned consequence surface

After the preregistered burn-in, intact/cut MSE ratios were:

| seed | HARVEST resource0 | SHARE resource0 | REPRODUCE energy-cost |
|---|---:|---:|---:|
| 70101 | 0.8617 | 0.3274 | 0.7539 |
| 70102 | 0.8534 | 0.3251 | 0.7621 |
| 70103 | 0.8741 | 0.3085 | 0.8047 |
| 70104 | 0.8147 | 0.3160 | 0.7648 |

The surviving-founder read-only candidate projection learned the preregistered signs in every source:

- HARVEST resource0: `+0.0514 .. +0.0566`;
- SHARE resource0: `-0.1337 .. -0.1228`;
- REPRODUCE energy-cost: `+0.2380 .. +0.3223`.

The write-cut projection is exact zero for all three targets.

## Independent checks

The target-bound raw assessment reports 4/4 all-gates. Because that executable reused the experiment module's `assess_record()` helper, a stricter post-freeze assessor was added **without changing any target-bound source**. It does not import the PRED-OE0 experiment or target-bound assessor and independently recomputes target SHA, record SHA, exposure, MSE, sign and paired-isolation gates from the frozen target/raw records; it also reports 4/4 all-gates.

## Claim boundary

Qualified:

> Repeated continuous ordinary production experience can train the already-existing Action-conditioned predictor on the preregistered HARVEST resource0, SHARE resource0 and REPRODUCE energy-cost consequence coordinates, while prediction learning remains causally isolated from policy/world behavior in the paired write-cut assay.

Not qualified:

- delayed or multi-step consequence prediction;
- actor-external social consequence prediction;
- offspring/lifecycle value of REPRODUCE;
- general/all-Action value semantics or intrinsic reward;
- whole-policy optimization;
- new selection/evolution;
- planning/rollout;
- topology mutation/evolution or `TOPO-T0`.

The result is especially important for interpretation: HARVEST and SHARE acquire opposite signs on the same actor-local resource coordinate, while REPRODUCE exposes an immediate positive cost fact whose long-horizon lifecycle meaning is not encoded by that fact alone. Neutral consequence learning and value interpretation therefore remain separate questions.
