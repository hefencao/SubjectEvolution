# PRED-CTX0 fact-addressed same-tick ThoughtEvent recall — development result

## Authority

- preregistration source: `54295925b01c3c1aefcaf30ae84cb2c0e58e8b69`
- target-freeze commit: `021af8a731d1f3930623048034a5c3980a6fcc7f`
- canonical target: `d274f4765ee6e0fe36abdfe8dfbca2f2745b953e92b713a3a9472bab1503f802`
- fresh seeds: `70401..70404`
- diagnostic-only family: `703xx`

## Stop conditions

No stop condition fired. The implementation reuses the existing ThoughtEvent arena and recall ingress, keeps strict-prior identity, performs no second live graph pass, preserves the legacy latest-prior schema, and requires no value/reward/Q/relation/topology owner.

## Support result

PRED-CTX0 is **DEVELOPMENT-SUPPORTED 4/4**.

Across four fresh sources:

- 64/64 rows selected the deliberately older current-fact-matching strict-prior ThoughtEvent instead of the newer distractor;
- 64/64 selected event ticks are strict-prior to activation tick 5;
- contribution trace aligns the selected event id with the exact current normalized input in the same live activation;
- intact active recall ingress = 64/64;
- address-cut active recall ingress = 0/64 and memory selection = 0/64;
- the recall path remains structurally configured/executed in both arms (64 executions each), so the cut removes addressable data flow rather than deleting the route structure;
- intact and cut each execute exactly one live graph activation per assay invocation;
- observer-only legacy `select_latest_prior()` selects the newer distractor on all 64 rows;
- independent raw-only assessor recomputes raw integrity and all mechanism gates: 4/4, `all_gates=true`.

## Interpretation

This closes the bounded route explanation that current fact cannot address an older relevant strict-prior ThoughtEvent before the same live Subject Graph activation without waiting another cognitive tick or rerunning the graph. The retained memory content remains a historical graph-produced token; the 16D current/pre-action fact vector is only value-neutral address metadata attached to retained sparse ThoughtEvents.

It does **not** establish that current fact addressing is sufficient for long-horizon prediction or behavior. In particular it does not qualify relational/entity-addressed Objective-Facts, a learned relation substrate, consequence-coordinate normalization, delayed opportunity prediction, actor-external/lifecycle consequences, general value semantics, whole-policy optimization, planning or topology evolution.

## Next state-first boundary

Before a long-tick prediction experiment, audit the other two input-side gaps already identified during PRED-CTX0 ownership review:

1. related-entity/objective-event identity is retained by ordinary owners but largely hidden from Subject Graph consumers; determine the minimum value-neutral entity-addressed Objective-Fact exposure before redesigning the relation substrate;
2. 16D current state ingress already has coordinate-specific scaling, while the 21D prediction/feedback consequence vector remains raw/global-clipped; determine whether a coordinate-local, sign-preserving neutral Fact Adapter is needed and how to keep raw physical facts as audit authority.

The hypothesized `shared relational operator + edge-local relational state` remains design-only until those exposure/adapter audits show an unexplained observation that requires it. `TOPO-T0` remains blocked.
