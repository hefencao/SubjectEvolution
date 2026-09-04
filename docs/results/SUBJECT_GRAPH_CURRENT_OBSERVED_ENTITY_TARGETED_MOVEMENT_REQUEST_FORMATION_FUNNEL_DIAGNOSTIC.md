# Subject Graph current-observed entity-targeted movement request-formation funnel diagnostic

## Frozen identity

- fresh family：`421101..421132`，32 sources；
- target canonical：`30f8ec2f78db7e0e9d48e782815b156fec770f7f73b892609310e6dfbed1924e`；
- target file SHA：`ad48567e2b6a4562d27ef7b0b716c7fc4c2cd9865467083acf360c49ce33c857`；
- raw execution SHA：`c63897697abf51d4fdfcb9e3433f286857a84d2763330eb061b5b1699421fc3a`；
- raw identity digest：`04476ac3774e3e1e55be7a6b160dc10f26c40c84ce0ebec4af4d1d7b60dd7acd`；
- assessment canonical：`f40048342bff4c753d6137cf6310c69b03aedc301887ba32aefbf0f659d5b7d3`；
- assessment file SHA：`5ff98e07ca97f33779bf5464b3c0d69a8560fedbb9fa9c39e73b1ef197c87bc4`；
- artifact manifest canonical：`87e9ba83b918490b767ea357dc91f17dc8ff3c6d867f3249dae4b14c8360771c`；
- artifact manifest file SHA：`61255d8e0936acc4616979f8af3de9f514d02489c6dba936d40478a6d539a715`；
- manifest artifacts：33/33 SHA verified；
- formal world steps：32,768。

## Formal primary

classification：

`DIAGNOSTIC_COMPLETE_DOMINANT_REQUEST_FORMATION_SOURCE_SUPPORT_LOSS_MOVE_SOCIAL_CANDIDATE_TO_MOVE_SOCIAL_TARGET_BOUND_CANDIDATE`

source-with-any-hit funnel：

| stage | sources |
|---|---:|
| all_sources | 32 |
| operation_emitted | 32 |
| candidate_emitted_any | 32 |
| move_social_candidate | 30 |
| move_social_target_bound_candidate | 12 |
| ordinary_move_social_match | 12 |
| candidate_route_target_bound | 12 |
| requested | 12 |

相邻 source loss=`0,0,2,18,0,0,0`。因此预注册 primary 的最大下降是 **MOVE_SOCIAL candidate 30 → target-bound MOVE_SOCIAL candidate 12，loss=18**。

这只说明 source coverage 的首要缺口位于“已经能产出 MOVE_SOCIAL candidate”与“该 candidate 同时带有已绑定 stable entity reference”之间。`target-bound` 不是 target 正确、有价值、适合作mate或 action 时仍存活的证明。

## Row-level secondary

row totals：

| stage | rows |
|---|---:|
| operation_emitted | 2,011,980 |
| candidate_emitted_any | 827,318 |
| move_social_candidate | 112,319 |
| move_social_target_bound_candidate | 31,469 |
| ordinary_move_social_match | 2,189 |
| candidate_route_target_bound | 2,189 |
| requested | 2,189 |

描述性比例：operation→candidate约41.12%；candidate→MOVE_SOCIAL约13.58%；MOVE_SOCIAL→target-bound约28.02%；target-bound→same-row ordinary MOVE_SOCIAL match约6.96%。

因此 ordinary Action exact-match **没有进一步减少source coverage**（12→12），但对 row duty cycle 有很大压缩。它是 frequency bottleneck candidate，不是本轮 formal primary source bottleneck。

first-hit source summary：MOVE_SOCIAL candidate 30 sources，median tick=0；target-bound 12 sources，median=70；ordinary match/route/requested 12 sources，median=96。

## Existing fail-closed accounting

跨32source累计：

- rows_seen=2,011,980；
- emitted_candidates=827,318；
- silent_rows=636,435；
- ambiguous_action_rows=496,629；
- ambiguous_argument_rows=51,598；
- objective_item_continuation_rows/drops/target_conflicts=0/0/0；
- candidate_route_any_rows=94,409。

`827,318 + 636,435 + 496,629 + 51,598 = 2,011,980`，即该 panel 的 operation rows 被 existing fail-closed candidate derivation accounting 完整分区。该 accounting 只解释候选派生，不提供value或repair target。

## Downstream bearing-cut descriptive boundary

同一 frozen bearing cut aggregate：

- requested rows=2,189；
- current_observed=valid_target=would_be_applied=steering_changed=119；
- invalid_target rows=2,070；
- restored_direction_rows=119。

所以 request→valid/current 的 row duty cycle约 **5.44%**，invalid约 **94.56%**。逐source描述还显示12个 requested-capable source中有3个source全窗 valid=0。

这不是 v0.539 primary 的一部分，但它阻止把 `move_social_target_bound_candidate` 误写成“target当前可用”：candidate sidecar stable identity 与 action-time current-validity 是两个生命周期层。

## Scientific interpretation boundary

当前能支持：

1. operation/candidate creation 在 source coverage 上不是主缺口（32/32）；
2. MOVE_SOCIAL candidate 本身也广泛存在（30/32）；
3. source-balanced primary 缺口是 **MOVE_SOCIAL candidate 获取/保有 stable target reference 的 breadth**（30→12）；
4. target-bound source 一旦存在，ordinary exact-match/route/requested 至少在每个该source出现过一次（12→12）；
5. exact-match 与 target current-validity 都仍可造成严重 row-level frequency/duty-cycle损失。

当前不能支持：

- 直接放宽 ordinary Action exact-match；
- 新增 target/mate selector；
- 把 stable target ID 解释为正确对象或价值；
- 把 invalid-target rows 直接归因于某个 retention/working-set owner，而不做 source review；
- 重写 v0.531 contact negative；
- Selection/V7 qualification。

下一步应先做 zero-Simulation source-first attribution，区分 target-reference acquisition/binding breadth、reference retention/lifetime/current-validity 与 exact-match frequency，而不是先修其中任何一层。
