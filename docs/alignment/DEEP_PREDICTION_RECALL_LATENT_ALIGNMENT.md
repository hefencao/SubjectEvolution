# Deep prediction shared-recall / latent-state alignment

> **研究线长期对齐 owner。** 本文件只保存深层 prediction、recall、latent state 和 entity-local solving 的跨迭代边界，不保存版本 diary 或未冻结设计。

## 1. Latent state 的解释

Goal、Desire、constraint、prediction 和 unresolved intermediate state 如果存在，应首先作为 Subject Graph 产生并由 graph state/ThoughtEvent 维持的 latent content 解释；不能因为 observer 给某个 token 起了语义名字，就新增对应的固定 owner、coordinate、memory 或 reward channel。

Goal 与 Desire 不是同一概念：Goal-like state 需要持续约束后续 cognition，Desire 代表跨任务偏好假设。二者都必须由 ordinary task consequence 和可识别的 graph dynamics 支持，不能由标签注入。

## 2. Recall 是 substrate，不是 solver

深层 cognition 需要可寻址的历史 evidence，但以下边界始终有效：

- recall 只能读取满足 strict-prior、identity、lifecycle 和 row/subject ownership 的事件；
- bounded multi-evidence read 只说明多个历史 token 能到达一次 activation，不说明 graph 已完成事实寻址、visited/excluded、分支合并或下一 operation 规划；
- token similarity、tick、ordinal、emission order 和 slot 只可作为结构性 tie-break/address，不是价值、priority、Goal 或 winner；
- recall request 是 operation ABI，不是 continue/stop bit；没有 request 也不能解释为 Goal completion；
- 若需要更宽 history/read-head，必须证明是通用能力缺口，且不得由 harness 指定正确事件。

## 3. Ordered operation 与实体关系

有序 operation 的 `cognition_ordinal` 表示 graph emission 的因果先后，不是外部评分器提供的重要性。固定 cognition budget 或 world boundary 可以产生 yield，但不产生 semantic stop。

实体、关系、candidate、item 和 ThoughtEvent 的稳定身份属于 bounded working-set/provenance sidecar。graph 只能消费有明确 schema 的中性事实和 exact reference；关系意义、A/B 正确性、candidate usefulness 或 bridge competence 不能从标签共现、slot、ordinal 或 residual sign 推断。

实体求解链的最低可读形态是“持续约束 → 地址化事实/关系 → 普通 candidate → 普通 world consequence”，而不是某个预先命名的 `X/Y→A→B` operator。具体任务只可在其 own protocol 中定义，不能把 task answer 变成通用 graph ABI。

## 4. Prediction failure 与 feasibility residual

prediction error、feasibility residual 和 world settlement 都是 ordinary evidence。它们可以沿 identity-bound route 进入后续 context 或 process assessment，但：

- residual 的符号、大小、age 和 presence 不是 value/reward；
- failure、success、target 或 candidate result 不是 completion、priority 或 winner；
- later evidence 必须与 prior commitment 保持时间、serial、row、owner 和 world provenance 的 exact join；
- same-tick、future leakage、stale/remapped identity 和 ambiguous source 必须 fail closed。

同一 graph 能读到 evidence，并不等于它会选择正确 evidence、形成有效 operation 或把后果归因到正确的历史步骤。

## 5. 深度能力的资格边界

“读更多”“保存更久”“暴露更多 sidecar”和“有深度求解”必须分开审查。真实深度资格至少需要 ordinary task/world consequence，以及：

1. persistence/re-entry 或等价的可观察长期约束；
2. current observation shortcut、memory cut、credit cut、identity/entity permutation 等能区分真正因果链的 controls；
3. candidate/result/recall provenance 能说明哪一个 cognition step 获得了证据；
4. 学习变化和行为变化由主体路径产生，而不是由 selector、答案注入或 observer 回流产生。

单轮 carrier consumption、controlled target/argument fixture、recording-only trajectory 或 objective assessor transport 都不能替代上述资格。

## 6. 长期推进边界

先闭合通用 owner 的 producer、consumer、时序、生命周期和身份可识别性，再审查真实 ordered solving trajectory；有了可核验 trajectory 后，才审查 process credit、lifetime learning，最后才审查跨代 selection。

催化筛选还需要独立的 ordinary-consequence cross-generation selection 证据。E6/credit carrier 的 staging、consumption 或普通 feedback 更新，不因具有“lifetime”字段就自动成为 lifetime learning，更不成为 catalytic selection。

具体的 active source、状态和结果只在 manifest、registry、`docs/PROJECT_STATUS.md`、`docs/迭代/` 与 `docs/results/` 中维护；本文件不记录每轮修改。

## 7. 不授权

- 不新增 semantic Goal/stop owner、planner/Q/rollout、fixed goal coordinate 或第二 memory 来掩盖主体路径缺口；
- 不用 `request=false`、silence、no-match、residual sign 或 capacity failure 解释成 solved/failed/selected；
- 不用 operation order、entity slot、Action id 或 target address 预设正确解；
- 不用 observer、probe、controlled context 或 assessor 运输替代自然 producer、真实 learning 或跨代 selection。
