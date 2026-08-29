# SUBJECT-NN ThoughtEvent ID collision repair

## Root cause

The halted v0.290 stack maps to `ThoughtEventArena.append()` line 582 at commit `e75c24fe`, where a batch is rejected if emitted IDs contain zero or a same-batch duplicate.

The v0.223 parameterized world-intent route created a second 64-bit provenance-hash `intent_id` even though the proposal already attaches to one ordinary sampled Action and stores target/argument/cognition/relation/objective-item provenance in explicit sidecars. That hash shared the same uint64 namespace as the ordinary `carrier_id ^ (tick<<32)` identity and was not injective.

A deterministic producer-only red regression constructs an exact two-row collision: old row0 parameterized ID `0xf40c4d0260d7512a` equals row1 ordinary ID for carrier `0xf40c4d0560d7512a` at tick 7. Pre-fix, the 2-row batch has one unique ID. No Simulation or scientific seed is used. An additional deterministic audit found 9,145/18,432 old parameterized hashes set bit63, already reserved for internal ThoughtEvents; this is an engineering namespace audit, not scientific evidence.

## Repair

Version `0.261.0` restores one canonical world-event identity owner:

- ordinary `intent_id` formula is unchanged for all legacy ticks;
- carrier IDs are validated positive + same-batch unique;
- ordinary IDs are validated non-zero + same-batch unique before settlement;
- parameterized candidates retain all explicit sidecars but no longer replace `intent_id` with a provenance hash;
- `policy_intent_id` is retained and equals the canonical `intent_id` on the parameterized route;
- merge input/output IDs are revalidated non-zero + unique.

The arena remains fail-closed; no dedupe/drop/remap is added there. Existing intermediate-ThoughtEvent bit63 guard remains unchanged.

## Validation

Focused runtime/state/version validation passed with **94 tests**. Impact-required bounded core FULL covered **277 core test files in 60 isolated batches** and reached `complete=true`, `passed=true`. The final closeout source fingerprint is `c37891b904a5c0330b4303695693b6fa367b6bd764b53706c183dd2a891a2a25`; its bounded FULL report is `complete=true`, `passed=true`.

## Claim boundary

Engineering invariant repair only. v0.290 remains permanently halted/unassessed; no `95301..95312` scientific seed is rerun, no partial panel is assessed, and no Learning-substrate conclusion is changed. A future diagnostic requires a separate fresh preregistration.
