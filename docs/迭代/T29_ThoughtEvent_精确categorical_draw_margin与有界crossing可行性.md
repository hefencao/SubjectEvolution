# T29：ThoughtEvent 精确 categorical draw-margin 与有界 crossing 可行性

## 身份

- 类型：`[BRANCH-EXP]`
- 默认探索处置：`HOLD`
- 结果处置：`PROMOTE`
- 晋升依据：重要证据 + 可复用 one-logit categorical-boundary 审计工具
- main 版本：保持 `0.193.0`，不创建新 release/tag
- 验证等级：`SCOPED`

## 设计

T29 保持 T28 六个 source、target lineage、donor direction、orthogonal control 与 120-tick window。每个 source 从同一个 checkpoint 运行 plain physical baseline 与 traced baseline。traced branch 只打开已经资格化的 categorical sampling trace，不修改 policy、action、随机流或世界。

每次 target lineage 的 reproduction-eligible exposure 记录 exact uniform draw、masked logits、CDF、sampled action、REPRODUCE probability interval 与 policy-time features。沿 donor/orthogonal unit direction只改变 REPRODUCE logit；首次 categorical boundary crossing 使用闭式 one-changing-logit softmax solver 求解，再与 source-specific gene bound 比较。

## 正式结果

- observer/world exact：`6/6`；
- T28 五点 crossing 重建：`6/6`；
- donor gene-bound feasible：`5/6`；
- orthogonal gene-bound feasible：`2/6`；
- donor minimum 优于 orthogonal：`3/6`，未达到 `4/6` 门；
- 状态：`t29-bounded-crossing-feasible-but-not-donor-direction-specific`。

`13801/13803/13902` 的 donor boundary 更近；`13901/13903` 的 orthogonal boundary 更近；`13802` 只有一次 eligible exposure 且两方向均不可达。该结果关闭当前 donor-direction dose-escalation route，不自动授权 T30。

## 解释边界

T29 只资格化 exact draw-margin、source-specific gene-bound feasibility 与 T28 crossing 的只读重建。它不证明 world trajectory、人口效应、自然选择、适应度、主体意图、认知价值或语言。任何后续 target/direction/pulse 必须提供独立预注册理由，不得从 T28/T29 outcome 反馈设计。
