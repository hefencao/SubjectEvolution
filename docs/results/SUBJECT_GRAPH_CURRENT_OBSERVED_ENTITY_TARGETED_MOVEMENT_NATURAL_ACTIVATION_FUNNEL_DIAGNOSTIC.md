# Current-observed entity-targeted movement natural activation funnel diagnostic

本文件是 v0.534 fresh420 preregistration + v0.535 single-use raw execution 的冻结 formal assessment owner。420xxx source 不重跑、不替换、不扩 window；independent assessor 已唯一调用一次。

## Frozen identities

- target canonical：`8bd035b31ece5435c1b06dc1e01afc147bab5e28a60c16d6d302889417e25d68`
- target file SHA-256：`5c0f0821c08378efe5d550d794b972b6cb26f2df10fe68578f1491e7ec3316c5`
- fresh sources：`420101..420132`，32/32 complete
- raw execution file SHA-256：`87d38ba2fd804a24ceb775802f83fee74a5a63456227b1e7c482e1fe411ac94f`
- raw record identity digest：`7eca14314f31c93c3f73c09ba127aea980491e76344cd05b735e69f16a7003b6`
- raw world steps：`32,768 / 32,768`
- assessment canonical：`8bb26117e543407bea2fffe9ed760be6424ac1ecedba1bef5ff1b4b4e652ad54`
- assessment file SHA-256：`287d7a959dee12c8f89d3220bc05adfaa391376c040a1f493f4193d324c6cd5e`
- artifact-manifest canonical：`94349b9f269efcdf1520caf87c7db39f3df8ee1d97cd2ff7d0795d4733e71da5`
- artifact-manifest file SHA-256：`ce02949029b9bdab93032511acb87787f3ddbd26fbd3979fa755da810f2798c2`

classification：

`DIAGNOSTIC_COMPLETE_DOMINANT_SOURCE_SUPPORT_LOSS_ALL_SOURCES_TO_REQUESTED`

## Source-balanced funnel

冻结 stage chain：

`all_sources → requested → current_observed → valid_target → would_be_applied → steering_changed`

source-with-any-hit counts：

- all sources：**32/32**
- requested：**7/32**
- current-observed：**5/32**
- valid-target：**5/32**
- would-be-applied：**5/32**
- steering-changed：**5/32**

相邻 source loss：

- `all_sources → requested`：**25**
- `requested → current_observed`：**2**
- `current_observed → valid_target`：0
- `valid_target → would_be_applied`：0
- `would_be_applied → steering_changed`：0

因此按预注册规则，dominant source-support loss 是 **`all_sources → requested`**。只有 `21.875%` source 在固定1024步内自然形成至少一次 requested target-bearing `MOVE_SOCIAL`；进入 current-observed 的 source 为 `15.625%`。

## Row-level funnel

row totals：

- requested：`2112`
- current-observed：`125`
- valid-target：`125`
- would-be-applied：`125`
- steering-changed：`125`

所以 source-balanced 主瓶颈与 row-level 次级瓶颈必须分开：主 source-coverage loss 是 request formation；但在已有 request 的轨迹中，只有约 **5.92%** requested rows 同 tick current-observed。current-observed 后没有任何 row-level loss，说明这批 observation 一旦存在，identity/live/not-self validation、ordinary success gate与bearing rewrite没有继续丢失。

requested source=`420110/420111/420112/420118/420121/420125/420132`；其中 `420112` 与 `420121` 有 request 但全窗没有 current-observed。这个事实不能单独判断是 locality、observation timing、target lifetime还是其它 current-channel availability 原因。

## First-hit / pair supply

first requested tick：count=7，min=19，median=60，mean≈120.71，max=512。

first current/valid/applied/changed tick：count=5，min=19，median=43，mean=145.2，max=513。

unique stable owner→target pair count sums：requested=`27`，current/valid/applied/changed=`18`。

这些数字描述 supply timing/identity，不构成 target usefulness、Goal或mate semantics。

## Structural observer strata

structural class 只在 observer 侧描述：

- requested rows：same=`2062`，different=`50`，unknown=0
- current/valid/applied/changed rows：same=`123`，different=`2`，unknown=0

因此请求和有效 steering 都高度偏向 same-structural-class target。但本 panel 没有用 structural class 选 source/target/stopping，也不能由此推导需要 hidden structural mate preference。different-class 稀疏更可能是后续 heredity mixing 的一个 mediator/availability问题，需要独立 owner 审查。

## Mechanism interpretation

formal 支持以下最窄结论：

1. **主要 source-coverage 瓶颈位于 natural request formation。** 32个 fresh source 中25个在1024步内从未进入 requested stage。
2. **current-observation 是次级 duty-cycle 瓶颈。** 7个 request-positive source中2个全窗没有 current-observed；所有 requested rows中只有125/2112同 tick current-observed。
3. **mediator downstream不是当前主要漏损。** current-observed=`125` 后 valid/applied/steering-changed均仍=`125`，source count也保持5。
4. v0.531 contact-persistence negative不被本 diagnostic重写；420没有 T/C contact estimand。

`requested` 本身已经是一个组合 stage：它依赖 parameterized candidate/target identity 与 ordinary sampled `MOVE_SOCIAL` 的既有合流语义。420 raw没有把 requested 以前的 candidate formation、Action identity/exact-match、target materialization等子步骤单独持久化。因此不能从本 result直接把根因指定为 graph不会产 candidate、policy不选MOVE_SOCIAL、target地址缺失或 exact-match gate过严中的任一个。

## Claim boundary

本结果不支持：

- 增大 sensing/locality/movement参数；
- 放宽 candidate→ordinary Action exact-match；
- 增加固定 MOVE_SOCIAL bias；
- 引入 hidden structural/genotype/lineage mate selector；
- 把 same-class bias解释为价值或错误target；
- 重新资格化 `D_contact256`；
- 宣称 reproduction/fitness benefit；
- Selection资格或V7授权。

## Decision

Selection/V7继续 HOLD。下一 P0 仅允许：

`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_REQUEST_FORMATION_ATTRIBUTION_SOURCE_FIRST`

该单元 zero-Simulation，只读 frozen420 assessment/raw schema与当前 source，拆解 `all_sources → requested` 所包含的 parameterized candidate creation、entity reference/target materialization、ordinary sampled Action exact-match/candidate-route 等 owner，并把 `requested → current_observed` 作为独立 availability/duty-cycle 问题。若 frozen artifact不足以分解，就先准入新的 study-local upstream recorder preflight；不得从25-source loss直接改 policy bias、locality或 mate semantics。
