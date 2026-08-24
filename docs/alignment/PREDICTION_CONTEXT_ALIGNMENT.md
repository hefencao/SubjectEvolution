# Prediction context alignment

> **研究线长期对齐 owner。** 本文件规定 prediction context 的稳定边界；不承载单轮设计、实现日志、冻结数字或当前任务安排。

当前状态与 capability 以 machine registries、`docs/PROJECT_STATUS.md` 和 `docs/results/` 为准；具体 schema、target 与测试合同只由对应迭代 source/机制 owner 负责。

## 1. Prediction context 的职责

prediction 只能在普通事实、graph state、已有 recall 和合法的历史 evidence 上形成。它的职责是让 graph 对可预测的客观后果建立可学习的内部关系，不是把实验答案、Goal 标签或 value 送入输入。

Prediction context 必须回答三个可分离的问题：

1. 当前 graph 实际看到了哪些中性事实；
2. 这些事实属于哪个稳定 entity/event/row/tick/coordinate；
3. later realized consequence 是否能通过时间分离和 provenance 精确评价先前 commitment。

## 2. 长度、时序与身份

- 跨 tick 的“长”优先由 retained graph state、ThoughtEvent arena 和 bounded recall lifecycle 提供，不用一个未受约束的事实时间窗替代认知过程。
- recall selection 与 graph execution 必须遵守 strict-prior 和 same-tick exclusion；当前 activation 不能读取它自己刚产生的事件作为历史 evidence。
- 一个 prediction、candidate 或 assessment 只能通过 exact identity、row、serial、tick、owner 和必要的 coordinate 绑定到其证据。相似度、dense slot、latest row 或 emission order 不能承担来源证明。
- stale、dead、remapped、evicted、ambiguous、row-drift、serial mismatch 和缺失 provenance 必须零化或拒绝；不能为了提高 join rate 猜测来源。

## 3. Objective-Fact 与 adapter

普通 Objective-Fact 可以作为 prediction context，但事实的数值不携带 designer value。adapter 可以做单位、范围和 ABI 转换，不能：

- 写入 correct target/query/Action、Goal/satisfied 或 semantic reward；
- 以 residual sign、success bit 或 prediction error 直接指定 winner、priority 或 plasticity direction；
- 把 observer 侧的 causal truth 回灌到正在验证的 prediction path；
- 以一个窄 fixture 的 target/argument 语义宣称通用 solver 或自然实体能力。

同一事实若同时服务 prediction、candidate、world settlement 或 process assessment，必须保留各自 owner 和 provenance，不能把 sidecar 的存在误写为 graph 已消费或已学习。

## 4. Relation、recall 与 prediction 的组合

relation/context ingress 只能暴露 explicit、identity-bound、生命周期有效的结构关系。endpoint、event、slot 和 ordinal 是寻址信息，不是关系意义、优先级或 credit。

多事件 recall 可以扩大可读带宽，但“读到多个 token”不等于完成 visited/excluded 管理、事实寻址、分支汇合、candidate comparison、Goal maintenance 或多步 solving。任何新 read-head、history owner 或 query route 都必须先证明是通用 substrate，而不是为某个答案预装的路径。

prediction failure evidence 应保留 predicted、realized、error、commitment identity、assessment delay 和 source provenance。它可以成为后续 graph input 或 process assessment 的中性 evidence，但不能自动成为 value、reward、teacher confidence 或 semantic stop。

## 5. 与主体能力的边界

Prediction transport、settlement join、candidate context、ObjectiveItem provenance 和 controlled evaluation context 都是可复用的 substrate 级问题。即使这些接缝全部可审计，也不能推出：

- 主体生成了正确 query、target 或 Action；
- 主体比较了多个 candidate；
- 主体形成了 Goal、general solver、value/Q/planner 或 relation inference；
- 主体已经产生可选择的 lifetime learning；
- 催化环境已经形成了跨代 selection pressure。

真实能力资格必须同时有 ordinary task/world consequence、主体路径上的学习变化、identity/permutation/cut 对照和适当的独立重复。observer-only 或 supplied-context 结果只关闭它们明确覆盖的 transport/exposure 边界。

## 6. 研究顺序

后续设计按以下长期顺序审查：

1. 先确认普通事实和身份 provenance 的 producer/owner 可识别；
2. 再确认 prediction ingress、settlement 和 delayed evidence 的时序合同；
3. 再确认 graph 是否在没有答案回流时形成可重复的 prediction/operation change；
4. 最后才把 prediction 结果放入真实 multi-step task、lifetime learning 或跨代 selection 的资格审查。

每一步的具体停止条件、target 和结果回收必须留在当前迭代文档和结果台账；本文不随每轮推进追加日志。

## 7. 不授权

本文不授权第二 memory、semantic prediction head、fixed correct-answer channel、candidate selector、Goal/Q/planner、value-coded residual 或用预测误差替代 ordinary world selection。所有当前 HOLD/PROMOTE/ARCHIVE 判定只读 `docs/WORKFLOW_PROFILES.md`、`docs/PROJECT_STATUS.md` 和 registry。
