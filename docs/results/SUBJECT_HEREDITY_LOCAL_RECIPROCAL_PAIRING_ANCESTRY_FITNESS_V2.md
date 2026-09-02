# Subject heredity：local reciprocal pairing descendant ancestry / fitness v2 冻结结果

状态：**COMPLETE / SINGLE-USE 406XXX / COMMON EXPOSURE SUPPORT=8/32 / POSITIVE DESCENDANT-ANCESTRY EFFECT NOT QUALIFIED / Selection + V7 HOLD**

本文件是 v0.479 repaired v2 panel 的唯一冻结数值叙事 owner。预注册与执行合同保持在 `docs/迭代/v0.479_repaired_local_reciprocal_pairing_ancestry_fitness_v2预注册.md` 与 `studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/`；本结果不修改 frozen gate、seed、window、ecology 或 producer semantics。

## 1. 执行完整性

v2 preregistration commit=`4e581cb1c555adda6ded8a5f23182b9f0d6c6112`。正式执行前从 canonical main 做 historical-only `401108` mechanical preflight：first opportunity tick=71，rolling checkpoint exact，shared `_semantic_leaves` comparator **6577 leaves / 0 mismatch**，physical allocation、prospective parentage、ancestry materializer 全 exact；该 preflight 不使用 406xxx，也未创建 formal root。

随后只调用一次 v2 `run-panel --max-workers 16`：

- frozen source：`406101..406132`，32/32；
- target canonical=`cbdc7cf4ddeacfb2b9bf50b3f9b97ec4d085378a1ce215893043f7275bd6977b`；
- target file=`4307f5788308897ba68eedd9311823f181b2a14caf4765a37397d9c300146a06`；
- final source artifacts：32/32；partial=0；stderr nonempty=0；
- `execution.json` file SHA=`b4d5c277a6bf548fefaaa5e2082864dfcd5eb944e91168a675782a53c6151a4e`；
- observed world steps=`41653`，低于 frozen maximum `98368`；
- automatic rerun/resume/replacement/window extension/dense rescue：全部 false；
- independent assessor 只在 32/32 final + 0 partial 后执行一次。

Assessment canonical=`307faa8cb9cf7697eed7af7517261615c3fbc23c791da863d17d66843496b55c`，file SHA=`9addb3c0c925e628f9f2504f5986b8951390fa810865fc0c0fffc78a7269816b`；artifact manifest canonical=`e86705a99bed790b9ab9bc332df9fe7a270958b32438ff3356c3287b1de93389`，file SHA=`97e6f86ec4465909ab1d27f5686fc8fece536f8c2d4967bb6aebb2a9e9683436`。tracked result summary canonical=`f57b3d852e4beaddbcd8be58f911fba7a9295219f40968c996f0f92a21f856ed`，file SHA=`0b3a51902538dc60b9c2d2a4f65719f7ac8b6016a50783eefb260a83a7a3ae1b`。

## 2. Common exposure：刚好达到预注册支持门

32 个 source 中 8 个在 fixed 1024-step common disabled window 内观察到 prospective first local reciprocal opportunity：

`406102, 406112, 406114, 406116, 406117, 406121, 406122, 406123`

first opportunity ticks：`70, 82, 119, 39, 123, 57, 80, 99`，min/median/max=`39 / 81 / 123`。

预注册 support floor=`8`，因此本 panel **不是** `INSUFFICIENT_COMMON_EXPOSURE_SUPPORT_NO_EFFECT_SIGN_CLAIM`。供给门刚好满足，允许进入 effect-direction 判断；这不能反向解释为当前 supply 已经“充足到生产可用”，也不授权扩大 radius/density 或替换未暴露 seed。

## 3. Primary：0/8 positive，方向门明确不通过

Primary=`enabled - disabled final living genetic ancestry mass / landmark founder`：

`[0, 0, 0, 0, -0.5, 0, 0, 0]`

冻结方向门要求：

- positive sources `>= ceil(0.75×8)=6`；实际 **0/8**；
- median `>0`；实际 **0.0**；
- effect-size floor：none。

因此 assessor 的正式分类为：

**`COMMON_EXPOSURE_SUPPORTED_POSITIVE_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED`**

这里不是“统计功效不够所以不知道”：在预注册允许进行方向判断的 8 个 exposed source 中，没有一个 positive。7/8 exact zero，唯一 nonzero 是 `406117=-0.5`。但冻结合同没有 negative-effect qualification gate，所以本结果也**不授权**把单个 -0.5 扩写成“recombination 有害”的一般结论。

## 4. Secondary：没有看到正向 descendant-transmission mediation

8 个 exposed source 的 post-landmark cumulative ancestry-weighted birth-mass delta 全部为 `0`。

其中 3/8 source 的 landmark founder 在两臂都确实产生了 ancestry-weighted后续 birth：

- `406114`：`0.5/founder`；
- `406116`：`3.5/founder`；
- `406121`：`1.0/founder`。

这些 source 并不是“founder 完全没有繁殖机会”，但 enabled 与 disabled 的 founder-attributed birth mass 仍 exact 相同。其余 5/8 在该 follow-up 内 founder-attributed birth mass=0。

后续 reciprocal two-parent birth 只在 enabled `406117` 出现（2 births）；这些 birth 没有携带 landmark-founder ancestry，所以该 seed 的 secondary mediation delta 仍是 0。

## 5. 唯一 primary divergence：`406117`

`406117` 两臂 ancestry mass/founder：

- +256：`1.0 vs 1.0`；
- +512：`1.0 vs 1.0`；
- +1024：disabled=`1.0`，enabled=`0.5`。

所以 divergence 发生在 follow-up 后半段，不是 landmark step 或 immediate replay mismatch。该 seed enabled 全局 cumulative births 比 disabled 多 1 birth，但 founder-attributed birth mass 两臂都为 0；最终 population 两臂都饱和在 64。这个单点说明 treatment 能在长期 ordinary trajectory 中产生 consequence，但本 panel 观察到的方向不是预注册要求的正向 descendant-ancestry leverage。

## 6. All-seed ITT

32-seed all-seed ITT：

- cumulative births / initial 的 delta mean=`0`，median=`0`；
- final alive delta mean=`0`，median=`0`。

exposed source 中只有 `406114` 少 1 birth、`406117` 多 1 birth，合计抵消；final alive 受 max-entities=64 饱和，所有 exposed 两臂终点均为 64，因此该 secondary 不能提供正向 fitness 证据。

## 7. 当前科学判断

本结果同时排除了两个过强解释：

1. **“natural reciprocal opportunity 基本为零，所以根本无法评价 effect”**：不成立；8/32 exact 达到预注册 floor，且 opportunity tick 中位数只有 81。
2. **“只要启用 frozen reciprocal recombination，就能在当前 ordinary lifecycle 中提高 landmark recombinant founder 的 descendant ancestry contribution”**：本 panel 不支持；0/8 positive、median=0，secondary mediation 8/8 zero。

但现在还不能把原因直接归到某一个机制。至少有两个仍需拆开的瓶颈：

- **treatment expression**：landmark two-parent recombination 在 genotype/compiled phenotype 上实际产生了多大 contrast，是否足以改变 ordinary policy/lifecycle；
- **descendant leverage**：即使 founder genotype 有 contrast，当前 saturated ordinary lifecycle 给 landmark founder 的 survival/reproduction/ancestry expansion leverage 是否足够让 contrast 被 selection 看到。

3/8 有真实 founder-attributed births却仍零 delta，说明“所有 zero 都只是 founder 从未繁殖”也不成立；因此下一步必须同时审 treatment-strength 与 consequence leverage，不能只延长 horizon 或只调 ecology。

## 8. 明确不授权

本结果不授权：

- seed replacement、窗口延长、run-until-k、dense auxiliary rescue；
- 扩 mating radius、调 population density/world geometry；
- passive/global donor、mate preference/search、semantic/social/knowledge/fitness mate selector；
- 把 `406117=-0.5` 单点写成一般 negative recombination claim；
- 直接修改 recombination kernel 以追求 positive；
- Selection、V7 或 catalytic screening。

Selection/V7 继续 HOLD。knowledge propagation 仍是独立 emergence bottleneck，不因本 heredity result 自动关闭或降级。

## 9. 下一 P0

下一合法动作：

`REVIEW_LOCAL_RECIPROCAL_RECOMBINATION_TREATMENT_EXPRESSION_DESCENDANT_LEVERAGE_SOURCE_FIRST`

这是 **zero-Simulation / source-first / existing-raw-only** review。它先利用当前 frozen source、formal raw artifacts 与纯 source contract 区分 treatment-expression 与 descendant-leverage 两层，不执行新的 406xxx world，也不先验授权 horizon/ecology/recombination repair。只有该 review 形成可证伪、通用且不 result-first 的诊断后，才决定下一独立 preregistration 或 engineering admission。
