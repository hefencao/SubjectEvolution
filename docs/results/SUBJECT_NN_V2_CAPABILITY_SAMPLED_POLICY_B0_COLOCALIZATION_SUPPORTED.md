# Subject-NN v2-capability sampled-policy B0 co-localization — supported prerequisite

状态：**FORMAL COMPLETE / VALID / REPEATABLE B0 CO-LOCALIZATION PREREQUISITE SUPPORTED / Selection NOT QUALIFIED**

本结果来自冻结的 v0.383 fresh `344xxx` target。它只回答一个比 integrated Selection 更靠前的问题：当 pre-treatment capability floor 从历史 `static-policy-learning-affordance-v1` 修正为 `static-sampled-policy-causal-learning-affordance-v2` 后，真正具有 recurrent primary Selection leverage 与 exact-heredity contribution 的结构 pair，是否仍能在 A/B 两个 fresh cohort 中获得 generation>=1 first persistent Learning write opportunity。

结论是 **可以，而且在两个 independent fresh panels 各出现一个 exact pair**。这关闭的是 B0 opportunity co-localization prerequisite，不是 B2-B4 Learning→fitness mediation，更不是 Selection qualification。

## Formal mechanics

- source commit: `932c8cb02f241fc36f186e870c5d7b5705f404a2`
- target canonical: `7a80873d947dc1fdcc435fd7af1203175553a26314ca80934dd80b626e7d9419`
- target file SHA-256: `4d4992035b612e070302cd17141152a23d51fe2d6b55cfd1a015bee03d33ee92`
- 32/32 final arms, 0 partial
- 32/32 `observation_report.json`, 32/32 `arm_manifest.json`
- controller RC=0
- child stderr nonempty=0; controller stderr bytes=0
- independent raw-only assessment executed once, RC=0
- invalid blocks=0
- panel report canonical SHA: `9614c549764a4f790f0b592177ef98dc4c0d44714704800c7522bc83842a7963`
- panel report file SHA: `05e512c6af9e71c040a5be56336a613d29a8ee4efd6601d788d8e348c3a4f0f1`
- artifact manifest canonical SHA: `c11367e00038a422bd998167901d6e15fcf2b0d29350b0769d5193ecc1b86881`
- artifact manifest file SHA: `105170550a8276d837a138251e7f839c3d2a268c702c9932530236a963d989d0`

## Pair-level result

两个 panel 都有 12 个预声明 adjacent pairs。support 不是按总 write 数量判定，而是要求同一个 pair 同时通过三层：

1. A/B `C_H1` nonzero same sign；
2. A/B `DeltaH` nonzero 且与对应 `C_H1` 对齐；
3. A/B 都存在 H1 generation>=1 owner-lifetime first persistent float32 write opportunity。

### P1

P1 有 4/12 primary recurrence、3/12 heredity contribution、2/12 primary+heredity pair；其中 1/12 完成三层 co-localization。

**identified pair0 `[0,1]`**：

- cohort A: `C_H1=-0.50`, `C_H0=0`, `DeltaH=-0.50`, B0=true
- cohort B: `C_H1=-0.25`, `C_H0=0`, `DeltaH=-0.25`, B0=true

这是稳定负向 heritable leverage 与 B0 的共位。

另一个 primary+heredity pair9 `[18,19]`：

- A: `C_H1=+0.75`, `DeltaH=+0.30`
- B: `C_H1=+0.75`, `DeltaH=+0.25`
- A/B B0 都为 false

它不是“没有生态机会”的简单例子：对应 H1 arms 中，这个 pair 的 treatment structures 在 A/B 合计出现 10/3 次 descendant-parent births，但 first persistent writer 仍是 0/0。说明 v2 只是结构必要条件，实际 sampled-policy ancestry / activation / feedback context 仍能让 write 不发生。

### P2

P2 同样有 4/12 primary recurrence、3/12 heredity contribution、2/12 primary+heredity pair；其中 1/12 完成三层 co-localization。

**identified pair11 `[22,23]`**：

- cohort A: `C_H1=+0.25`, `C_H0=0`, `DeltaH=+0.25`, B0=true
- cohort B: `C_H1=+0.25`, `C_H0=-0.25`, `DeltaH=+0.50`, B0=true

这是稳定正向 heritable leverage 与 B0 的独立共位。

另一个 primary+heredity pair4 `[8,9]`：

- A: `C_H1=+0.25`, `DeltaH=+0.25`
- B: `C_H1=+0.50`, `DeltaH=+0.25`
- A/B B0 都为 false

对应 H1 arms 在 A/B 仍有 6/3 次 descendant-parent births，但 first persistent writer 为 0/0。因此它与 P1 pair9 一样，是很有价值的自然失败对照：结构上满足 v2、生态上也有 reproductive activity，却没有形成 actual persistent Learning write。

## v2 修正了什么，没有修正什么

fresh 344xxx 在任何 world outcome 前冻结 24 candidate seeds/panel。旧 v1 与 v2 supply 是：

- P1: 45 → 32
- P2: 58 → 40

v2 确实删除了一批 old-v1 false positives，但仍有明显高于 24 的供给，所以不是把候选空间压缩到少数历史 winner。

formal panel 中 B0 recurrence 本身也很广：P1 10/12 pairs、P2 9/12 pairs；但 primary+heredity+B0 最终仍只有 1/12 + 1/12。这说明 v2 没有把“可学”偷换成“有 fitness leverage”。

与历史 v0.355 old-v1 B0 replication 对照，本轮同样是两个 fresh panels 各 1 个 identified pair。因此当前数据更支持“修正 capability false-positive 而保持自然稀疏结构”这一解释，而不是“v2 是为了提高通过率的 optimizer”。跨 target 数率不作为统计 superiority test。

## 对下一步的含义

B0 structural/lifecycle co-localization 现在在 corrected v2 capability floor 下重新获得 fresh repeatability support。结合 V4 已知：

- B0→treated-owner SubjectVM logits = 29/29
- B0→canonical-intent B2 = 7/29
- B2→same-record B3 = 7/7
- B4 = 1/7

因此当前最值得隔离的问题已不是“write 能不能和 Selection-active structure 共位”，而是 **write 造成的 policy-logit 改变何时足以跨过 categorical decision boundary**。

下一合法动作应是 zero-Simulation source-first review：设计一个 fresh、prospective、all-pair/owner-safe 的 B0→policy manifestation test，优先考虑记录所有 B0 anchors 的 policy margin / fixed-draw categorical crossing，而不是直接重新支付完整 B2→B4 reproduction branch 成本。不能复用本轮 pair0/pair11 或 344xxx structure identity作为 selector。

## Claim boundary

本结果支持：corrected v2 structural capability floor 下，sampled-policy first persistent write opportunity 可以在两个 independent fresh panels 中重复与 recurrent primary+exact-heredity leverage 共位。

本结果不支持：B0 导致 canonical intent divergence、B2-B4 mediation、Selection qualification、v2 fitness superiority、learning-rate tuning、policy-temperature tuning、latent ownership、correlated mutation、designer value/reward 或 catalytic qualification。
