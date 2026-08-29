# SUBJECT-NN general ordinary lifetime Learning qualification

状态：**DEVELOPMENT-QUALIFIED / REPEATABLE_ACROSS_FRESH_COHORTS**。Selection 与 catalytic screening 继续 `HOLD`；v0.287 E6 gate 保持 historical `4/16 < 8/16` FAIL。

## 冻结身份

- target：`dd1299d3ddc3880b28d9bea0ae64603807431b736f36cbea7760644d766d5723`
- source commit：`70b0d80f212ae12ca2c63b4499ec9bc7285bd889`
- fresh seeds：`95601..95616`
- cohorts：A=`95601..95608`，B=`95609..95616`
- conditions：intact / feedback-plasticity write cut
- 128 ticks/arm；ThoughtEvent 64/48
- execution：requested/resolved `--max-workers 16`，pair process isolation
- completeness：16/16 pair、32/32 arm、4096 tick records、0 partial、0 invalid、16/16 same initial graph
- panel canonical SHA：`a44c5b7a95d3298ef4746b8df2aec9907a04283e47b925d0187c213c933b0389`
- panel file SHA-256：`87fe142025d6f2edfbb6e744e7cbb61dcf16b35c8a6b2727f879209683995a57`

## 结果

| cohort | evaluable | identified | recurrence |
|---|---:|---:|:---:|
| A | 7 | 3 | yes |
| B | 7 | 2 | yes |
| total | 14 | 5 | **qualified** |

identified seeds：95602 (`w=2,d=18`)、95604 (`1,89`)、95606 (`1,7`)、95613 (`1,38`)、95614 (`1,68`)。所有 identified pair 均在同一 written stable owner 上满足 strict pre-step learned-state difference 后才发生 later ordinary canonical Action divergence。

非 identified/censor：7 个 evaluable pair 在 horizon 内无 same-owner Action manifestation；2 个 evaluable pair 的首个 post-write Action divergence 属于未写 owner；95605/95610 无 intact write opportunity，因此按冻结合同 censor。14/14 evaluable pair 均有 strict-later written-owner learned-state persistence/read evidence；没有 Q4 failure。

independent raw-only recomputation 与 frozen panel core 逐字段一致。identified/evaluable 比例只作 descriptive prevalence；未应用 historical outcome rate threshold。

## 结论边界

本结果支持 existing ordinary graph-owned feedback-plasticity 的 **general lifetime Learning development qualification**：在自然 opportunity 出现时，learned write 能严格先于 stable-owner persistent read，并在两个预注册 fresh cohort 中重复导致同 owner ordinary canonical Action 差异。

本结果不支持：v0.287 E6-specific gate 翻案、designer reward/value/Goal、正确 Action、fitness、Selection advantage、acquired learned-state heredity、跨代 enrichment 或 catalytic qualification。下一步必须先做 Selection qualification source-first review。
