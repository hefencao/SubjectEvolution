# SubjectEvolution 当前项目状态

版本：**0.176.0**

## 当前迭代身份

- 进度类型：**`[BRANCH-EXP]` 分支实验**
- Git 标题：**`[BRANCH-EXP] subject-vm: audit shared-source physical cost coupling and ablation`**
- Git 分支：**`branch-exp/thought-event-t13-physical-cost-coupling`**
- 工作流档位：**`SCIENTIFIC-FREEZE` + `RELEASE-HANDOFF`**
- 当前冻结科学前沿：**Stage 3C-42**
- 当前完成边界：**T13 共享 source、价值中立的物理成本耦合与消融**
- 下一项项目边界：**T14 shared-source turnover qualification**

## 类型化任务进度树

```text
SubjectEvolution
├── [MAIN-EXP] 主线实验
│   └── D1-Z 统一 Subject Graph VM
│       ├── [FROZEN] Stage 3C-40～42
│       └── [OPEN] SG-09 history/association/modulation→temporary-write proposal
├── [BRANCH-EXP] 分支实验
│   ├── [DONE] T2～T8：ThoughtEvent 表示、recall、组合与动力学资格链
│   ├── [DONE] T10～T11：遗传 source health 与条件响应分离
│   ├── [DONE] T13：shared-source 物理成本耦合与分项消融
│   ├── [NEXT] T14：physical cost on/off 的多代健康周转资格
│   ├── [BLOCKED] 自然选择、生态适应度与成本选择结论
│   └── [BLOCKED] multi-head、temperature、retrieval-role 与 retention
├── [PARAM-EXP] 代码参数探索
│   └── 当前无活动项
├── [EVOLVE-ENV] 环境/底物演化代码
│   ├── [PARKED] 持续多压力环境
│   └── [OPEN] 非对称可观测与因子化语言资格环境
├── [EVOLVE-SUBJECT] 主体能力演化代码
│   ├── [DONE] T1～T9：统一 ThoughtEvent 与可演化 recall 结构
│   ├── [DONE] T12：表型敏感、value-free 计数成本底物
│   ├── [DONE] T13：计数成本进入普通实体能量结算
│   ├── [BLOCKED] 多历史 parent、多头读取与连续 retention
│   └── [BLOCKED] communication interface 与 SignalEvent mapping
├── [ENGINEERING] 运行时、工具、测试与打包
│   └── [DONE] 声明式 study、冻结 fixture、补丁重放与项目归档合同
└── [DOC-GOV] 文档治理
    └── [DONE] 中文活动规范、类型化状态树和冻结结果台账
```

## T13 冻结边界

T13 使用 9 个新 seed（13601～13609），每个 seed 从同一 source checkpoint 分出六臂：只记录、全分项物理扣除、结构分项、操作分项、zero-content 等结构控制与 study-only no-recall 等成本控制。

冻结能量换算为 `0.0005 energy / count unit`。每 tick：

```text
all-components = 1.220 energy
structure-only = 0.372 energy
operation-only = 0.848 energy
structure-only + operation-only = all-components
```

八 tick 累计全分项扣除为 `9.76`，最大重建残差 `2.220446049250313e-16`。zero-content 与 identity 的物理成本一致；no-recall cost-matched control 使用相同外部扣除但没有 recalled content。相同宽度 port identity 仍不被人为定价，Objective-Fact/value 未进入结算。

所有 arm 在八 tick 内保持 40/40 alive，正式 panel 最低最终实体能量为 `1.9189436435699463`。但没有 birth/death，故该结果只排除立即崩落，不资格化健康周转、自然选择、生态适应度或认知价值。

## 下一实现边界

T14 必须在共享 source/checkpoint 下运行真实多代周转，并比较：

- 表型成本只记录、不扣能量；
- 表型成本真实扣能量；
- no-recall 等总成本控制；
- 结构相同但 content 不同的控制；
- source health、alive、birth、death、lineage 和结构频率；
- 成本造成的物理差异与 recalled content 下游作用的分离。

只有先证明成本耦合不破坏健康周转基底，且跨 source 多代结果可重复，才可讨论成本介导的选择；仍不得把 observer score、Objective-Fact 或语言语义当作 fitness。

## 文档与证据索引

| 需求 | 权威位置 |
|---|---|
| 项目使命与解释边界 | `docs/PROJECT_CHARTER.md` |
| 当前架构 | `docs/ARCHITECTURE.md` |
| Subject VM 当前机制 | `docs/PARTITIONED_SUBJECT_GRAPH_VM.md` |
| ThoughtEvent、思维链与语言设计 | `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md` |
| 当前科学问题 | `docs/SCIENTIFIC_ISSUES.md` |
| 冻结结果 | `docs/results/THOUGHT_EVENT_RESULTS.md` |
| 当前迭代记录 | `docs/迭代/v0.176_ThoughtEvent_T13物理成本耦合.md` |
