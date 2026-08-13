# 当前科学问题

## 1. 职责

本文档只登记**当前仍未解决、会改变下一科学决策的问题**。已冻结结果、已关闭问题和历史负结果不保留正文；它们只存在于 `docs/results/`。当前任务进度见 `PROJECT_STATUS.md`。

## 2. 活动问题注册表

| ID | 问题 | 当前证据边界 | 下一合法动作 |
|---|---|---|---|
| SG-10 | single-latest/single-coordinate Thought recall 的一般容量是否足够 | 已能支持受控 delayed chain，但未资格 multi-history、branch merge、旧 thought 重调用 | 只有在独立能力失败表明确认 recall capacity 是瓶颈后，才设计 bounded multi-history/multi-head ingress；禁止 oracle 选“正确 thought” |
| SG-11 | high-confidence policy 下 dynamic reversal 的可撤销 credit geometry | G4 reversal `0/8` 保持；G5 校正后 history-dominance 单一根因仅 `4/8` source，existing dual recency separation `7/8`；trajectory-matched 描述性比较更强指向 reversed-Action exposure / policy confidence，但尚非因果资格 | 先隔离 exposure/confidence 与 thought-period ordinary Action accumulation；不得直接晋升 observer mix，也不得用 terminal/latest selector、延长 episode、调 decay/threshold rescue |
| SG-12 | `mean(expressed graph state)` 作为 global modulation readout 是否限制价值表达 | G0～G4 证明 fixed mean baseline 可形成多种受控/演化价值效应，但不是最优性证据 | 暂不修改；未来只有独立架构问题需要时，与 evolved/local modulation readout 做对照 |
| ENV-01 | 环境多元性是否足以支撑更一般主体能力 | 已有 multi-axis object/process/niche/custody substrate，但正式多元资格仍 parked | 先继续主体能力与 opportunity network；不得根据 alive/谱系结果闭环调单资源 |
| LANG-01 | signal/communication 何时资格为语言或认知 token | transport 与部分 communication substrate 已有，language selection/general language 未资格 | 必须先有跨情境组合、指称、未见组合与因果使用证据；禁止把路标码直接叫词义 |
| LANG-02 | 不同 seed/区域的对象指称如何比较 | node ID/token 不能直接对齐 | 使用功能/因果/结构/成本层级映射；observer mapping 不反馈给主体 |
| LANG-03 | 基础认知/语言是否出现结构同态 | 目前仅为研究假设 | 需要多世界独立样本、符号置换、未见组合与成本控制 |

## 3. SG-11：当前核心问题

当前统一 Subject Graph 已经具备：

```text
observation/state + retained graph state + Thought recall + ordinary feedback
→ same graph
→ Thought / Action
→ sampled-policy eligibility
→ feedback plasticity
→ learned deltas
→ future behavior
```

G0～G3 已经分别关闭 post-value delayed learning、heritable value locus、lifecycle leverage 和 de-novo static value selection 前置。G4 又证明同一 positive value 可以跨不同 Action recoding 工作，因此当前核心缺口不是“有没有 feedback/value/learning loop”，而是**旧策略已高置信后，反馈能否通过通用 credit geometry 撤销并重学。** G5 进一步排除了“旧 observer ratio 本身足以证明 cumulative history 是唯一根因”：校正 terminal activation/commit 边界后，该 source-level gate 只有 `4/8`，而现有 dual temporal basis 的 recency separation 为 `7/8`。

任何下一实现都必须满足：

- 不读 outcome identity 来挑历史 Action；
- 不读 evaluator causal event/ThoughtEvent ID；
- 不使用 terminal flag/fixed response window；
- 不把 experiment task 的 reversal 边界写进 runtime；
- 默认旧机制保持兼容，若改变 shared semantics 必须 FULL；
- observer 可以分解 policy probability、eligibility、modulation、learned delta，但只读。


当前 root-cause triage 的优先级：

1. **有效 reversed-Action 暴露 / policy confidence**：冻结 G4×G5 trajectory-matched 16 个 scheme pair 中，reversal-phase correct-action fraction 与 reversal gain 的描述性 Pearson 关联为 `+0.829`，pre-reversal reversed-action probability 为 `+0.654`；这提示暴露稀疏值得先独立检验，但不能把相关性当因果。
2. **thought-period ordinary Action accumulation**：G5 的 corrected coordinate-level history dominance 在 `16/16` scheme 都至少 `0.75`，仍可能污染 rare correct terminal samples；需要与 exposure 独立拆分。
3. **temporal basis / modulation geometry**：已有 dual slow/fast basis 在 `7/8` source 通过 recency-separation gate，但 G5 没有把 temporal mix 写入主体，因此只证明 substrate 存在，不证明 fixed/evolved mix 能解决 reversal。
4. **Thought recall**：当前 G4/G5 没有独立证据把 recall capacity 指认为瓶颈，SG-10 仍保持 blocked 条件。

## 4. SG-10：Thought recall 容量问题

当前 recall 是有界 bootstrap，而非 multi-head：最近 strict-prior ThoughtEvent 的有限 coordinate 进入 graph；graph 自身还有 retained node state。是否“容易断链”不能只凭结构直觉下结论，应以链长度、分支、旧信息重调用、两历史组合和干扰任务的能力边界为证据。

若未来引入 multi-history，应优先采用通用 bounded read heads / weighted aggregation；权重/addressing 属于主体结构，实验不得指定正确历史项。

## 5. Objective-Fact 不是价值

Objective-Fact 只描述客观发生了什么。价值解释必须来自 Subject Graph 的遗传/发育结构并接受生命周期选择；固定 value sign 只能作为 downstream component fixture。

## 6. 不属于本文档的内容

- 冻结面板数字/SHA：`docs/results/`；
- 当前任务状态：`PROJECT_STATUS.md`；
- 机制实现：`PARTITIONED_SUBJECT_GRAPH_VM.md`；
- Thought/语言长期研究设计：`THOUGHT_EVENT_LANGUAGE_COGNITION.md`；
- workflow/test/replay 命令：`WORKFLOW_PROFILES.md`、`TESTING.md`。
