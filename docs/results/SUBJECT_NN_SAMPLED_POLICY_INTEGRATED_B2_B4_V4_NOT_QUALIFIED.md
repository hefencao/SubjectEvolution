# Subject-NN sampled-policy integrated B2-B4 V4 — valid but not qualified

Formal V4 was executed exactly once from clean preregistration commit `276ac7cce27eb7832cff686deac8b657b1e4d8d6` with the frozen 323xxx target.

## Formal mechanics

- target canonical SHA: `4d781b063e19e2f6234c615492644346937431f52c3e584a5b652e2c453ae5da`
- target file SHA: `74a0612cb8f48457964ccae89cde012d17f0a330e272b50ac892e2037b52b6fb`
- outer full-FD detached controller: RC=0
- requested/resolved workers: 16/16
- final arms: 32; partial arms: 0
- observation reports: 32; arm manifests: 32
- child stderr logs: 32/32 empty
- independent raw-only assessor: exactly once, RC=0, stderr empty
- compact policy sidecar integrity: PASS, 29 anchored branches checked

## Frozen panel verdict

The independent panel is mechanically valid:

- status: `NOT_QUALIFIED_OR_INCONCLUSIVE`
- invalid blocks: 0
- invalid branches: 0
- Selection qualification: false
- repeatable across fresh structure panels: false
- identified integrated pairs: 0
- baseline promotion: false

This is qualitatively different from V3. V3 was invalid before the Selection gate; V4 reaches the gate cleanly but does not satisfy the preregistered two-panel integrated support criterion. This result is not a claim that Selection is universally absent; it is a valid nonqualification/inconclusive result for the frozen sampled-policy configuration and estimand.

## Repaired boundary behaves as intended

Across the 96 prospective mediation side tasks:

- 67: `CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY`
- 29: anchored branch records

All 29 anchored branches have their earliest policy-layer difference at `subject_vm_logits`; all 29 earliest owner sets contain the treated owner and none contains a cross owner. Earliest policy difference record distribution is 22 at record0, 6 at record1, 1 at record2.

Among 29 anchored branches:

- 7 reach a canonical-intent B2 divergence;
- all 7 first-divergent owner sets are subsets of the treated owner set;
- cross-owner B2 mismatch: 0;
- 6/7 involve sampled Action crossing;
- 1/7 keeps sampled Action equal and diverges at target/intent level;
- 22/29 never reach canonical-intent divergence.

Thus the repeated V3 owner-identifiability failure does not recur on the repaired boundary. This does not retrospectively prove the exact cause of each old 320xxx mismatch; it establishes only that the new 323xxx panel is mechanically valid under the original same-owner B2.

## Where integrated support fails

The panel still contains descriptive standing Selection/heredity structure:

- P1 primary recurrence pairs: 8, 11
- P1 heredity contribution pairs: 8, 11
- P1 primary+heredity overlap: 8, 11
- P2 primary recurrence pair: 10
- P2 heredity contribution pairs: 6, 10
- P2 primary+heredity overlap: 10
- mediation-aligned integrated pairs: none

Three concrete bottlenecks appear.

### 1. B0 opportunity is sparse

Only 29/96 prospective side tasks anchor a generation>=1 first persistent write. The strongest P2 primary+heredity candidate, pair10 (`[20,21]`), has zero evaluable designated mediation branches in both cohorts, so its descriptive standing effect cannot be connected to B0 under this target.

### 2. B0→B2 manifestation is sparse

22/29 anchored branches never cause canonical-intent divergence within the frozen horizon. P1 pair8 (`[16,17]`) is primary+heredity in both cohorts and has an evaluable designated branch in each cohort, yet no branch is identified; the learned-state cut does not close a B2→B4 bridge.

P1 pair11 (`[22,23]`) is also primary+heredity, with two evaluable designated branches in each cohort. One branch reaches B2, but none reaches a complete B4 witness.

### 3. B2→B4 fitness consequence is rare and misaligned with standing primary recurrence

Seven anchored branches reach B2, but the frozen panel summaries contain only one complete B0→B4 branch witness:

- panel/cohort: P2 / A
- pair6 `[12,13]`
- designated arm: `P2A2 / A`
- structure side: 12
- owner: `25:1000000048`
- B2=B3=B4 record: 61
- structure-oriented M: +1

Pair6 has heredity contribution but fails primary recurrence because `C_H1` changes sign across cohorts (A positive, B negative). Therefore this real same-owner learning-to-reproduction witness cannot satisfy integrated Selection support.

## Interpretation

The repaired clone boundary converted the old repeated invalid-owner problem into a valid scientific result. The current bottleneck is no longer “can we identify which owner first diverged?” It is whether ordinary network learning produces enough persistent first-write opportunities, policy manifestations, and reproduction consequences on the same structures that already carry recurrent heredity/Selection variation.

The next action should therefore be source-first architecture review of the B0→B2→B4 alignment bottleneck. It must not:

- rerun/reassess 323xxx;
- churn a fresh V5 family before source review;
- relax same-owner B2;
- implement a narrow experiment-specific bridge;
- admit latent ownership or correlated mutation without independent necessity evidence.

The review should prefer generic network changes that increase natural causal coupling between learned state, policy and reproductive consequence if the source evidence supports them.
